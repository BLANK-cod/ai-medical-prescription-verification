import streamlit as st
import requests

# ---------------- Page Config ----------------
st.set_page_config(page_title="AI Medical Prescription Verification", layout="wide")

# ---------------- Backend URL (hidden) ----------------
backend_url = "https://2a75e8bc7b0f.ngrok-free.app"  # hidden from front page

# ---------------- Header ----------------
st.title("💊 AI Medical Prescription Verification System")
st.markdown(
    "Leverages Hugging Face models and optional IBM Watson NLU for safer medication checks."
)

# ---------------- IBM Watson Toggle ----------------
use_ibm_watson = st.checkbox("Use IBM Watson NLU (if configured)", value=False)
st.caption("Toggle to use IBM Watson NLU for extra medical text analysis.")

# ---------------- Input Section ----------------
col1, col2 = st.columns(2)

with col1:
    st.subheader("👤 Patient Information")
    age = st.number_input("Patient Age", min_value=0, max_value=120, value=30, step=1)

    st.subheader("💊 Medication List")
    drugs = st.text_area(
        "Enter medications (one per line)",
        height=150,
        placeholder="e.g.\nwarfarin\naspirin"
    )
    drug_list = [drug.strip() for drug in drugs.splitlines() if drug.strip()]

with col2:
    st.subheader("📝 Medical Text Analysis")
    medical_text = st.text_area(
        "Paste prescription/clinical note",
        height=200,
        placeholder="e.g. Start simvastatin 40 mg daily with clarithromycin 500 mg BID..."
    )

# ---------------- Verify Button ----------------
if st.button("✅ Verify Prescription"):
    if not drug_list and not medical_text:
        st.error("Please enter at least one medication or some medical text.")
    else:
        payload = {
            "drugs": drug_list,
            "age": age,
            "medical_text": medical_text or None,
            "use_ibm_watson": use_ibm_watson
        }
        try:
            with st.spinner("Analyzing prescription..."):
                r = requests.post(f"{backend_url}/verify-prescription", json=payload, timeout=60)

            if r.status_code != 200:
                st.error(f"{r.status_code} • {r.text}")
            else:
                result = r.json()
                t1, t2, t3, t4 = st.tabs([
                    "Drug Interactions ⚠️", 
                    "Dosage Recommendations 💊", 
                    "Alternatives 🔄", 
                    "Extracted Info 📄"
                ])

                # ---- Drug Interactions ----
                with t1:
                    st.subheader("Potential Drug Interactions")
                    data = result.get("interactions", [])
                    if not data:
                        st.success("✅ No significant drug interactions detected.")
                    else:
                        for it in data:
                            sev = it["severity"].lower()
                            dot = {"low": "🟢", "medium": "🟡", "high": "🔴"}.get(sev, "⚪")
                            with st.expander(f"{dot} {it['drug1']} + {it['drug2']}"):
                                st.write(it['description'])

                # ---- Dosage Recommendations ----
                with t2:
                    st.subheader("Age-Specific Dosage Recommendations")
                    data = result.get("dosage_recommendations", [])
                    if not data:
                        st.info("ℹ️ No specific dosage recommendations available.")
                    else:
                        for d in data:
                            with st.expander(d['drug']):
                                st.markdown(f"**Recommended Dosage:** {d['recommended_dosage']}")
                                st.markdown(f"**Age Group:** {d['age_group']}")
                                if d.get("notes"):
                                    st.caption(d["notes"])

                # ---- Alternatives ----
                with t3:
                    st.subheader("Alternative Medication Suggestions")
                    data = result.get("alternatives", [])
                    if not data:
                        st.info("ℹ️ No alternative medications suggested.")
                    else:
                        for a in data:
                            with st.expander(a['original_drug']):
                                st.markdown(f"**Alternative:** {a['alternative']}")
                                st.markdown(f"**Reason:** {a['reason']}")
                                if a.get("dosage_recommendation"):
                                    st.caption(f"Suggested dosage: {a['dosage_recommendation']}")

                # ---- Extracted Info ----
                with t4:
                    st.subheader("Drugs Extracted from Medical Text")
                    data = result.get("extracted_drugs", [])
                    if not data:
                        st.info("ℹ️ No drugs extracted from medical text.")
                    else:
                        for d in data:
                            extra = []
                            if d.get("dosage"):
                                extra.append(d["dosage"])
                            if d.get("frequency"):
                                extra.append(d["frequency"])
                            meta = f" — {' • '.join(extra)}" if extra else ""
                            st.markdown(f"**{d['name']}**{meta}")
                        st.caption("Extraction is heuristic; verify clinically.")

        except requests.exceptions.RequestException as e:
            st.error(f"Request failed: {e}")
        except Exception as e:
            st.error(f"An unexpected error occurred: {e}")

st.info("**Clinical safety note:** This tool is for assistive checking only and does **not** replace professional judgment.")
