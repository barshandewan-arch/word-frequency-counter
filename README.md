<div align="center">

# 📊 Word Frequency Counter

**Accept a text, count word occurrences, and identify the most frequent words.**

[![Python](https://img.shields.io/badge/Python-3.11%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-009688?style=for-the-badge&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![Supabase](https://img.shields.io/badge/Supabase-Auth%20%26%20Postgres-3ECF8E?style=for-the-badge&logo=supabase&logoColor=white)](https://supabase.com/)
[![Vercel](https://img.shields.io/badge/Vercel-Live%20Demo-000000?style=for-the-badge&logo=vercel&logoColor=white)](https://word-frequency-counter-eta.vercel.app/)

🔗 **Live Website:** [https://word-frequency-counter-eta.vercel.app/](https://word-frequency-counter-eta.vercel.app/)

</div>

---

## ✨ Features

- **Accurate Python Text Engine (`api/analyzer.py`)** — Regex-based tokenization handles punctuation, quotes, mixed casing, and contractions cleanly without empty-token bugs.
- **Interactive Web Dashboard (`public/index.html`)** — Paste text or upload `.txt` files, view total/unique words, sentences, characters, estimated reading time, top-N frequency bar charts, searchable word tables, and CSV export.
- **Stop-Word Filtering** — Toggle common English stop words (`the`, `is`, `and`, etc.) on or off.
- **Login & Sign Up Page (`public/login.html`)** — Powered by **Supabase Auth** through Python FastAPI endpoints (`/api/auth/login`, `/api/auth/signup`, `/api/auth/logout`, `/api/auth/me`), plus a **Guest Mode** for instant testing.
- **Cloud History Persistence** — Authenticated users can save and manage their past word frequency analyses in **Supabase PostgreSQL** with Row Level Security (RLS).
- **CLI Support (`main.py`)** — Still works directly from the terminal using the shared Python analyzer module.
- **Mini Project Report PDF** — Complete BBIT Mini Project Report with full Python backend source code included in [`Word_Frequency_Counter_Project_Report.pdf`](./Word_Frequency_Counter_Project_Report.pdf).

---

## 🗂️ Project Structure

```text
word-frequency-counter/
├── api/
│   ├── index.py              # FastAPI serverless entrypoint & REST routes
│   ├── analyzer.py           # Core word frequency & text statistics engine
│   └── supabase_client.py    # Async Supabase Auth & PostgREST client
├── public/
│   ├── index.html            # Main Word Frequency Counter dashboard
│   ├── login.html            # Login & Create Account page
│   ├── styles.css            # Modern responsive UI styling
│   ├── app.js                # Frontend logic & API integration
│   └── login.js              # Auth form & session handling
├── main.py                   # CLI entrypoint
├── supabase_schema.sql       # PostgreSQL table & RLS policy definitions
├── vercel.json               # Vercel routing configuration
├── requirements.txt          # Python dependencies
├── .env.example              # Environment variable template
└── Word_Frequency_Counter_Project_Report.pdf
```

---

## 🚀 Local Setup

1. **Clone the repository**
   ```bash
   git clone https://github.com/barshandewan-arch/word-frequency-counter.git
   cd word-frequency-counter
   ```

2. **Create a virtual environment & install dependencies**
   ```bash
   python -m venv .venv
   # Windows:
   .venv\Scripts\activate
   # macOS / Linux:
   source .venv/bin/activate

   pip install -r requirements.txt
   ```

3. **Configure Supabase (Optional for Guest Mode, Required for Login & History)**
   - Create a project at [supabase.com](https://supabase.com/).
   - Open the **SQL Editor** in Supabase and run [`supabase_schema.sql`](./supabase_schema.sql).
   - Copy `.env.example` to `.env` and fill in your `SUPABASE_URL` and `SUPABASE_ANON_KEY`.

4. **Run the web app locally**
   ```bash
   uvicorn api.index:app --reload --port 8000
   ```
   Open `http://localhost:8000` in your browser (or `http://localhost:8000/login.html` for the login page).

---

## ☁️ Deploying to Vercel

1. Push this repository to GitHub (already configured with `vercel.json` and `api/index.py`).
2. Import the repository in [Vercel](https://vercel.com/new).
3. In **Project Settings → Environment Variables**, add:
   - `SUPABASE_URL`
   - `SUPABASE_ANON_KEY`
4. Click **Deploy** — Vercel serves `public/` on its edge CDN and runs `api/index.py` as a Python serverless function.

---

## 🎓 Academic Project Details

- **Project Title:** Word Frequency Counter
- **Team Member:** Barshan Dewan (University Roll No: `27632425014`)
- **Semester:** 3 | **Academic Year:** 2026–27
- **Guide / Faculty:** Nivedita Das
- **Head of Department (HOD):** Arindam Ghosh
- **Institution:** Department of Computer Science & Engineering, Budge Budge Institute of Technology (BBIT)
