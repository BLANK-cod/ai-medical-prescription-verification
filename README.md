# AI Medical Prescription Verification

Local dev instructions:

1. Create and activate virtualenv:
   ```
   python -m venv .venv
   source .venv/bin/activate  # Windows: .venv\Scripts\activate
   ```
2. Install:
   ```
   pip install -r requirements.txt
   ```
3. Run backend:
   ```
   cd backend
   uvicorn main:app --reload --port 8000
   ```
4. Run frontend (new terminal):
   ```
   cd frontend
   streamlit run app.py
   ```
5. Open Streamlit at http://localhost:8501

.env: add IBM Watson credentials if you plan to use it.
