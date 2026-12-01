# DocShield AI: Universal Document Intelligence & Academic Validity Platform

A production-grade, multi-modal document intelligence and validity screening platform built in a clean monorepo:
- **Backend**: Python 3, Flask, Flask-SQLAlchemy, PyMySQL, pypdf, python-docx, OpenCV, Pillow, ReportLab, Werkzeug
- **Frontend**: React 18, Vite, React Router DOM, Tailwind CSS (Dark Theme `#0f172a` / `#1e293b` / `#334155`)

---

## 1. Universal Document Support & Capabilities

The platform handles **both** official government identity proofs and **all types of educational, academic, study material, and research papers**:

| Document Category | File Formats | Supported Document Types | Core Automated Intelligence |
|---|---|---|---|
| **Academic & College** | `.pdf`, `.docx`, `.txt` | College Transcripts, Marksheets, Grade Cards, Degree Certificates, Diplomas | Extracts Student Name, Roll No, CGPA/GPA; checks grade bounds sanity (0.0-10.0 scale); verifies university/institution headers |
| **Research & Publications** | `.pdf`, `.docx`, `.txt` | Research Papers, Journal Articles, Conference Proceedings, Pre-prints | Section completeness (Abstract, Methods, Results, Refs); DOI extraction; citation sanity |
| **Study Material & Syllabi** | `.pdf`, `.docx`, `.txt`, `.md` | Lecture Notes, Textbooks, Course Syllabi, Assignments, Essays | Executive summarization; reading time calculation; core takeaway bullet synthesis |
| **Government Identity Proofs** | `.png`, `.jpg`, `.jpeg`, `.webp` | PAN Card, Aadhaar Card, Passport, Driving License | OCR text extraction, regex parsing, biometric facial similarity, ELA tampering detection |
| **Corporate & Professional** | `.pdf`, `.docx`, `.csv` | Financial Reports, Legal Contracts, Resumes | Numerical consistency, balance checks, entity extraction |

---

## 2. Key Architecture & Features

### A. Initial & Critical Information in First Place (Hero Card)
Every screened document instantly displays its highest-priority attributes prominently at the top:
- **Document Title / Topic**
- **Issuing Institution / University / Organization** (e.g. *Cambridge Institute of Technology*)
- **Candidate / Student / Author Name** (e.g. *Alex Rivera*)
- **Identifier** (Roll Number, Enrollment ID, Student Registration, or DOI)
- **Program / Degree / Semester** (e.g. *B.Tech Computer Science, Semester 6*)
- **Grade / Performance / Score** (e.g. *Cumulative CGPA: 9.15/10.0*)
- **Validity & Authenticity Badge** (`VERIFIED_VALID`, `REQUIRES_VERIFICATION`, or `INVALID_OR_FABRICATED`)

### B. Executive Summarization & Takeaways
- **2-3 Paragraph Executive Summary**: Lead summary, central methodology/curriculum, and concluding insights.
- **Actionable Takeaways**: 4-5 bullet highlights extracted directly from the core content.
- **Volume Metrics**: Word count, page count, and estimated reading time.

### C. Content Validity & Authenticity Checks
- **Academic CGPA / Grade Bounds**: Flags impossible grades (e.g., CGPA $> 10.0$ or $> 4.0$ on a 4-point scale).
- **Placeholder & Template Detection**: Detects boilerplate text like *"Lorem Ipsum"*, *"[Insert University Name Here]"*, or *"Sample Draft"*.
- **Digital Artifact Integrity**: Inspects PDF producer and metadata for unauthorized editing software (*Canva*, *Photoshop*, *PDFEscape*).
- **Originality & AI Probability**: Computes sentence length burstiness (variance of sentence lengths) and lexical diversity (TTR) to detect synthetic/AI-generated text.

---

## 3. Project Structure

```
ai-id-screening-system/
├── backend/
│   ├── app.py                     # Universal screening API & multi-format ingestion
│   ├── database.py                # Database init, health checks & SQLite auto-fallback
│   ├── models.py                  # User, Document, Verification, Review schema
│   ├── seed_check.py              # Test generator for Transcripts, Research Papers, & IDs
│   ├── requirements.txt           # Python dependencies (pypdf, docx, cv2, reportlab)
│   ├── uploads/                   # Uploaded & generated document storage
│   └── utils/
│       ├── __init__.py
│       ├── universal_extractor.py # PDF, DOCX, TXT, CSV, and Image text extraction
│       ├── document_classifier.py # Multi-domain classification & category tagging
│       ├── validity_checker.py    # Academic validity, originality, & AI detection
│       ├── document_summarizer.py # Critical details extractor & executive summarizer
│       ├── ocr_engine.py          # Real image text & regex identity field parser
│       ├── face_verify.py         # Biometric facial localization & similarity matching
│       ├── fraud_detector.py      # ELA, edge discontinuities & noise variance analysis
│       └── risk_engine.py         # Dynamic composite risk assessment
│
└── frontend/
    ├── index.html                 # HTML shell with Inter / Plus Jakarta Sans fonts
    ├── vite.config.js             # Vite configuration (port 5173)
    └── src/
        ├── App.jsx                # React Router setup & protected routes
        ├── main.jsx               # React DOM entrypoint
        ├── index.css              # Dark theme CSS (#0f172a / #1e293b / #334155)
        ├── api/client.js          # Centralized API client (VITE_API_BASE_URL)
        ├── context/AuthContext.jsx# Authentication & localStorage session provider
        ├── components/Navbar.jsx  # Navigation & live backend health status
        └── pages/
            ├── Login.jsx          # Login with 1-click test credentials helper
            ├── Register.jsx       # Registration with applicant / admin role toggle
            ├── Dashboard.jsx      # Submissions table, category filters & detail modal
            ├── VerifyUpload.jsx   # Multi-modal uploader with 1-click sample bench
            └── AdminDashboard.jsx # Admin review queue, manual audit & notes action modal
```

---

## 4. Quick Start & Execution

### Step 1: Run the Backend (Port 5000)
```powershell
cd C:\Users\yaduv\.gemini\antigravity\scratch\ai-id-screening-system\backend

# Run seed check (generates sample Transcripts, Research Papers, IDs & seeds test users)
python seed_check.py

# Start Flask server
python app.py
```

### Step 2: Run the Frontend (Port 5173)
```powershell
cd C:\Users\yaduv\.gemini\antigravity\scratch\ai-id-screening-system\frontend

# Start Vite dev server
npm run dev
```

Visit **http://localhost:5173** in your browser.

---

## 5. Instant 1-Click Test Bench

On the **Screen Document / Paper** page (`/verify`), you can click any of the 4 quick test bench buttons to test instantly:

1. **College Transcript (PDF)**:
   - Ingests `sample_college_transcript.pdf`
   - *Result*: `College Transcript / Marksheet` (`ACADEMIC`), Student `ALEX RIVERA`, Roll No `CIT-2022-CS-8491`, `CGPA: 9.15/10.0`, Status `APPROVED` / `VERIFIED_VALID`.
2. **Research Paper (PDF)**:
   - Ingests `sample_research_paper.pdf`
   - *Result*: `Research Paper / Academic Publication`, DOI `10.1145/3411764.344532`, 95%+ validity, full abstract & takeaways synthesized.
3. **Forged Certificate (PDF)**:
   - Ingests `sample_forged_certificate.pdf`
   - *Result*: Flags impossible CGPA (14.8/10.0) and dummy placeholder text (*"Lorem Ipsum"*), Status `REJECTED` / `INVALID_OR_FABRICATED`.
4. **Govt PAN Card (JPG)**:
   - Ingests `sample_authentic_pan.jpg`
   - *Result*: OCR confidence, PAN regex `ABCDE1234F`, and image forensics.

---

## 6. Pre-configured Test Accounts

| Role | Email | Password | Access |
|---|---|---|---|
| **Demo Applicant / Scholar** | `alex.rivera@idshield.com` | `user123` | Screen documents, view summaries & history |
| **Compliance Officer / Admin** | `admin@idshield.com` | `admin123` | Review flagged submissions & sign off with audit notes |
