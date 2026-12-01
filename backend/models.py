from datetime import datetime
import json
from database import db
from werkzeug.security import generate_password_hash, check_password_hash

class User(db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), default="user", nullable=False)  # 'user' or 'admin'
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Relationships
    documents = db.relationship("Document", backref="user", lazy=True, cascade="all, delete-orphan")
    verifications = db.relationship("Verification", backref="user", lazy=True, cascade="all, delete-orphan")
    reviews = db.relationship("Review", backref="reviewer", lazy=True)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "email": self.email,
            "role": self.role,
            "created_at": self.created_at.isoformat() if self.created_at else None
        }


class Document(db.Model):
    __tablename__ = "documents"

    id = db.Column(db.Integer, primary_key=True)
    doc_uid = db.Column(db.String(50), unique=True, nullable=False, index=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    category = db.Column(db.String(50), default="GENERAL")  # ACADEMIC, GOVERNMENT_ID, RESEARCH, PROFESSIONAL
    document_type = db.Column(db.String(100), nullable=False)
    filename = db.Column(db.String(255), nullable=False)
    file_path = db.Column(db.String(500), nullable=False)
    file_hash = db.Column(db.String(64), nullable=False, index=True)
    file_size = db.Column(db.Integer, nullable=False)
    dimensions = db.Column(db.String(50), default="N/A")
    aspect_ratio = db.Column(db.Float, default=1.0)
    sharpness_score = db.Column(db.Float, default=0.0)
    mean_brightness = db.Column(db.Float, default=0.0)
    contrast_score = db.Column(db.Float, default=0.0)
    page_count = db.Column(db.Integer, default=1)
    word_count = db.Column(db.Integer, default=0)
    is_duplicate = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Relationship to verification
    verifications = db.relationship("Verification", backref="document", lazy=True, cascade="all, delete-orphan")

    def to_dict(self):
        return {
            "id": self.id,
            "doc_uid": self.doc_uid,
            "user_id": self.user_id,
            "category": self.category,
            "document_type": self.document_type,
            "filename": self.filename,
            "file_hash": self.file_hash,
            "file_size": self.file_size,
            "dimensions": self.dimensions,
            "aspect_ratio": self.aspect_ratio,
            "sharpness_score": self.sharpness_score,
            "mean_brightness": self.mean_brightness,
            "contrast_score": self.contrast_score,
            "page_count": self.page_count,
            "word_count": self.word_count,
            "is_duplicate": self.is_duplicate,
            "created_at": self.created_at.isoformat() if self.created_at else None
        }


class Verification(db.Model):
    __tablename__ = "verifications"

    id = db.Column(db.Integer, primary_key=True)
    ver_uid = db.Column(db.String(50), unique=True, nullable=False, index=True)
    document_id = db.Column(db.Integer, db.ForeignKey("documents.id"), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    category = db.Column(db.String(50), default="GENERAL")
    document_type = db.Column(db.String(100), nullable=False)
    document_title = db.Column(db.String(255), nullable=True)

    # Scores
    ocr_score = db.Column(db.Float, nullable=False, default=85.0)
    face_score = db.Column(db.Float, nullable=True)
    tampering_score = db.Column(db.Float, nullable=False, default=0.0)
    consistency_score = db.Column(db.Float, nullable=False, default=90.0)
    risk_score = db.Column(db.Float, nullable=False, default=20.0)
    authenticity_score = db.Column(db.Float, nullable=False, default=90.0)
    originality_score = db.Column(db.Float, nullable=False, default=95.0)
    validity_score = db.Column(db.Float, nullable=False, default=90.0)
    ai_probability = db.Column(db.Float, nullable=False, default=10.0)

    # Status: APPROVED, MANUAL_REVIEW, REJECTED, VERIFIED_VALID, REQUIRES_VERIFICATION, INVALID_OR_FABRICATED
    status = db.Column(db.String(50), nullable=False, default="APPROVED")

    # Rich Content & Insights
    executive_summary = db.Column(db.Text, default="[]")
    critical_details = db.Column(db.Text, default="{}")
    key_takeaways = db.Column(db.Text, default="[]")
    extracted_fields = db.Column(db.Text, default="{}")
    risk_breakdown = db.Column(db.Text, default="[]")
    anomalies = db.Column(db.Text, default="[]")
    sections = db.Column(db.Text, default="[]")
    selfie_path = db.Column(db.String(500), nullable=True)

    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationship to reviews
    reviews = db.relationship("Review", backref="verification", lazy=True, cascade="all, delete-orphan")

    def to_dict(self):
        def parse_json(val, fallback):
            if not val:
                return fallback
            try:
                return json.loads(val)
            except Exception:
                return fallback

        return {
            "id": self.id,
            "ver_uid": self.ver_uid,
            "document_id": self.document_id,
            "user_id": self.user_id,
            "category": self.category,
            "document_type": self.document_type,
            "document_title": self.document_title or self.document_type,
            "ocr_score": round(self.ocr_score, 1) if self.ocr_score is not None else 85.0,
            "face_score": round(self.face_score, 1) if self.face_score is not None else None,
            "tampering_score": round(self.tampering_score, 1) if self.tampering_score is not None else 0.0,
            "consistency_score": round(self.consistency_score, 1) if self.consistency_score is not None else 90.0,
            "risk_score": round(self.risk_score, 1) if self.risk_score is not None else 20.0,
            "authenticity_score": round(self.authenticity_score, 1) if self.authenticity_score is not None else 90.0,
            "originality_score": round(self.originality_score, 1) if self.originality_score is not None else 95.0,
            "validity_score": round(self.validity_score, 1) if self.validity_score is not None else 90.0,
            "ai_probability": round(self.ai_probability, 1) if self.ai_probability is not None else 10.0,
            "status": self.status,
            "executive_summary": parse_json(self.executive_summary, []),
            "critical_details": parse_json(self.critical_details, {}),
            "key_takeaways": parse_json(self.key_takeaways, []),
            "extracted_fields": parse_json(self.extracted_fields, {}),
            "risk_breakdown": parse_json(self.risk_breakdown, []),
            "anomalies": parse_json(self.anomalies, []),
            "sections": parse_json(self.sections, []),
            "has_selfie": bool(self.selfie_path),
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None
        }


class Review(db.Model):
    __tablename__ = "reviews"

    id = db.Column(db.Integer, primary_key=True)
    verification_id = db.Column(db.Integer, db.ForeignKey("verifications.id"), nullable=False)
    reviewer_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=True)
    reviewer_name = db.Column(db.String(100), nullable=False)
    action = db.Column(db.String(50), nullable=False)  # APPROVED, REJECTED, MANUAL_REVIEW
    notes = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            "id": self.id,
            "verification_id": self.verification_id,
            "reviewer_id": self.reviewer_id,
            "reviewer_name": self.reviewer_name,
            "action": self.action,
            "notes": self.notes,
            "created_at": self.created_at.isoformat() if self.created_at else None
        }
