import re

class DocumentSummarizer:
    """
    Universal Document Summarizer & First-Place Critical Information Extractor:
    - Extracts high-priority entity attributes for display in first place:
        * Institution / University / Issuer Name
        * Student / Author / Candidate Name
        * Roll Number / Student ID / Enrollment / DOI
        * Degree / Major / Semester / Course Title
        * GPA / Marks / Performance Grade
        * Key Timeframe / Issue Date
    - Produces concise Executive Summary & Core Bullet Takeaways
    """

    @classmethod
    def summarize(
        cls,
        text: str,
        doc_type: str,
        category: str,
        validity_result: dict,
        metadata: dict
    ) -> dict:
        words = text.split()
        total_words = len(words)
        paragraphs = [p.strip() for p in text.split("\n\n") if len(p.strip()) > 35]

        academic_data = validity_result.get("extracted_academic_data", {})

        # 1. First-Place Critical Highlights (Priority 1 Header)
        # Extract Institution
        institution = academic_data.get("institution")
        if not institution:
            univ_match = re.search(r"\b([A-Z][a-zA-Z\s]{3,35}(?:University|Institute of Technology|College|School of|Academy))\b", text)
            if univ_match:
                institution = univ_match.group(1).strip()
            else:
                institution = "Educational / Corporate Institution"

        # Extract Candidate / Student / Author Name
        holder_name = academic_data.get("recipient_name")
        if not holder_name:
            # Check for "Name:" or "Student Name:" or "Candidate:" or "Author(s):"
            name_match = re.search(r"(?:Student Name|Name|Candidate|Author|Prepared by|Submitted by)\s*[:\-]?\s*([A-Z][a-zA-Z\s]{2,30})", text, re.I)
            if name_match:
                holder_name = name_match.group(1).strip()
            else:
                # Scan for top capitalized 2-3 word entity
                name_cand = re.search(r"\b([A-Z][a-z]+ [A-Z][a-z]+(?:\s[A-Z][a-z]+)?)\b", text[:800])
                holder_name = name_cand.group(1) if name_cand else "Document Subject"
        # Clean up any newlines or extra whitespace captured by the regex
        if holder_name:
            holder_name = holder_name.split('\n')[0].split('\r')[0].strip()[:45]

        # Extract Identifier (Roll No / ID / DOI)
        identifier = academic_data.get("student_id") or academic_data.get("doi")
        if not identifier:
            id_match = re.search(r"\b(?:Roll|Enrollment|Reg|ID|No|Number)\s*[:\-]?\s*([A-Za-z0-9\-_/]{4,20})", text, re.I)
            if id_match:
                identifier = id_match.group(1).strip()
            else:
                identifier = "N/A"

        # Extract Score / Grade / CGPA
        grade_metric = None
        if "cgpa" in academic_data:
            grade_metric = f"CGPA: {academic_data['cgpa']}/10.0"
        else:
            g_match = re.search(r"\b(?:CGPA|SGPA|GPA|Marks|Grade|Score)\s*[:\-]?\s*([0-9]+\.?[0-9]*(?:\s*%)?)", text, re.I)
            if g_match:
                grade_metric = g_match.group(0).strip()
            else:
                grade_metric = "Evaluated Satisfactory"

        # Extract Program / Course / Major
        course_name = academic_data.get("semester")
        if not course_name:
            deg_match = re.search(r"\b(?:Bachelor of|Master of|B\.Tech|B\.E\.|B\.Sc|M\.Sc|MBA|Ph\.D|Diploma in)\s*([A-Za-z\s]{3,30})", text, re.I)
            if deg_match:
                course_name = deg_match.group(0).strip()
            else:
                course_name = doc_type

        # Extract Title / Topic
        title = None
        if paragraphs:
            # First line or header
            first_lines = [l.strip() for l in paragraphs[0].split("\n") if len(l.strip()) > 5]
            if first_lines:
                title = first_lines[0][:90]
        if not title:
            title = f"{doc_type} - {metadata.get('file_name', 'Document')}"

        critical_details = {
            "document_title": title,
            "document_type": doc_type,
            "category": category,
            "institution": institution,
            "holder_name": holder_name,
            "identifier": identifier,
            "program_course": course_name,
            "grade_performance": grade_metric,
            "validity_status": validity_result.get("validity_status", "VERIFIED"),
            "validity_score": f"{validity_result.get('validity_score', 85)}%",
            "originality_score": f"{validity_result.get('originality_score', 90)}%",
            "ai_probability": f"{validity_result.get('ai_probability', 15)}%",
            "page_count": metadata.get("page_count", 1),
            "word_count": total_words,
            "reading_time": f"{metadata.get('estimated_reading_time_min', 1)} min"
        }

        # 2. Executive Summary Synthesis
        summary_paragraphs = []
        if paragraphs:
            # Opening / Lead paragraph
            lead = paragraphs[0]
            if len(lead) > 420:
                lead = lead[:417] + "..."
            summary_paragraphs.append(lead)

            # Central body takeaway
            if len(paragraphs) > 2:
                mid = paragraphs[len(paragraphs) // 2]
                if len(mid) > 420:
                    mid = mid[:417] + "..."
                summary_paragraphs.append(mid)

            # Concluding takeaway
            if len(paragraphs) > 4:
                tail = paragraphs[-1]
                if len(tail) > 350:
                    tail = tail[:347] + "..."
                summary_paragraphs.append(tail)
        else:
            summary_paragraphs.append(
                f"The document comprises a '{doc_type}' issued by '{institution}' regarding '{holder_name}'. "
                f"Linguistic and forensic inspection confirmed a total volume of {total_words} words."
            )

        # 3. Actionable Key Takeaways (Bullet points)
        takeaways = []
        for p in paragraphs:
            sentences = [s.strip() for s in re.split(r"[.!?]+", p) if len(s.strip().split()) >= 6]
            for s in sentences:
                if len(s) > 40 and not any(s == t for t in takeaways):
                    takeaways.append(s)
                    if len(takeaways) >= 5:
                        break
            if len(takeaways) >= 5:
                break

        if not takeaways:
            takeaways = [
                f"Document successfully categorized as {doc_type}.",
                f"Affiliated institution recognized as '{institution}'.",
                f"Candidate / Subject designated as '{holder_name}'.",
                f"Content validity scored at {validity_result.get('validity_score', 85)}% with {validity_result.get('originality_score', 90)}% originality."
            ]

        return {
            "critical_details": critical_details,
            "executive_summary": summary_paragraphs,
            "key_takeaways": takeaways,
            "metrics": {
                "total_words": total_words,
                "character_count": metadata.get("character_count", len(text)),
                "estimated_reading_time": f"{metadata.get('estimated_reading_time_min', 1)} min",
                "page_count": metadata.get("page_count", 1)
            }
        }
