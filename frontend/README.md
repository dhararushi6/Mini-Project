# Frontend

Run `streamlit run frontend/app.py` from the repository root with the FastAPI service running. Create a local account or sign in, then choose a language, issue category, and workspace. The main page and sidebar both provide workspace navigation; the sidebar also shows your selections and guided-help progress. The guided journey asks for the problem by text or voice, lets the user review it, offers optional document extraction and fact confirmation, then provides analysis and an editable complaint draft.

Accounts are stored in `data/processed/accounts.sqlite3` by default (or the path in `NYAYASETU_ACCOUNTS_DB`), with bcrypt password hashes. A browser session must sign in again after refresh or closure; document facts and drafts remain session-only and are cleared on sign-out. There is no local password-recovery flow. These accounts gate the Streamlit UI only: the existing FastAPI endpoints do not use them as authentication. This local prototype is not a production security or multi-user deployment.

See the root README for model configuration, OCR installation, data handling and the limitations of the prototype. Source summaries, generated answers, OCR, suggested classifications, deadlines and drafts all need user review.

Deadline Guard is available within Legal Assistant, Document Intelligence and the guidance step of Guided help. It only suggests dates from documents for the user to review; its calculations are illustrative reference dates, not verified filing deadlines.
