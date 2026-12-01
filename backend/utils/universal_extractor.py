import os
import re
import csv
from pathlib import Path
from pypdf import PdfReader
from docx import Document

class UniversalExtractor:
    """
    Universal Multi-Format Document Ingestion Engine:
    Extracts text, metadata, structural sections, and tabular elements from:
    - PDF Files (Research papers, college transcripts, e-books, reports)
    - Microsoft Word Documents (.docx)
    - Tabular Datasets (.csv, .tsv)
    - Plain Text / Markdown (.txt, .md)
    - Image Formats (.png, .jpg, .jpeg, .webp, .bmp)
    """

    @classmethod
    def extract(cls, file_path: str) -> dict:
        p = Path(file_path)
        ext = p.suffix.lower()

        metadata = {
            "file_name": p.name,
            "file_size_kb": round(p.stat().st_size / 1024, 1),
            "file_type": ext.replace(".", "").upper(),
            "page_count": 1,
            "has_tables": False,
            "is_image": False,
            "producer": None,
            "creation_date": None,
            "modification_date": None
        }

        full_text = ""
        sections = []
        tables_data = []

        if ext == ".pdf":
            full_text, sections, metadata_info, tables_data = cls._extract_pdf(file_path)
            metadata.update(metadata_info)

        elif ext in [".docx", ".doc"]:
            full_text, sections, has_tables, tables_data = cls._extract_docx(file_path)
            metadata["has_tables"] = has_tables

        elif ext in [".txt", ".md"]:
            full_text = cls._extract_text(file_path)
            sections = cls._split_into_sections(full_text)

        elif ext in [".csv", ".tsv"]:
            full_text, tabular_info = cls._extract_csv(file_path)
            metadata["has_tables"] = True
            metadata["tabular_data"] = tabular_info
            sections = [{"title": "Data Sheet Overview", "content": full_text[:2000]}]

        elif ext in [".png", ".jpg", ".jpeg", ".webp", ".bmp"]:
            metadata["is_image"] = True
            return {
                "text": "",
                "sections": [],
                "metadata": metadata,
                "tables": []
            }

        else:
            try:
                full_text = p.read_text(encoding="utf-8")
            except Exception:
                full_text = p.read_text(encoding="latin-1", errors="ignore")
            sections = cls._split_into_sections(full_text)

        words = full_text.split()
        metadata["word_count"] = len(words)
        metadata["character_count"] = len(full_text)
        metadata["estimated_reading_time_min"] = max(1, round(len(words) / 200, 1))

        return {
            "text": full_text.strip(),
            "sections": sections,
            "metadata": metadata,
            "tables": tables_data
        }

    @staticmethod
    def _extract_pdf(file_path: str):
        reader = PdfReader(file_path)
        pages_text = []
        sections = []
        tables = []

        # Extract PDF metadata
        pdf_meta = reader.metadata or {}
        producer = str(pdf_meta.get("/Producer") or pdf_meta.get("Producer") or "")
        creator = str(pdf_meta.get("/Creator") or pdf_meta.get("Creator") or "")
        creation_date = str(pdf_meta.get("/CreationDate") or "")
        mod_date = str(pdf_meta.get("/ModDate") or "")

        for i, page in enumerate(reader.pages):
            txt = page.extract_text() or ""
            if txt.strip():
                pages_text.append(txt)
                sections.append({
                    "title": f"Page {i + 1}",
                    "content": txt.strip()
                })

        full_text = "\n\n".join(pages_text)

        # Look for table-like patterns in text (lines with multiple numbers or tabs)
        has_table_patterns = bool(re.search(r"(\b[A-Za-z0-9\-]+\s{2,}\d+\s{2,}\d+)", full_text))

        meta_info = {
            "page_count": len(reader.pages),
            "producer": producer if producer else "Standard PDF Engine",
            "creator": creator if creator else "N/A",
            "creation_date": creation_date,
            "modification_date": mod_date,
            "has_tables": has_table_patterns
        }

        return full_text, sections, meta_info, tables

    @staticmethod
    def _extract_docx(file_path: str):
        doc = Document(file_path)
        sections = []
        tables_data = []

        current_heading = "Document Content"
        current_content = []

        for p in doc.paragraphs:
            text = p.text.strip()
            if not text:
                continue

            if p.style.name.startswith("Heading"):
                if current_content:
                    sections.append({
                        "title": current_heading,
                        "content": "\n".join(current_content)
                    })
                    current_content = []
                current_heading = text
            else:
                current_content.append(text)

        if current_content:
            sections.append({
                "title": current_heading,
                "content": "\n".join(current_content)
            })

        # Extract tables
        has_tables = len(doc.tables) > 0
        for i, table in enumerate(doc.tables):
            table_rows = []
            for row in table.rows:
                row_vals = [cell.text.strip() for cell in row.cells]
                if any(row_vals):
                    table_rows.append(row_vals)
            if table_rows:
                tables_data.append({
                    "table_index": i + 1,
                    "rows": table_rows[:20]
                })

        full_text = "\n\n".join([f"=== {s['title']} ===\n{s['content']}" for s in sections])
        return full_text, sections, has_tables, tables_data

    @staticmethod
    def _extract_text(file_path: str) -> str:
        p = Path(file_path)
        try:
            return p.read_text(encoding="utf-8")
        except Exception:
            return p.read_text(encoding="latin-1", errors="ignore")

    @staticmethod
    def _extract_csv(file_path: str) -> tuple:
        rows = []
        with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
            reader = csv.reader(f)
            for i, r in enumerate(reader):
                if i < 50:
                    rows.append(" | ".join(r))
        text = "\n".join(rows)
        tabular_info = {"sample_rows": len(rows)}
        return text, tabular_info

    @staticmethod
    def _split_into_sections(text: str) -> list:
        paragraphs = [p.strip() for p in text.split("\n\n") if len(p.strip()) > 20]
        sections = []
        for i, p in enumerate(paragraphs[:10]):
            sections.append({
                "title": f"Section {i + 1}",
                "content": p
            })
        return sections
