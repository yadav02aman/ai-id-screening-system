import re
import math
from datetime import datetime

class ValidityChecker:
    """
    Academic & Multi-Domain Content Validity, Authenticity & Originality Engine.

    Checks applied (in order):
    1. AI-Generated / Originality Analysis (burstiness, TTR, cliches)
       - Official docs (transcripts/certs) are EXEMPT from sentence-uniformity penalty
         because formal language is uniform by design. Only obvious cliche density is checked.
    2. Placeholder / Template / Generic-name Detection
    3. PDF Metadata & Software Tool Tampering (Canva, Photoshop, etc.)
    4. Domain-Specific Content Validity:
       - Transcripts: CGPA bounds, inflated marks cluster, missing institution, roll no.
       - Research Papers: Section integrity (Abstract, Intro, Methods, Results, Refs)
       - Certificates: Degree conferral clause, authority presence
    """

    AI_FORMULAIC_CLICHES = [
        r"\bin conclusion\b", r"\bit is (?:important|crucial|essential) to (?:note|remember|consider)\b",
        r"\ba testament to\b", r"\bdelve(?:s)? into\b", r"\bvibrant tapestry\b",
        r"\bnavigating the (?:complexities|intricacies)\b", r"\bmoreover,?\b", r"\bfurthermore,?\b",
        r"\bin today'?s (?:fast-paced|rapidly evolving) world\b", r"\bharnessing the power of\b",
        r"\bplays a pivotal role\b", r"\ba myriad of\b", r"\bholistic approach\b"
    ]

    SUSPICIOUS_PDF_PRODUCERS = [
        "canva", "photoshop", "gimp", "ilovepdf", "sejda", "pdfescape", "smallpdf", "pdf2go"
    ]

    # Generic/template name tokens that reveal an unfilled or fake document.
    # Only flagged when appearing as a VALUE after a name-label colon (not as a column header).
    GENERIC_NAME_TOKENS = [
        "student name", "candidate name", "your name", "name here",
        "full name", "enter name", "sample student", "test student",
        "first last", "john doe", "jane doe", "[name]",
    ]

    @classmethod
    def inspect(cls, text: str, doc_type: str, metadata: dict = None) -> dict:
        metadata = metadata or {}
        findings = []
        penalties = 0.0

        # 1. AI-Generated & Originality Analysis
        ai_prob, originality_score, ai_findings = cls._analyze_originality_and_ai(text, doc_type)
        if ai_prob >= 60.0:
            findings.append({
                "type": "Synthetic / AI-Generated Content",
                "severity": "HIGH" if ai_prob >= 75.0 else "MEDIUM",
                "score": ai_prob,
                "message": f"AI generation likelihood estimated at {ai_prob}%. Low sentence burstiness and formulaic clichés detected.",
                "details": ai_findings[:3]
            })
            penalties += (ai_prob / 100.0) * 30.0

        # 2. Template / Placeholder / Mock Data Detection
        placeholder_flags = cls._detect_placeholders(text)
        if placeholder_flags:
            for p in placeholder_flags:
                findings.append({
                    "type": "Placeholder / Template Detected",
                    "severity": "HIGH",
                    "score": 85.0,
                    "message": p,
                    "details": []
                })
                penalties += 25.0

        # 3. PDF Metadata & Software Tool Tampering
        meta_flags = cls._inspect_metadata_authenticity(metadata)
        if meta_flags:
            for mf in meta_flags:
                findings.append({
                    "type": "Digital Artifact Authenticity",
                    "severity": mf["severity"],
                    "score": mf["score"],
                    "message": mf["message"],
                    "details": []
                })
                penalties += mf["penalty"]

        # 4. Domain-Specific Content Validity
        domain_flags = []
        extracted_data = {}

        if "Transcript" in doc_type or "Marksheet" in doc_type or "Grade" in doc_type:
            domain_flags, extracted_data = cls._validate_transcript_content(text)
        elif "Research" in doc_type or "Academic Publication" in doc_type:
            domain_flags, extracted_data = cls._validate_research_paper_content(text)
        elif "Certificate" in doc_type or "Diploma" in doc_type:
            domain_flags, extracted_data = cls._validate_certificate_content(text)

        for df in domain_flags:
            findings.append(df)
            penalties += df.get("penalty", 15.0)

        # Composite Validity Calculation
        authenticity_score = round(max(5.0, min(99.0, 100.0 - penalties)), 1)
        validity_score = round(max(5.0, min(99.0, (authenticity_score * 0.6) + (originality_score * 0.4))), 1)

        # Determine Final Validity Status
        if validity_score >= 70.0 and not any(f["severity"] == "HIGH" for f in findings):
            validity_status = "VERIFIED_VALID"
            verdict_text = "Content validated successfully. Authentic formatting, structural consistency, and high originality confirmed."
        elif validity_score <= 40.0 or any(f["severity"] == "HIGH" for f in findings):
            validity_status = "INVALID_OR_FABRICATED"
            verdict_text = "High risk anomalies detected. Potential content fabrication, impossible grades, inflated scores, or synthetic data flagged."
        else:
            validity_status = "REQUIRES_VERIFICATION"
            verdict_text = "Moderate structural or originality discrepancies detected. Manual review suggested."

        return {
            "validity_score": validity_score,
            "authenticity_score": authenticity_score,
            "originality_score": originality_score,
            "ai_probability": ai_prob,
            "validity_status": validity_status,
            "verdict": verdict_text,
            "findings": findings,
            "extracted_academic_data": extracted_data
        }

    @classmethod
    def _analyze_originality_and_ai(cls, text: str, doc_type: str = "") -> tuple:
        """
        Estimates sentence burstiness and lexical diversity.
        Official academic documents (transcripts, certificates, marksheets) use
        formal, uniform language BY DESIGN — they are exempt from uniformity penalty.
        Only obvious cliche density is flagged for official document types.
        """
        sentences = [s.strip() for s in re.split(r"[.!?]+", text) if len(s.strip().split()) >= 3]
        if len(sentences) < 3:
            return 15.0, 85.0, []

        total_words = len(text.split())
        is_official_doc = any(kw in doc_type for kw in [
            "Transcript", "Marksheet", "Certificate", "Diploma", "Grade",
            "PAN", "Aadhaar", "Passport", "License", "Financial", "Legal"
        ])

        if total_words < 250 or is_official_doc:
            # For official/short docs: skip sentence-uniformity check entirely.
            # Only penalise heavy AI cliche density (5+ hits).
            cliche_matches = []
            for pat in cls.AI_FORMULAIC_CLICHES:
                found = re.findall(pat, text, re.I)
                if found:
                    cliche_matches.extend(found)

            words = [w.lower() for w in re.findall(r"\b[a-zA-Z]{3,}\b", text)]
            ttr = (len(set(words)) / float(max(len(words), 1))) if words else 0.6
            ai_prob = 10.0
            if len(cliche_matches) >= 5:
                ai_prob += min(25.0, len(cliche_matches) * 5.0)
            ai_prob = round(max(5.0, min(50.0, ai_prob)), 1)
            originality_score = round(max(50.0, min(98.0, 100.0 - ai_prob + (ttr * 10.0))), 1)
            findings = []
            if cliche_matches:
                findings.append(f"Some formulaic patterns found: {', '.join(set(cliche_matches)[:3])}")
            return ai_prob, originality_score, findings

        # Full analysis for long, non-official documents (essays, research papers, etc.)
        lengths = [len(s.split()) for s in sentences]
        mean_len = float(sum(lengths)) / max(len(lengths), 1)
        variance = float(sum((l - mean_len) ** 2 for l in lengths)) / max(len(lengths), 1)
        std_dev = math.sqrt(variance)

        cliche_matches = []
        for pat in cls.AI_FORMULAIC_CLICHES:
            found = re.findall(pat, text, re.I)
            if found:
                cliche_matches.extend(found)

        words = [w.lower() for w in re.findall(r"\b[a-zA-Z]{3,}\b", text)]
        ttr = (len(set(words)) / float(max(len(words), 1))) if words else 0.5

        ai_prob = 15.0
        if std_dev < 7.5:
            ai_prob += (7.5 - std_dev) * 3.5
        if len(cliche_matches) >= 3:
            ai_prob += min(30.0, len(cliche_matches) * 6.0)
        if ttr < 0.40 and len(words) > 150:
            ai_prob += 12.0

        ai_prob = round(max(5.0, min(90.0, ai_prob)), 1)
        originality_score = round(max(5.0, min(98.0, 100.0 - ai_prob + (ttr * 20.0))), 1)

        findings = []
        if len(cliche_matches) > 0:
            findings.append(f"Detected formulaic transition patterns: {', '.join(set(cliche_matches)[:4])}")
        if std_dev < 6.0:
            findings.append(f"Unusually uniform sentence length cadence (std: {std_dev:.1f} words)")

        return ai_prob, originality_score, findings

    @classmethod
    def _detect_placeholders(cls, text: str) -> list:
        flags = []
        t_low = text.lower()
        if "lorem ipsum" in t_low:
            flags.append("Standard dummy placeholder text 'Lorem Ipsum' detected in document body.")
        if re.search(r"\[insert (?:name|date|university|title) here\]", t_low):
            flags.append("Unfilled boilerplate placeholder token '[Insert ...]' detected.")
        if "sample copy - not for official use" in t_low or "specimen document" in t_low:
            flags.append("Document explicitly marked as a specimen or sample draft.")

        # Generic name placeholder detection:
        # Only trigger when the token appears as a VALUE after a name-label colon/dash,
        # e.g. "Student Name: Student Name" — NOT when it appears as a column header like
        # "Student Name: S. KARTHIKEYAN" (the real name follows the label).
        # Pattern: label colon THEN the same generic token (optionally with whitespace).
        generic_value_pattern = re.compile(
            r"(?:Student\s*Name|Candidate\s*Name|Name|Holder)\s*[:\-]\s*"
            r"(?:Student\s*Name|Candidate\s*Name|Your\s*Name|Name\s*Here|Full\s*Name|"
            r"Enter\s*Name|Sample\s*Student|Test\s*Student|First\s*Last|John\s*Doe|Jane\s*Doe|\[Name\])"
            r"(?:\s|$|,|;)",
            re.I
        )
        if generic_value_pattern.search(text):
            flags.append(
                "Generic placeholder name found as a field value (e.g. 'Name: Student Name') "
                "— indicates an unfilled document template."
            )

        # Also catch "john doe" / "jane doe" anywhere (they are almost never real names on official docs)
        if re.search(r"\bjohn\s+doe\b|\bjane\s+doe\b", t_low):
            flags.append("Generic test name 'John/Jane Doe' detected — indicates a template or fabricated document.")

        return flags

    @classmethod
    def _inspect_metadata_authenticity(cls, metadata: dict) -> list:
        flags = []
        producer = str(metadata.get("producer") or "").lower()
        creator = str(metadata.get("creator") or "").lower()

        for tool in cls.SUSPICIOUS_PDF_PRODUCERS:
            if tool in producer or tool in creator:
                flags.append({
                    "severity": "HIGH",
                    "score": 75.0,
                    "penalty": 25.0,
                    "message": (
                        f"PDF generated by graphic design / online editor software ('{tool.title()}'). "
                        "Highly irregular for official academic transcripts or publications."
                    )
                })
                break

        return flags

    @classmethod
    def _validate_transcript_content(cls, text: str) -> tuple:
        """
        Hardened transcript validity checks:
        1. CGPA bounds (> 10 = impossible)
        2. Statistically improbable perfect 10.0 CGPA + near-perfect subject marks
        3. Inflated marks cluster (avg >= 93 with 4+ subjects >= 95/100)
        4. Missing institution / university name
        5. Generic/placeholder name in name field
        6. Roll number extraction
        """
        flags = []
        data = {}
        t_low = text.lower()

        # --- Check 1: CGPA / SGPA bounds ---
        cgpa_match = re.search(r"\b(?:CGPA|SGPA|GPA)\s*[:\-]?\s*([0-9]+\.?[0-9]*)", text, re.I)
        if cgpa_match:
            try:
                cgpa_val = float(cgpa_match.group(1))
                data["cgpa"] = cgpa_val
                if cgpa_val > 10.0 or cgpa_val < 0.0:
                    flags.append({
                        "type": "Impossible Academic Grade",
                        "severity": "HIGH",
                        "score": 90.0,
                        "penalty": 40.0,
                        "message": (
                            f"Extracted CGPA ({cgpa_val}) is outside the valid range (0.0-10.0). "
                            "Fabricated or manipulated grade suspected."
                        )
                    })
                elif cgpa_val == 10.0:
                    # Perfect 10.0 combined with many near-perfect subject marks = extremely suspicious
                    high_mark_hits = re.findall(r"\b(9[5-9]|100)\b", text)
                    if len(high_mark_hits) >= 4:
                        flags.append({
                            "type": "Statistically Improbable Perfect Score",
                            "severity": "HIGH",
                            "score": 82.0,
                            "penalty": 32.0,
                            "message": (
                                f"CGPA of exactly 10.0 combined with {len(high_mark_hits)} subject "
                                "scores >= 95/100. This combination is statistically near-impossible "
                                "in a genuine transcript and strongly indicates grade tampering."
                            )
                        })
                elif cgpa_val > 4.0 and cgpa_val <= 5.0 and "scale 4.0" in t_low:
                    flags.append({
                        "type": "Grade Scale Conflict",
                        "severity": "HIGH",
                        "score": 80.0,
                        "penalty": 30.0,
                        "message": f"GPA ({cgpa_val}) exceeds the declared 4.0-point scale maximum."
                    })
            except ValueError:
                pass

        # --- Check 2: Inflated marks cluster ---
        # Detect patterns like "97/100", "99/100", "100/100"
        all_marks_raw = re.findall(r"\b([0-9]{2,3})\s*/\s*100\b", text)
        if len(all_marks_raw) >= 4:
            int_marks = []
            for m in all_marks_raw:
                try:
                    int_marks.append(int(m))
                except ValueError:
                    pass
            if int_marks:
                avg_mark = sum(int_marks) / len(int_marks)
                perfect_count = sum(1 for m in int_marks if m >= 95)
                if perfect_count >= 4 and avg_mark >= 93.0:
                    flags.append({
                        "type": "Suspicious Score Cluster — Inflated Marks",
                        "severity": "HIGH",
                        "score": 78.0,
                        "penalty": 28.0,
                        "message": (
                            f"{perfect_count} of {len(int_marks)} subject scores are >= 95/100 "
                            f"(average {avg_mark:.1f}/100). Such uniformly near-perfect scores are "
                            "extremely rare in authentic transcripts and indicate possible "
                            "grade falsification or digital manipulation."
                        )
                    })
                elif avg_mark >= 97.0:
                    flags.append({
                        "type": "Near-Perfect Score Average",
                        "severity": "MEDIUM",
                        "score": 60.0,
                        "penalty": 15.0,
                        "message": (
                            f"Average subject score {avg_mark:.1f}/100 across "
                            f"{len(int_marks)} subjects is statistically unusual. "
                            "Manual verification recommended."
                        )
                    })

        # --- Check 3: Missing institution / university name ---
        univ_match = re.search(
            r"\b([A-Z][a-zA-Z\s]{3,45}(?:University|Institute of Technology|Institute|College|Academy|School|Board|Vidyalaya|Vishwavidyalaya))\b",
            text
        )
        abbrev_match = re.search(
            r"\b(IIT\s+\w+|NIT\s+\w+|BITS\s+\w+|VIT\s+\w+|JNTU\w*|SPPU|GTU)\b",
            text, re.I
        )
        if univ_match:
            data["institution"] = univ_match.group(1).strip()
        elif abbrev_match:
            data["institution"] = abbrev_match.group(1).strip()
        else:
            flags.append({
                "type": "Missing Issuing Institution",
                "severity": "MEDIUM",
                "score": 55.0,
                "penalty": 18.0,
                "message": (
                    "No recognisable university, college, or institutional authority detected. "
                    "Authentic transcripts always identify their issuing body prominently."
                )
            })

        # --- Check 4: Roll / Student Registration Number ---
        roll_match = re.search(
            r"\b(?:Roll|Enrollment|Enrolment|Reg(?:istration)?|Register\s*No|Regd|Student\s*ID)\s*(?:No|Number|\.)?\.?\s*[:\-]?\s*([A-Za-z0-9\-_/]{3,25})",
            text, re.I
        )
        if roll_match:
            data["student_id"] = roll_match.group(1).strip()
        else:
            flags.append({
                "type": "Student ID Not Auto-Extracted",
                "severity": "LOW",
                "score": 20.0,
                "penalty": 5.0,
                "message": (
                    "Roll/Enrollment number not detected. May use a non-standard label format; "
                    "minor deduction applied."
                )
            })

        # --- Check 5: Semester / Examination Details ---
        sem_match = re.search(r"\b(?:Semester|Sem|Year)\s*[:\-]?\s*([0-9]|I|II|III|IV|V|VI|VII|VIII)", text, re.I)
        if sem_match:
            data["semester"] = f"Semester {sem_match.group(1)}"

        return flags, data

    @classmethod
    def _validate_research_paper_content(cls, text: str) -> tuple:
        flags = []
        data = {}
        t_low = text.lower()

        required_sections = [
            ("Abstract", r"\babstract\b"),
            ("Introduction", r"\bintroduction\b"),
            ("Methodology / Model", r"\b(?:methodology|proposed method|model architecture|approach)\b"),
            ("Results / Discussion", r"\b(?:experimental results|evaluation|results and discussion)\b"),
            ("References / Bibliography", r"\b(?:references|bibliography)\b")
        ]

        missing_sections = []
        for sec_name, sec_regex in required_sections:
            if not re.search(sec_regex, t_low):
                missing_sections.append(sec_name)

        if len(missing_sections) >= 3:
            flags.append({
                "type": "Incomplete Academic Paper Structure",
                "severity": "HIGH",
                "score": 70.0,
                "penalty": 25.0,
                "message": f"Missing core scientific sections: {', '.join(missing_sections)}."
            })
        elif missing_sections:
            flags.append({
                "type": "Partial Academic Structure",
                "severity": "LOW",
                "score": 30.0,
                "penalty": 8.0,
                "message": f"Expected section '{missing_sections[0]}' was not explicitly delineated."
            })

        # DOI extraction
        doi_match = re.search(r"\b(10\.\d{4,9}/[-._;()/:A-Za-z0-9]+)\b", text)
        if doi_match:
            data["doi"] = doi_match.group(1)

        return flags, data

    @classmethod
    def _validate_certificate_content(cls, text: str) -> tuple:
        flags = []
        data = {}

        if not re.search(r"(?:degree of|diploma in|certificate of|conferred upon)", text, re.I):
            flags.append({
                "type": "Missing Conferral Clause",
                "severity": "MEDIUM",
                "score": 50.0,
                "penalty": 15.0,
                "message": "Certificate lacks a formal degree conferral clause or authority declaration."
            })

        # Recipient Name
        name_match = re.search(
            r"(?:conferred upon|awarded to|certify that)\s*([A-Z\s]{3,35})(?:\s*has|\s*for|\s*,|\s*\n)",
            text, re.I
        )
        if name_match:
            data["recipient_name"] = name_match.group(1).strip()

        return flags, data
