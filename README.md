# 🤖 AI Resume Analyzer

A complete web-based AI Resume Analyzer built with Python and Streamlit.

Based on the Minor Project Report by **Deepak Kumar Padhi**, B.Tech CSE 2024–2025.

---

##  Features
PDF resume upload (up to 5 MB)
Automatic extraction of Name, Email, Phone
Skill identification across 200+ technical skills
 Job role prediction (6 categories)
 Resume scoring (0–100) with detailed breakdown
Skill gap analysis & recommendations
 Course recommendations (Coursera, Udemy, LinkedIn Learning)
Personalised resume writing tips
 Admin dashboard with charts & analytics
 CSV export of all data

---

##  Quick Start

### Step 1 — Install dependencies
```bash
pip install -r requirements.txt
```

### Step 2 — Run the app
```bash
streamlit run app.py
```

### Step 3 — Open in browser
The app will automatically open at **http://localhost:8501**

---

##  User Panel
- **Username:** `admin`
- **Password:** `admin123`

Navigate to **Admin Panel** in the sidebar after launching.

---

##  Project Structure
```
resume_analyzer/
├── app.py              ← Main application (single file)
├── requirements.txt    ← Python dependencies
├── README.md           ← This file
└── resume_analyzer.db  ← SQLite database (auto-created on first run)
```

---

##  Tech Stack
| Component       | Technology           |
|-----------------|----------------------|
| Web Framework   | Streamlit            |
| PDF Extraction  | pdfminer.six         |
| Data Storage    | SQLite (built-in)    |
| Charts          | Plotly               |
| Data Processing | Pandas               |
| NLP             | Regex + Keyword Match|

---

##  Supported Job Categories
1. Data Science
2. Web Development
3. Android Development
4. iOS Development
5. UI/UX Design
6. Business Analytics

---

##  Notes
- Only text-based PDFs are supported (not scanned images)
- The database (`resume_analyzer.db`) is created automatically in the project folder
- No MySQL or external database setup required
