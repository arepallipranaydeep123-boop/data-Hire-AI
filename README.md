# DataHire AI

DataHire AI is a Streamlit prototype for Data Analyst resume screening,
candidate-history management, skill-gap analytics, and interview preparation.
AI assessments are decision support only; hiring decisions require human
recruiter review.

## Setup

1. Use Python 3.10 or later.
2. Install dependencies:

   ```powershell
   py -m pip install -r requirements.txt
   ```

3. Copy `.env.example` to `.env` and set `GROQ_API_KEY` to your own Groq API
   key. Never commit `.env` or paste a real key into source code. For
   Streamlit Community Cloud, add `GROQ_API_KEY` under the app's Secrets.
4. Create the local database:

   ```powershell
   py database.py
   ```

5. Start the website:

   ```powershell
   py -m streamlit run app.py
   ```

Open `http://localhost:8501`.

## Features

- Data Analyst job requirements by experience level
- PDF resume text extraction and AI-assisted experience/skill assessment
- Skill coverage, experience, and recruiter-status charts
- Candidate history with status updates and deletion
- Interview questions with answers and explanations

The SQLite database stores candidate names and screening results; raw resume
text is not stored. The local database is not a suitable persistent or
access-controlled production database. Use an appropriately secured database
and establish privacy and retention controls before processing real candidate
data or deploying publicly.
