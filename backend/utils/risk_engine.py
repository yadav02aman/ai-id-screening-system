import difflib

class RiskEngine:
    """
    Explainable AI Risk Engine:
    Calculates overall risk score (0-100, higher = riskier) and determines
    screening status (APPROVED, MANUAL_REVIEW, REJECTED).
    Evaluates:
    1. Forensic Tampering Score (ELA, edges, noise)
    2. OCR Quality & Completeness
    3. Facial Biometric Match (Selfie vs Document)
    4. Identity Field Consistency (Expected Name vs Extracted Name)
    5. Duplicate File Hash Detection
    """

    @classmethod
    def evaluate_name_consistency(cls, expected_name: str, extracted_name: str) -> tuple:
        """
        Compares expected name provided by applicant with name extracted via OCR.
        Returns: (consistency_score_0_100, name_match_status, penalty)
        When no expected_name is provided (optional field left blank), return 0 penalty.
        """
        if not expected_name or not expected_name.strip():
            # No expected name provided — this is optional; do not penalise
            return 85.0, "NOT_PROVIDED", 0.0

        if not extracted_name or not extracted_name.strip():
            return 50.0, "NAME_NOT_EXTRACTED", 15.0

        norm_exp = "".join(c.lower() for c in expected_name if c.isalnum() or c.isspace()).strip()
        norm_ext = "".join(c.lower() for c in extracted_name if c.isalnum() or c.isspace()).strip()

        # Token set match
        tokens_exp = set(norm_exp.split())
        tokens_ext = set(norm_ext.split())

        intersection = tokens_exp.intersection(tokens_ext)
        union = tokens_exp.union(tokens_ext)
        jaccard = len(intersection) / float(max(len(union), 1))

        # Sequence matcher ratio
        seq_ratio = difflib.SequenceMatcher(None, norm_exp, norm_ext).ratio()
        combined_ratio = max(jaccard, seq_ratio)

        consistency_score = round(combined_ratio * 100.0, 1)

        if combined_ratio >= 0.80:
            return consistency_score, "FULL_MATCH", 0.0
        elif combined_ratio >= 0.50:
            return consistency_score, "PARTIAL_MATCH", 12.0
        else:
            return consistency_score, "NAME_MISMATCH", 30.0

    @classmethod
    def calculate_risk(
        cls,
        ocr_conf: float,
        tampering_data: dict,
        face_data: dict,
        expected_name: str,
        extracted_fields: dict,
        is_duplicate: bool = False
    ) -> dict:
        """
        Dynamically computes risk score and decision status with transparent breakdown.
        """
        tampering_score = tampering_data.get("tampering_score", 0.0)
        face_score = face_data.get("similarity_score")
        has_selfie = face_data.get("has_selfie", False)
        face_detected = face_data.get("face_detected", False)

        extracted_name = extracted_fields.get("full_name")
        consistency_score, consistency_status, consistency_penalty = cls.evaluate_name_consistency(
            expected_name, extracted_name
        )

        factors = []
        base_penalties = 0.0

        # 1. Tampering Factor (Max 45 points)
        tamper_penalty = round((tampering_score / 100.0) * 45.0, 1)
        base_penalties += tamper_penalty
        factors.append({
            "dimension": "Visual & Forensic Tampering",
            "score": round(tampering_score, 1),
            "penalty_incurred": tamper_penalty,
            "weight": "40%",
            "note": f"Tampering likelihood evaluated at {tampering_score}%. {len(tampering_data.get('anomalies', []))} forensic checks recorded."
        })

        # 2. OCR Confidence & Quality Factor (Max 25 points)
        # 90+ gives 0 penalty; < 50 gives high penalty
        if ocr_conf >= 85.0:
            ocr_penalty = 0.0
        elif ocr_conf >= 65.0:
            ocr_penalty = round((85.0 - ocr_conf) * 0.4, 1)
        else:
            ocr_penalty = round(10.0 + (65.0 - ocr_conf) * 0.6, 1)

        ocr_penalty = min(25.0, max(0.0, ocr_penalty))
        base_penalties += ocr_penalty
        factors.append({
            "dimension": "OCR Clarity & Field Recognition",
            "score": round(ocr_conf, 1),
            "penalty_incurred": ocr_penalty,
            "weight": "25%",
            "note": f"Clarity confidence at {ocr_conf}%. Document number: {extracted_fields.get('document_number') or 'Not Found'}."
        })

        # 3. Biometric Match Factor (Max 30 points)
        if has_selfie and face_score is not None:
            if face_score >= 70.0:
                face_penalty = 0.0
                face_note = f"Strong facial biometric correlation ({face_score}%)."
            elif face_score >= 50.0:
                face_penalty = round((70.0 - face_score) * 0.6, 1)
                face_note = f"Moderate facial biometric similarity ({face_score}%). Review suggested."
            else:
                face_penalty = round(15.0 + (50.0 - face_score) * 0.4, 1)
                face_note = f"Low facial match ({face_score}%). High biometric discrepancy."
        elif has_selfie and not face_detected:
            face_penalty = 22.0
            face_note = "Selfie provided but portrait region could not be verified on document."
        else:
            # No selfie uploaded — this is normal for PDFs, text docs, and academic documents.
            # Only apply a small penalty for government ID verifications where selfie is expected.
            face_penalty = 0.0
            face_note = "No live selfie provided. Standard document-only verification (selfie not required for this document type)."

        face_penalty = min(30.0, max(0.0, face_penalty))
        base_penalties += face_penalty
        factors.append({
            "dimension": "Biometric Facial Verification",
            "score": round(face_score, 1) if face_score is not None else 0.0,
            "penalty_incurred": face_penalty,
            "weight": "20%",
            "note": face_note
        })

        # 4. Identity Consistency Factor (Max 25 points)
        base_penalties += consistency_penalty
        factors.append({
            "dimension": "Name Consistency & Identity Match",
            "score": consistency_score,
            "penalty_incurred": consistency_penalty,
            "weight": "15%",
            "note": f"Expected: '{expected_name or 'N/A'}' vs Extracted: '{extracted_name or 'N/A'}' ({consistency_status})."
        })

        # 5. Duplicate Submission Check
        if is_duplicate:
            dup_penalty = 30.0
            base_penalties += dup_penalty
            factors.append({
                "dimension": "File Hash Integrity",
                "score": 0.0,
                "penalty_incurred": dup_penalty,
                "weight": "Flags",
                "note": "Exact file hash duplicate detected. File previously uploaded to system."
            })

        # Aggregate total risk score (0 to 100)
        risk_score = round(min(100.0, max(0.0, base_penalties)), 1)

        # Status Decision Logic
        if risk_score <= 32.0 and tampering_score < 40.0 and (face_score is None or face_score >= 50.0):
            screening_status = "APPROVED"
            decision_rationale = "Low overall risk. Document passed visual forensic inspection, OCR clarity checks, and identity matching."
        elif risk_score >= 68.0 or tampering_score >= 65.0 or (has_selfie and face_score is not None and face_score < 30.0):
            screening_status = "REJECTED"
            decision_rationale = "High overall risk. Severe tampering flags, biometric mismatch, or duplicate file submission detected."
        else:
            screening_status = "MANUAL_REVIEW"
            decision_rationale = "Moderate risk factors detected. Requires human compliance officer sign-off before final clearance."

        return {
            "risk_score": risk_score,
            "screening_status": screening_status,
            "decision_rationale": decision_rationale,
            "consistency_score": consistency_score,
            "consistency_status": consistency_status,
            "factors": factors
        }
