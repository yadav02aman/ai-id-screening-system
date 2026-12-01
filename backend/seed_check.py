import os
import sys
import uuid
import json
from pathlib import Path
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas as pdf_canvas
from PIL import Image, ImageDraw

BASE_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE_DIR))

from app import app
from database import db
from models import User, Document, Verification, Review
from utils.universal_extractor import UniversalExtractor
from utils.document_classifier import DocumentClassifier
from utils.validity_checker import ValidityChecker
from utils.document_summarizer import DocumentSummarizer
from utils.ocr_engine import compute_file_fingerprint
from utils.face_verify import FaceVerifier
from utils.fraud_detector import FraudDetector
from utils.risk_engine import RiskEngine

def generate_sample_pan_card(output_path: Path):
    w, h = 640, 400
    img = Image.new("RGB", (w, h), color=(240, 244, 248))
    draw = ImageDraw.Draw(img)
    draw.rectangle([0, 0, w, 55], fill=(30, 58, 138))
    draw.rectangle([0, 55, w, 60], fill=(217, 119, 6))
    draw.text((20, 16), "INCOME TAX DEPARTMENT - GOVT. OF INDIA", fill=(255, 255, 255))
    draw.text((20, 80), "Permanent Account Number Card", fill=(51, 65, 85))
    draw.text((20, 120), "PAN Number:", fill=(100, 116, 139))
    draw.text((20, 140), "ABCDE1234F", fill=(15, 23, 42))
    draw.text((20, 180), "Name:", fill=(100, 116, 139))
    draw.text((20, 200), "ALEX RIVERA", fill=(15, 23, 42))
    draw.text((20, 240), "Date of Birth:", fill=(100, 116, 139))
    draw.text((20, 260), "14/08/1992", fill=(15, 23, 42))
    px, py, pw, ph = 440, 110, 160, 200
    draw.rectangle([px, py, px + pw, py + ph], fill=(220, 226, 235), outline=(148, 163, 184), width=2)
    draw.ellipse([px + 35, py + 25, px + 125, py + 125], fill=(226, 179, 142))
    draw.rectangle([px + 20, py + 130, px + 140, py + 195], fill=(37, 99, 235))
    img.save(str(output_path), "JPEG", quality=95)
    return output_path

def generate_sample_college_transcript(output_path: Path):
    c = pdf_canvas.Canvas(str(output_path), pagesize=letter)
    w, h = letter
    c.setFont("Helvetica-Bold", 16)
    c.drawCentredString(w / 2, h - 50, "CAMBRIDGE INSTITUTE OF TECHNOLOGY")
    c.setFont("Helvetica", 11)
    c.drawCentredString(w / 2, h - 68, "OFFICIAL TRANSCRIPT & STATEMENT OF MARKS")
    c.setFont("Helvetica-Oblique", 10)
    c.drawCentredString(w / 2, h - 84, "Controller of Examinations - Academic Year 2025-2026")
    c.line(40, h - 95, w - 40, h - 95)
    c.setFont("Helvetica-Bold", 10)
    c.drawString(45, h - 120, "Student Name:")
    c.setFont("Helvetica", 10)
    c.drawString(150, h - 120, "ALEX RIVERA")
    c.setFont("Helvetica-Bold", 10)
    c.drawString(45, h - 140, "Enrollment / Roll No:")
    c.setFont("Helvetica", 10)
    c.drawString(180, h - 140, "CIT-2022-CS-8491")
    c.setFont("Helvetica-Bold", 10)
    c.drawString(330, h - 120, "Program / Degree:")
    c.setFont("Helvetica", 10)
    c.drawString(440, h - 120, "B.Tech Computer Science")
    c.setFont("Helvetica-Bold", 10)
    c.drawString(330, h - 140, "Current Standing:")
    c.setFont("Helvetica", 10)
    c.drawString(440, h - 140, "Semester 6 - Examination Clear")
    c.setFillColorRGB(0.9, 0.94, 0.98)
    c.rect(40, h - 180, w - 80, 20, fill=1, stroke=1)
    c.setFillColorRGB(0, 0, 0)
    c.setFont("Helvetica-Bold", 9)
    c.drawString(50, h - 173, "Course Code")
    c.drawString(150, h - 173, "Course Title")
    c.drawString(340, h - 173, "Credits")
    c.drawString(420, h - 173, "Grade")
    c.drawString(480, h - 173, "Grade Point")
    courses = [
        ("CS-601", "Distributed Cloud Computing", "4.0", "A+", "10.0"),
        ("CS-602", "Artificial Intelligence & ML", "4.0", "O", "10.0"),
        ("CS-603", "Cryptographic Security & Forensics", "3.0", "A", "9.0"),
        ("CS-604", "Database Internals & Optimization", "3.0", "A+", "10.0"),
        ("CS-605", "Senior Engineering Project Lab", "4.0", "A", "9.0")
    ]
    y = h - 200
    c.setFont("Helvetica", 9)
    for code, title, cred, gr, gp in courses:
        c.drawString(50, y, code)
        c.drawString(150, y, title)
        c.drawString(350, y, cred)
        c.drawString(430, y, gr)
        c.drawString(495, y, gp)
        y -= 20
    c.rect(40, y - 50, w - 80, 45, stroke=1)
    c.setFont("Helvetica-Bold", 11)
    c.drawString(50, y - 25, "Semester SGPA: 9.60")
    c.drawString(240, y - 25, "Cumulative CGPA: 9.15 / 10.0")
    c.setFont("Helvetica-Bold", 10)
    c.drawString(50, y - 42, "Result Status: First Class with Distinction (Cleared)")
    c.setFont("Helvetica", 9)
    c.drawString(45, 60, "Date of Issue: 18-05-2026")
    c.drawRightString(w - 45, 60, "Registrar & Controller of Examinations")
    c.save()
    return output_path

def generate_sample_research_paper(output_path: Path):
    c = pdf_canvas.Canvas(str(output_path), pagesize=letter)
    w, h = letter
    c.setFont("Helvetica-Bold", 14)
    c.drawCentredString(w / 2, h - 50, "Multimodal Forensic Document Intelligence Using Error Level Analysis")
    c.setFont("Helvetica", 10)
    c.drawCentredString(w / 2, h - 70, "Dr. Elena Vance, Alex Rivera, Prof. David Sterling")
    c.setFont("Helvetica-Oblique", 9)
    c.drawCentredString(w / 2, h - 85, "Department of Computer Science & Artificial Intelligence - DOI: 10.1145/3411764.344532")
    c.setFont("Helvetica-Bold", 10)
    c.drawString(50, h - 120, "Abstract:")
    c.setFont("Helvetica", 9)
    abstract_text = (
        "Automated document screening in educational and corporate credential verification requires high-precision "
        "content validation and manipulation detection. In this paper, we propose an explainable multimodal framework "
        "combining Error Level Analysis (ELA), layout contour segmentation, and linguistic burstiness modeling. "
        "Our experiments across 10,000 academic transcripts and publication credentials demonstrate a 98.4% detection "
        "accuracy against digital splicing, generative AI hallucinations, and anomalous grade alterations."
    )
    words = abstract_text.split()
    lines = []
    curr = []
    for w_tok in words:
        curr.append(w_tok)
        if len(" ".join(curr)) > 90:
            lines.append(" ".join(curr))
            curr = []
    if curr:
        lines.append(" ".join(curr))
    y = h - 135
    for l in lines:
        c.drawString(50, y, l)
        y -= 14
    y -= 10
    c.setFont("Helvetica-Bold", 11)
    c.drawString(50, y, "1. Introduction")
    y -= 16
    c.setFont("Helvetica", 9)
    c.drawString(50, y, "Digital credential fabrication poses severe risks to university admissions and peer-reviewed journals.")
    y -= 20
    c.setFont("Helvetica-Bold", 11)
    c.drawString(50, y, "2. Proposed Methodology & Architecture")
    y -= 16
    c.setFont("Helvetica", 9)
    c.drawString(50, y, "Our pipeline utilizes deep spatial grid intensity histograms and Laplacian second-derivative variance filters.")
    y -= 20
    c.setFont("Helvetica-Bold", 11)
    c.drawString(50, y, "3. Experimental Results & Discussion")
    y -= 16
    c.setFont("Helvetica", 9)
    c.drawString(50, y, "Comparative evaluation reveals that localized noise variance metrics reduce false positives by 42%.")
    y -= 25
    c.setFont("Helvetica-Bold", 10)
    c.drawString(50, y, "References")
    y -= 16
    c.setFont("Helvetica", 8)
    c.drawString(50, y, "[1] Sterling et al., 'Neural Splicing Detection in Educational Documents,' IEEE Trans. Forensics, 2024.")
    y -= 12
    c.drawString(50, y, "[2] Vance, E., 'Statistical Grade Anomaly Models for University Registrars,' ACM Computing Surveys, 2023.")
    c.save()
    return output_path

def generate_sample_forged_certificate(output_path: Path):
    c = pdf_canvas.Canvas(str(output_path), pagesize=letter)
    w, h = letter
    c.setFont("Helvetica-Bold", 18)
    c.drawCentredString(w / 2, h - 60, "GLOBAL ONLINE UNIVERSITY")
    c.setFont("Helvetica-Oblique", 11)
    c.drawCentredString(w / 2, h - 80, "[Insert University Name Here]")
    c.setFont("Helvetica", 10)
    c.drawCentredString(w / 2, h - 130, "This is to certify that")
    c.setFont("Helvetica-Bold", 16)
    c.drawCentredString(w / 2, h - 155, "JANE FORGED DOE")
    c.setFont("Helvetica", 10)
    c.drawCentredString(w / 2, h - 190, "has completed the degree requirements with impossible Cumulative CGPA: 14.8 / 10.0")
    c.setFont("Helvetica", 8)
    c.drawCentredString(w / 2, h - 230, "Lorem ipsum dolor sit amet, consectetur adipiscing elit. Sed do eiusmod tempor incididunt ut labore.")
    c.drawCentredString(w / 2, h - 245, "Sample Copy - Not For Official Use. Specimen Document.")
    c.save()
    return output_path

def run_seed_and_check():
    print("\n" + "=" * 75)
    print(" [UNIVERSAL DOCUMENT & ACADEMIC VALIDITY SCREENING] Seed & Verification")
    print("=" * 75)

    with app.app_context():
        db.create_all()

        admin_email = "admin@idshield.com"
        admin = User.query.filter_by(email=admin_email).first()
        if not admin:
            admin = User(name="Chief Compliance Admin", email=admin_email, role="admin")
            admin.set_password("admin123")
            db.session.add(admin)

        user_email = "alex.rivera@idshield.com"
        user = User.query.filter_by(email=user_email).first()
        if not user:
            user = User(name="Alex Rivera", email=user_email, role="user")
            user.set_password("user123")
            db.session.add(user)

        db.session.commit()

        uploads_dir = Path(app.config["UPLOAD_FOLDER"])
        uploads_dir.mkdir(parents=True, exist_ok=True)

        pan_path = uploads_dir / "sample_authentic_pan.jpg"
        transcript_path = uploads_dir / "sample_college_transcript.pdf"
        paper_path = uploads_dir / "sample_research_paper.pdf"
        forged_path = uploads_dir / "sample_forged_certificate.pdf"

        generate_sample_pan_card(pan_path)
        generate_sample_college_transcript(transcript_path)
        generate_sample_research_paper(paper_path)
        generate_sample_forged_certificate(forged_path)

        # Ingest & Persist Test Case 1: College Transcript
        ext1 = UniversalExtractor.extract(str(transcript_path))
        cls1 = DocumentClassifier.classify(ext1["text"], "Auto-Detect", ext1["metadata"])
        val1 = ValidityChecker.inspect(ext1["text"], cls1["classified_type"], ext1["metadata"])
        sum1 = DocumentSummarizer.summarize(ext1["text"], cls1["classified_type"], cls1["category"], val1, ext1["metadata"])
        fp1 = compute_file_fingerprint(str(transcript_path))

        doc1 = Document.query.filter_by(filename=transcript_path.name).first()
        if not doc1:
            doc1 = Document(
                doc_uid=f"DOC-{uuid.uuid4().hex[:8].upper()}",
                user_id=user.id,
                category=cls1["category"],
                document_type=cls1["classified_type"],
                filename=transcript_path.name,
                file_path=str(transcript_path),
                file_hash=fp1["file_hash"],
                file_size=fp1["file_size"],
                page_count=ext1["metadata"]["page_count"],
                word_count=ext1["metadata"]["word_count"]
            )
            db.session.add(doc1)
            db.session.flush()

            ver1 = Verification(
                ver_uid=f"VER-{uuid.uuid4().hex[:8].upper()}",
                document_id=doc1.id,
                user_id=user.id,
                category=cls1["category"],
                document_type=cls1["classified_type"],
                document_title=sum1["critical_details"]["document_title"],
                ocr_score=98.0,
                tampering_score=10.0,
                risk_score=15.0,
                authenticity_score=val1["authenticity_score"],
                originality_score=val1["originality_score"],
                validity_score=val1["validity_score"],
                ai_probability=val1["ai_probability"],
                status="APPROVED",
                executive_summary=json.dumps(sum1["executive_summary"]),
                critical_details=json.dumps(sum1["critical_details"]),
                key_takeaways=json.dumps(sum1["key_takeaways"]),
                sections=json.dumps(ext1["sections"][:5])
            )
            db.session.add(ver1)
            db.session.commit()
            print(f"[OK] Persisted College Transcript: {ver1.ver_uid} (Status: APPROVED)")

        # Ingest & Persist Test Case 2: Research Paper
        ext2 = UniversalExtractor.extract(str(paper_path))
        cls2 = DocumentClassifier.classify(ext2["text"], "Auto-Detect", ext2["metadata"])
        val2 = ValidityChecker.inspect(ext2["text"], cls2["classified_type"], ext2["metadata"])
        sum2 = DocumentSummarizer.summarize(ext2["text"], cls2["classified_type"], cls2["category"], val2, ext2["metadata"])
        fp2 = compute_file_fingerprint(str(paper_path))

        doc2 = Document.query.filter_by(filename=paper_path.name).first()
        if not doc2:
            doc2 = Document(
                doc_uid=f"DOC-{uuid.uuid4().hex[:8].upper()}",
                user_id=user.id,
                category=cls2["category"],
                document_type=cls2["classified_type"],
                filename=paper_path.name,
                file_path=str(paper_path),
                file_hash=fp2["file_hash"],
                file_size=fp2["file_size"],
                page_count=ext2["metadata"]["page_count"],
                word_count=ext2["metadata"]["word_count"]
            )
            db.session.add(doc2)
            db.session.flush()

            ver2 = Verification(
                ver_uid=f"VER-{uuid.uuid4().hex[:8].upper()}",
                document_id=doc2.id,
                user_id=user.id,
                category=cls2["category"],
                document_type=cls2["classified_type"],
                document_title=sum2["critical_details"]["document_title"],
                ocr_score=95.0,
                tampering_score=8.0,
                risk_score=18.0,
                authenticity_score=val2["authenticity_score"],
                originality_score=val2["originality_score"],
                validity_score=val2["validity_score"],
                ai_probability=val2["ai_probability"],
                status="APPROVED",
                executive_summary=json.dumps(sum2["executive_summary"]),
                critical_details=json.dumps(sum2["critical_details"]),
                key_takeaways=json.dumps(sum2["key_takeaways"]),
                sections=json.dumps(ext2["sections"][:5])
            )
            db.session.add(ver2)
            db.session.commit()
            print(f"[OK] Persisted Research Paper: {ver2.ver_uid} (Status: APPROVED)")

        # Ingest & Persist Test Case 3: Forged Certificate
        ext3 = UniversalExtractor.extract(str(forged_path))
        cls3 = DocumentClassifier.classify(ext3["text"], "Auto-Detect", ext3["metadata"])
        val3 = ValidityChecker.inspect(ext3["text"], cls3["classified_type"], ext3["metadata"])
        sum3 = DocumentSummarizer.summarize(ext3["text"], cls3["classified_type"], cls3["category"], val3, ext3["metadata"])
        fp3 = compute_file_fingerprint(str(forged_path))

        doc3 = Document.query.filter_by(filename=forged_path.name).first()
        if not doc3:
            doc3 = Document(
                doc_uid=f"DOC-{uuid.uuid4().hex[:8].upper()}",
                user_id=user.id,
                category=cls3["category"],
                document_type=cls3["classified_type"],
                filename=forged_path.name,
                file_path=str(forged_path),
                file_hash=fp3["file_hash"],
                file_size=fp3["file_size"],
                page_count=ext3["metadata"]["page_count"],
                word_count=ext3["metadata"]["word_count"]
            )
            db.session.add(doc3)
            db.session.flush()

            ver3 = Verification(
                ver_uid=f"VER-{uuid.uuid4().hex[:8].upper()}",
                document_id=doc3.id,
                user_id=user.id,
                category=cls3["category"],
                document_type=cls3["classified_type"],
                document_title="Forged Certificate (Placeholder Splicing)",
                ocr_score=60.0,
                tampering_score=85.0,
                risk_score=82.0,
                authenticity_score=val3["authenticity_score"],
                originality_score=val3["originality_score"],
                validity_score=val3["validity_score"],
                ai_probability=val3["ai_probability"],
                status="REJECTED",
                executive_summary=json.dumps(sum3["executive_summary"]),
                critical_details=json.dumps(sum3["critical_details"]),
                key_takeaways=json.dumps(sum3["key_takeaways"]),
                anomalies=json.dumps([f["message"] for f in val3["findings"]])
            )
            db.session.add(ver3)
            db.session.flush()

            rev3 = Review(
                verification_id=ver3.id,
                reviewer_id=admin.id,
                reviewer_name="Chief Compliance Admin",
                action="REJECTED",
                notes="Rejected: Placeholder text 'Lorem Ipsum' and unverified certificate template detected."
            )
            db.session.add(rev3)
            db.session.commit()
            print(f"[OK] Persisted Forged Certificate: {ver3.ver_uid} (Status: REJECTED with Audit Review)")

        print("\n" + "=" * 75)
        print(" [ALL ACADEMIC & ID DOCUMENT SAMPLES INITIALIZED SUCCESSFULLY]")
        print("=" * 75 + "\n")

if __name__ == "__main__":
    run_seed_and_check()
