import re

class DocumentClassifier:
    """
    Universal Multi-Domain Document Classifier:
    Automatically classifies any uploaded file into:
    - Academic & College Documents:
        * College Transcript / Marksheet
        * Degree Certificate / Diploma
        * Research Paper / Journal Article
        * Study Material / Lecture Notes
        * Academic Assignment / Essay
        * Course Syllabus / Curriculum Guide
    - Government & KYC Documents:
        * PAN Card, Aadhaar Card, Passport, Driving License
    - Professional & General:
        * Financial Report, Legal Contract, Resume / CV, General Article
    """

    DOMAINS_MAP = {
        "College Transcript / Marksheet": [
            r"transcript", r"mark\s*sheet", r"grade\s*card", r"statement of marks",
            r"sgpa", r"cgpa", r"semester\s*(?:[1-8]|i|ii|iii|iv|v|vi|vii|viii)",
            r"credit(?:s)?", r"course code", r"roll\s*(?:no|number)", r"enrollment\s*(?:no|number)",
            r"academic year", r"examination\s*(?:held in|results)", r"total marks",
            r"provisional certificate", r"controller of examinations"
        ],
        "Degree Certificate / Diploma": [
            r"hereby confers upon", r"degree of (?:bachelor|master|doctor)",
            r"diploma in", r"has been duly admitted to the degree",
            r"convocation", r"vice-chancellor", r"chancellor", r"registrar",
            r"under the seal of the university", r"first class with distinction",
            r"board of governors", r"honoris causa"
        ],
        "Research Paper / Academic Publication": [
            r"\babstract\b", r"\bmethodology\b", r"\brelated work\b",
            r"experimental results", r"\bdiscussion\b", r"\breferences\b",
            r"doi:", r"ieee", r"arxiv", r"conclusion\b", r"et al\.",
            r"proceedings of", r"journal of", r"keywords:", r"peer-reviewed"
        ],
        "Study Material / Lecture Notes": [
            r"lecture notes", r"chapter\s*\d+", r"unit\s*(?:[1-5]|i|ii|iii|iv|v)",
            r"learning objectives", r"recommended reading", r"module\s*\d+",
            r"textbook", r"study material", r"practice problems", r"key concepts",
            r"summary of unit", r"professor\s*notes"
        ],
        "Academic Assignment / Essay": [
            r"assignment\s*(?:no|number)?", r"submitted by", r"submitted to",
            r"course title", r"problem\s*\d+", r"solution:", r"student id",
            r"term paper", r"essay on", r"submission date", r"due date"
        ],
        "Course Syllabus / Curriculum Guide": [
            r"syllabus", r"course outline", r"grading policy", r"prerequisites",
            r"weekly schedule", r"office hours", r"textbooks and references",
            r"course description", r"academic integrity policy"
        ],
        "PAN Card": [
            r"income tax department", r"permanent account number", r"govt\. of india",
            r"father'?s name", r"[A-Z]{5}[0-9]{4}[A-Z]"
        ],
        "Aadhaar Card": [
            r"aadhaar", r"unique identification authority of india", r"uidai",
            r"मेरा आधार", r"मेरी पहचान", r"government of india", r"\d{4}\s\d{4}\s\d{4}"
        ],
        "Passport": [
            r"republic of india", r"passport", r"type\s*/\s*type", r"country code", r"p<ind"
        ],
        "Driving License": [
            r"driving licen[cs]e", r"motor vehicles act", r"transport department",
            r"union of india", r"valid till", r"dl no"
        ],
        "Business / Financial Report": [
            r"balance sheet", r"cash flow", r"ebitda", r"revenue", r"fiscal year",
            r"operating margin", r"shareholder", r"financial statement"
        ],
        "Legal Contract / Agreement": [
            r"agreement", r"terms and conditions", r"whereas", r"governing law",
            r"jurisdiction", r"confidentiality", r"indemnification", r"in witness whereof"
        ],
        "Resume / Curriculum Vitae": [
            r"curriculum vitae", r"\bresume\b", r"work experience", r"employment history",
            r"technical skills", r"career objective", r"certifications"
        ]
    }

    @classmethod
    def classify(cls, text: str, user_selected_type: str = None, metadata: dict = None) -> dict:
        text_lower = text.lower()
        scores = {}

        for domain, patterns in cls.DOMAINS_MAP.items():
            score = 0
            for pattern in patterns:
                matches = re.findall(pattern, text_lower)
                if matches:
                    score += 15 * len(matches)
            scores[domain] = min(score, 100)

        best_match = max(scores, key=scores.get) if scores else "General Document"
        best_score = scores.get(best_match, 0)

        # Map to high-level category
        category = "GENERAL"
        if any(ac in best_match for ac in ["Transcript", "Certificate", "Research Paper", "Study Material", "Assignment", "Syllabus"]):
            category = "ACADEMIC"
        elif any(id_doc in best_match for id_doc in ["PAN", "Aadhaar", "Passport", "Driving"]):
            category = "GOVERNMENT_ID"
        elif any(cr in best_match for cr in ["Financial", "Legal", "Resume"]):
            category = "PROFESSIONAL"

        if best_score >= 25:
            classified_type = best_match
            confidence = float(best_score)
        elif user_selected_type and user_selected_type not in ["Auto-Detect", "ALL"]:
            classified_type = user_selected_type
            confidence = 70.0
            if any(ac in user_selected_type for ac in ["Transcript", "Certificate", "Research", "Study", "Assignment"]):
                category = "ACADEMIC"
        else:
            classified_type = "General Academic / Study Document"
            confidence = 50.0
            category = "ACADEMIC"

        return {
            "classified_type": classified_type,
            "category": category,
            "confidence": min(confidence, 98.0),
            "match_scores": scores
        }
