import os
import uuid
import json
from datetime import datetime
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
from werkzeug.utils import secure_filename
from sqlalchemy import desc

from database import db, init_db
from models import User, Document, Verification, Review
from utils.universal_extractor import UniversalExtractor
from utils.document_classifier import DocumentClassifier
from utils.validity_checker import ValidityChecker
from utils.document_summarizer import DocumentSummarizer
from utils.ocr_engine import OCREngine, compute_file_fingerprint
from utils.face_verify import FaceVerifier
from utils.fraud_detector import FraudDetector
from utils.risk_engine import RiskEngine

app = Flask(__name__)
CORS(app, resources={r"/api/*": {"origins": "*"}}, supports_credentials=True)

# Configurations
UPLOAD_FOLDER = Path(__file__).resolve().parent / "uploads"
UPLOAD_FOLDER.mkdir(parents=True, exist_ok=True)
app.config["UPLOAD_FOLDER"] = str(UPLOAD_FOLDER)
app.config["MAX_CONTENT_LENGTH"] = int(os.environ.get("MAX_CONTENT_LENGTH", 32 * 1024 * 1024))
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "default-dev-secret-key-2026")

ALLOWED_EXTENSIONS = {
    "pdf", "docx", "doc", "txt", "md", "csv", "tsv",
    "png", "jpg", "jpeg", "webp", "bmp"
}

def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS

# Initialize Database & Run Automatic Table Creation
init_db(app)


# -----------------------------------------------------------------------------
# System & Health Check Endpoints
# -----------------------------------------------------------------------------
@app.route("/", methods=["GET"])
@app.route("/api/health", methods=["GET"])
def health_check():
    """Returns service health and active database status."""
    db_status = "Connected"
    try:
        from sqlalchemy import text
        db.session.execute(text("SELECT 1"))
    except Exception as e:
        db_status = f"Degraded ({str(e)})"

    return jsonify({
        "status": "healthy",
        "service": "Universal Document & Academic Validity Screening API",
        "version": "2.5.0",
        "timestamp": datetime.utcnow().isoformat(),
        "database_status": db_status,
        "supported_formats": ["PDF", "DOCX", "TXT", "CSV", "Images (PNG, JPG, WEBP)"],
        "capabilities": [
            "Executive Summarization",
            "Initial Critical Information Extraction (First Place)",
            "Academic Content Validity & CGPA/Bounds Sanity",
            "Digital Artifact Authenticity & Metadata Integrity",
            "AI-Generated Text & Originality Detection",
            "Identity Proof OCR & Biometric Verification"
        ]
    }), 200


# -----------------------------------------------------------------------------
# Authentication Endpoints
# -----------------------------------------------------------------------------
@app.route("/api/register", methods=["POST"])
def register():
    """Registers a new user or compliance reviewer."""
    data = request.get_json() or {}
    name = (data.get("name") or "").strip()
    email = (data.get("email") or "").strip().lower()
    password = data.get("password") or ""
    role = (data.get("role") or "user").strip().lower()

    if not name or not email or not password:
        return jsonify({"error": "Name, email, and password are required fields."}), 400

    if len(password) < 6:
        return jsonify({"error": "Password must be at least 6 characters long."}), 400

    existing_user = User.query.filter_by(email=email).first()
    if existing_user:
        return jsonify({"error": "An account with this email address already exists."}), 400

    try:
        new_user = User(
            name=name,
            email=email,
            role="admin" if role == "admin" else "user"
        )
        new_user.set_password(password)
        db.session.add(new_user)
        db.session.commit()

        print(f"[AUTH REGISTRATION] [OK] User created: {email} (ID: {new_user.id}, Role: {new_user.role})")
        return jsonify({
            "message": "User registered successfully.",
            "user": new_user.to_dict()
        }), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": f"Failed to register user: {str(e)}"}), 500


@app.route("/api/login", methods=["POST"])
def login():
    """Authenticates credentials and returns user profile."""
    data = request.get_json() or {}
    email = (data.get("email") or "").strip().lower()
    password = data.get("password") or ""

    if not email or not password:
        return jsonify({"error": "Email and password are required."}), 400

    user = User.query.filter_by(email=email).first()
    if not user or not user.check_password(password):
        return jsonify({"error": "Invalid email or password."}), 401

    token = f"token_{user.id}_{uuid.uuid4().hex[:16]}"
    return jsonify({
        "message": "Login successful.",
        "token": token,
        "user": user.to_dict()
    }), 200


# -----------------------------------------------------------------------------
# Universal Document & Screening Pipeline
# -----------------------------------------------------------------------------
@app.route("/api/verification/start", methods=["POST"])
def start_verification():
    """
    Universal Multi-Modal Screening & Summarization Pipeline:
    1. Ingest document (PDF, DOCX, TXT, CSV, or Image)
    2. Extract universal text, structure, tables, and metadata
    3. Auto-classify document domain (Transcript, Research Paper, Certificate, ID, etc.)
    4. Analyze Content Validity, Authenticity, and Originality / AI-generated likelihood
    5. Execute Image / OCR / Biometric forensics if image format
    6. Synthesize Executive Summary and extract Critical Information in First Place
    7. Calculate composite risk matrix and persist to database
    """
    if "document" not in request.files:
        return jsonify({"error": "No document file uploaded."}), 400

    doc_file = request.files["document"]
    if doc_file.filename == "" or not allowed_file(doc_file.filename):
        return jsonify({
            "error": "Unsupported file format. Please upload PDF, Word (.docx), Text (.txt), CSV, or Images."
        }), 400

    user_id_raw = request.form.get("user_id")
    try:
        user_id = int(user_id_raw) if user_id_raw else 1
    except ValueError:
        user_id = 1

    # Ensure valid user
    user = User.query.get(user_id)
    if not user:
        first_user = User.query.first()
        if first_user:
            user_id = first_user.id
        else:
            default_user = User(name="Academic Scholar", email="scholar@university.edu", role="user")
            default_user.set_password("user123")
            db.session.add(default_user)
            db.session.commit()
            user_id = default_user.id

    selected_type = request.form.get("document_type", "Auto-Detect").strip()
    expected_name = request.form.get("expected_name", "").strip()

    doc_uid = f"DOC-{uuid.uuid4().hex[:8].upper()}"
    ver_uid = f"VER-{uuid.uuid4().hex[:8].upper()}"

    # 1. Save Document File
    orig_doc_name = secure_filename(doc_file.filename)
    doc_filename = f"{doc_uid}_{orig_doc_name}"
    doc_saved_path = UPLOAD_FOLDER / doc_filename
    doc_file.save(str(doc_saved_path))

    # 2. Universal File Extraction (PDF, DOCX, TXT, CSV, Images)
    extraction = UniversalExtractor.extract(str(doc_saved_path))
    doc_text = extraction["text"]
    metadata = extraction["metadata"]
    sections = extraction["sections"]
    is_image = metadata.get("is_image", False) or doc_saved_path.suffix.lower() in [".png", ".jpg", ".jpeg", ".webp", ".bmp"]

    # 3. File Fingerprinting & Duplicate Check
    fingerprint = compute_file_fingerprint(str(doc_saved_path))
    file_hash = fingerprint["file_hash"]
    existing_doc = Document.query.filter_by(file_hash=file_hash).first()
    is_duplicate = existing_doc is not None

    # 4. Optional Selfie Ingestion (if provided for ID cards)
    selfie_file = request.files.get("selfie")
    selfie_saved_path = None
    selfie_filename = None
    if selfie_file and selfie_file.filename != "" and allowed_file(selfie_file.filename):
        orig_selfie_name = secure_filename(selfie_file.filename)
        selfie_filename = f"selfie_{doc_uid}_{orig_selfie_name}"
        selfie_saved_path = UPLOAD_FOLDER / selfie_filename
        selfie_file.save(str(selfie_saved_path))

    # 5. Image Preprocessing & OCR Forensics (if image)
    ocr_conf = 88.0
    extracted_fields = {}
    tampering_data = {"tampering_score": 10.0, "is_suspicious": False, "anomalies": []}
    face_data = {"similarity_score": None, "has_selfie": False, "face_detected": False}

    if is_image:
        ocr_text, ocr_conf, ocr_fields, _ = OCREngine.extract_text_and_fields(
            str(doc_saved_path), selected_type, fingerprint
        )
        if len(ocr_text.strip()) > len(doc_text.strip()):
            doc_text = ocr_text
        extracted_fields.update(ocr_fields)
        tampering_data = FraudDetector.inspect(str(doc_saved_path), fingerprint)
        face_data = FaceVerifier.verify(
            str(doc_saved_path),
            str(selfie_saved_path) if selfie_saved_path else None
        )

    # 6. Automated Document Classification
    classification = DocumentClassifier.classify(doc_text, selected_type, metadata)
    classified_type = classification["classified_type"]
    category = classification["category"]

    # 7. Authenticity, Content Validity & Originality Check
    validity_result = ValidityChecker.inspect(doc_text, classified_type, metadata)

    # Merge anomalies
    all_anomalies = []
    if tampering_data.get("anomalies"):
        all_anomalies.extend(tampering_data["anomalies"])
    for f in validity_result.get("findings", []):
        all_anomalies.append(f"{f['type']}: {f['message']}")

    # 8. Executive Summarization & First Place Critical Details Extraction
    summary_data = DocumentSummarizer.summarize(
        doc_text, classified_type, category, validity_result, metadata
    )
    critical_details = summary_data["critical_details"]
    executive_summary = summary_data["executive_summary"]
    key_takeaways = summary_data["key_takeaways"]

    # If identity proof fields were extracted, enrich critical details
    if extracted_fields.get("document_number"):
        critical_details["identifier"] = extracted_fields["document_number"]
    if extracted_fields.get("full_name"):
        critical_details["holder_name"] = extracted_fields["full_name"]

    # 9. Dynamic Risk & Screening Status Evaluation
    risk_data = RiskEngine.calculate_risk(
        ocr_conf=ocr_conf,
        tampering_data={
            "tampering_score": max(tampering_data.get("tampering_score", 10.0), 100.0 - validity_result.get("authenticity_score", 90.0)),
            "anomalies": all_anomalies
        },
        face_data=face_data,
        expected_name=expected_name,
        extracted_fields=extracted_fields,
        is_duplicate=is_duplicate
    )

    # Unified Final Status Decision
    # Synthesizes ValidityChecker status + RiskEngine decision with calibrated thresholds.
    # Key principle: genuine official documents should PASS unless there is strong evidence
    # of forgery. Thresholds are intentionally generous to avoid false positives on real docs.
    val_status = validity_result.get("validity_status")
    risk_score_val = risk_data.get("risk_score", 0)
    validity_score_val = validity_result.get("validity_score", 85.0)
    high_severity_flags = [f for f in validity_result.get("findings", []) if f.get("severity") == "HIGH"]

    if val_status == "INVALID_OR_FABRICATED" or risk_score_val >= 72.0:
        final_status = "REJECTED"
        decision_text = f"Rejected: {validity_result.get('verdict')} Risk factor: {risk_data.get('decision_rationale')}"
    elif val_status == "VERIFIED_VALID" and risk_score_val < 50.0 and len(high_severity_flags) == 0:
        # Strong clean signal from both validity and risk engine — approve unconditionally
        final_status = "APPROVED"
        decision_text = f"Approved / Verified Valid: {validity_result.get('verdict')}"
    elif val_status == "REQUIRES_VERIFICATION" or risk_score_val >= 50.0:
        final_status = "MANUAL_REVIEW"
        decision_text = f"Review Required: {validity_result.get('verdict')}"
    else:
        final_status = "APPROVED"
        decision_text = f"Approved / Verified Valid: {validity_result.get('verdict')}"

    # 10. Persist Document Record
    document_record = Document(
        doc_uid=doc_uid,
        user_id=user_id,
        category=category,
        document_type=classified_type,
        filename=doc_filename,
        file_path=str(doc_saved_path),
        file_hash=file_hash,
        file_size=metadata.get("file_size_kb", 0) * 1024,
        dimensions=fingerprint.get("dimensions", "N/A"),
        aspect_ratio=fingerprint.get("aspect_ratio", 1.0),
        sharpness_score=fingerprint.get("sharpness_score", 0.0),
        mean_brightness=fingerprint.get("mean_brightness", 0.0),
        contrast_score=fingerprint.get("contrast_score", 0.0),
        page_count=metadata.get("page_count", 1),
        word_count=metadata.get("word_count", len(doc_text.split())),
        is_duplicate=is_duplicate
    )
    db.session.add(document_record)
    db.session.flush()

    # 11. Persist Verification Record
    verification_record = Verification(
        ver_uid=ver_uid,
        document_id=document_record.id,
        user_id=user_id,
        category=category,
        document_type=classified_type,
        document_title=critical_details.get("document_title", classified_type),
        ocr_score=ocr_conf,
        face_score=face_data.get("similarity_score"),
        tampering_score=tampering_data.get("tampering_score", 0.0),
        consistency_score=risk_data.get("consistency_score", 90.0),
        risk_score=risk_data.get("risk_score", 20.0),
        authenticity_score=validity_result.get("authenticity_score", 90.0),
        originality_score=validity_result.get("originality_score", 95.0),
        validity_score=validity_result.get("validity_score", 90.0),
        ai_probability=validity_result.get("ai_probability", 10.0),
        status=final_status,
        executive_summary=json.dumps(executive_summary),
        critical_details=json.dumps(critical_details),
        key_takeaways=json.dumps(key_takeaways),
        extracted_fields=json.dumps(extracted_fields),
        risk_breakdown=json.dumps(risk_data.get("factors", [])),
        anomalies=json.dumps(all_anomalies),
        sections=json.dumps(sections[:10]),
        selfie_path=str(selfie_saved_path) if selfie_saved_path else None
    )
    db.session.add(verification_record)
    db.session.flush()

    # 12. Create audit review if flagged
    if final_status in ["MANUAL_REVIEW", "REJECTED"]:
        initial_review = Review(
            verification_id=verification_record.id,
            reviewer_id=None,
            reviewer_name="AI Automated Sentinel",
            action=final_status,
            notes=decision_text
        )
        db.session.add(initial_review)

    db.session.commit()

    print(f"[SCREENING PIPELINE] [DONE] {ver_uid} ({classified_type}) -> Status: {final_status} (Validity: {verification_record.validity_score}%, Originality: {verification_record.originality_score}%)")

    # Format complete JSON response
    return jsonify({
        "success": True,
        "verification_id": verification_record.id,
        "ver_uid": ver_uid,
        "document_id": document_record.id,
        "doc_uid": doc_uid,
        "category": category,
        "document_type": classified_type,
        "document_title": critical_details.get("document_title"),
        "status": final_status,
        "validity_status": val_status,
        "decision_rationale": decision_text,
        # FIRST PLACE HERO INFORMATION
        "critical_details": critical_details,
        "executive_summary": executive_summary,
        "key_takeaways": key_takeaways,
        "scores": {
            "validity_score": verification_record.validity_score,
            "authenticity_score": verification_record.authenticity_score,
            "originality_score": verification_record.originality_score,
            "ai_probability": verification_record.ai_probability,
            "risk_score": verification_record.risk_score,
            "ocr_confidence": ocr_conf,
            "tampering_score": tampering_data.get("tampering_score", 0.0),
            "consistency_score": risk_data.get("consistency_score", 90.0)
        },
        "extracted_fields": extracted_fields,
        "risk_breakdown": risk_data.get("factors", []),
        "anomalies": all_anomalies,
        "sections": sections[:10],
        "metadata": metadata,
        "document_url": f"/api/uploads/{doc_filename}",
        "selfie_url": f"/api/uploads/{selfie_filename}" if selfie_filename else None,
        "created_at": verification_record.created_at.isoformat()
    }), 201


@app.route("/api/verification/history/<int:user_id>", methods=["GET"])
def get_user_history(user_id):
    """Returns user's verification & screening history newest-first."""
    verifications = (
        Verification.query.filter_by(user_id=user_id)
        .order_by(desc(Verification.created_at))
        .all()
    )

    records = []
    for v in verifications:
        v_dict = v.to_dict()
        if v.document:
            v_dict["document_info"] = v.document.to_dict()
            v_dict["document_url"] = f"/api/uploads/{v.document.filename}"
        if v.selfie_path:
            v_dict["selfie_url"] = f"/api/uploads/{Path(v.selfie_path).name}"
        records.append(v_dict)

    return jsonify({
        "user_id": user_id,
        "total": len(records),
        "history": records
    }), 200


@app.route("/api/verification/<int:verification_id>", methods=["GET"])
def get_verification_detail(verification_id):
    """Returns full details, critical information, summaries, and reviews."""
    v = Verification.query.get(verification_id)
    if not v:
        return jsonify({"error": "Verification not found."}), 404

    v_dict = v.to_dict()
    if v.document:
        v_dict["document_info"] = v.document.to_dict()
        v_dict["document_url"] = f"/api/uploads/{v.document.filename}"
    if v.selfie_path:
        v_dict["selfie_url"] = f"/api/uploads/{Path(v.selfie_path).name}"

    reviews = [r.to_dict() for r in v.reviews]
    v_dict["reviews"] = reviews

    return jsonify(v_dict), 200


# -----------------------------------------------------------------------------
# Admin & Compliance Reviewer Endpoints
# -----------------------------------------------------------------------------
@app.route("/api/admin/dashboard", methods=["GET"])
def admin_dashboard():
    """Returns admin stats and categorized verification queue."""
    total = Verification.query.count()
    approved = Verification.query.filter_by(status="APPROVED").count()
    pending = Verification.query.filter_by(status="MANUAL_REVIEW").count()
    rejected = Verification.query.filter_by(status="REJECTED").count()
    high_risk = Verification.query.filter(Verification.risk_score >= 60.0).count()

    all_verifications = (
        Verification.query.order_by(desc(Verification.created_at)).limit(100).all()
    )

    cases = []
    for v in all_verifications:
        v_dict = v.to_dict()
        v_dict["user_name"] = v.user.name if v.user else "Unknown"
        v_dict["user_email"] = v.user.email if v.user else "Unknown"
        if v.document:
            v_dict["document_info"] = v.document.to_dict()
            v_dict["document_url"] = f"/api/uploads/{v.document.filename}"
        if v.selfie_path:
            v_dict["selfie_url"] = f"/api/uploads/{Path(v.selfie_path).name}"
        v_dict["reviews"] = [r.to_dict() for r in v.reviews]
        cases.append(v_dict)

    return jsonify({
        "stats": {
            "total_verifications": total,
            "approved_cases": approved,
            "pending_reviews": pending,
            "rejected_cases": rejected,
            "high_risk_cases": high_risk,
            "approval_rate": round((approved / float(max(total, 1))) * 100.0, 1)
        },
        "verifications": cases
    }), 200


@app.route("/api/admin/reviews/<int:verification_id>", methods=["POST"])
def submit_admin_review(verification_id):
    """Submits manual compliance audit determination (APPROVED, REJECTED, MANUAL_REVIEW)."""
    v = Verification.query.get(verification_id)
    if not v:
        return jsonify({"error": "Verification record not found."}), 404

    data = request.get_json() or {}
    action = (data.get("action") or "").strip().upper()
    notes = (data.get("notes") or "").strip()
    reviewer_id = data.get("reviewer_id")
    reviewer_name = (data.get("reviewer_name") or "Compliance Officer").strip()

    if action not in ["APPROVED", "REJECTED", "MANUAL_REVIEW"]:
        return jsonify({"error": "Action must be APPROVED, REJECTED, or MANUAL_REVIEW."}), 400

    if not notes or len(notes) < 5:
        return jsonify({"error": "A mandatory review justification note (min 5 characters) is required."}), 400

    try:
        v.status = action
        v.updated_at = datetime.utcnow()

        new_review = Review(
            verification_id=v.id,
            reviewer_id=reviewer_id,
            reviewer_name=reviewer_name,
            action=action,
            notes=notes
        )
        db.session.add(new_review)
        db.session.commit()

        print(f"[ADMIN REVIEW] [OK] Case {v.ver_uid} updated to {action} by {reviewer_name}")
        return jsonify({
            "message": f"Verification status updated to {action} successfully.",
            "verification": v.to_dict(),
            "review": new_review.to_dict()
        }), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": f"Failed to persist review: {str(e)}"}), 500


@app.route("/api/uploads/<path:filename>", methods=["GET"])
def serve_upload(filename):
    """Serves uploaded documents and previews safely."""
    return send_from_directory(app.config["UPLOAD_FOLDER"], filename)


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    print("=" * 65)
    print(f" [UNIVERSAL DOCUMENT & ACADEMIC SCREENING] Backend Initialized")
    print(f" Listening on http://localhost:{port}")
    print(f" Supported: PDF, DOCX, TXT, CSV, Images")
    print("=" * 65)
    app.run(host="0.0.0.0", port=port, debug=False)
