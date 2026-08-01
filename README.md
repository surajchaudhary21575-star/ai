p# AI Resume Screening System

A complete Flask + MySQL application for screening resumes against job descriptions using NLP-based matching.

## Features
- Admin login/logout with session authentication
- CRUD for jobs and candidates
- Resume upload for PDF and DOCX files
- Text extraction and NLP-based skill extraction
- Resume-to-job matching score (0-100%)
- Ranked screening results and dashboard charts
- PDF report download support

## Folder Structure
```text
ai/
├── app/
│   ├── __init__.py
│   ├── config.py
│   ├── database.py
│   ├── routes.py
│   └── utils.py
├── database/
│   └── schema.sql
├── docs/
│   └── database_schema.md
├── static/
│   ├── css/
│   ├── js/
│   └── uploads/
├── templates/
│   ├── base.html
│   ├── login.html
│   ├── dashboard.html
│   ├── jobs.html
│   ├── candidates.html
│   ├── upload.html
│   └── results.html
├── requirements.txt
├── run.py
└── README.md
```

## Installation
1. Create a MySQL database named `ai_resume_screening`.
2. Import the SQL from `database/schema.sql`.
3. Install Python dependencies:
   ```bash
   pip install -r requirements.txt
   ```
4. Download the spaCy model:
   ```bash
   python -m spacy download en_core_web_sm
   ```
5. Run the app:
   ```bash
   python run.py
   ```

## Usage
- Open `http://localhost:5000/login`
- Login with the default admin account created below.

## Default Admin
A default admin user is seeded on first run if it does not exist. The credentials are:
- Username: `admin`
- Password: `admin123`
