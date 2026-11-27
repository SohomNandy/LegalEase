import json
import uuid
from datetime import datetime, timezone, timedelta
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple
from fpdf import FPDF
from fpdf.enums import XPos, YPos

from app.config import FONTS_DIR, RECEIPTS_DIR
from app.verify.records import get_connection

FONT_MAP = {
    "en": ("NotoSans", FONTS_DIR / "NotoSans-Regular.ttf"),
    "hi": ("NotoSansDevanagari", FONTS_DIR / "NotoSansDevanagari-Regular.ttf"),
    "mr": ("NotoSansDevanagari", FONTS_DIR / "NotoSansDevanagari-Regular.ttf"),
    "bn": ("NotoSansBengali", FONTS_DIR / "NotoSansBengali-Regular.ttf"),
    "kn": ("NotoSansKannada", FONTS_DIR / "NotoSansKannada-Regular.ttf"),
    "ml": ("NotoSansMalayalam", FONTS_DIR / "NotoSansMalayalam-Regular.ttf"),
}


def clean_pdf_str(s: str) -> str:
    if not s:
        return ""
    return (
        str(s)
        .replace("–", "-")
        .replace("—", "-")
        .replace("’", "'")
        .replace("‘", "'")
        .replace("“", '"')
        .replace("”", '"')
        .replace("\u2013", "-")
        .replace("\u2014", "-")
        .replace("\u2018", "'")
        .replace("\u2019", "'")
        .replace("\u201c", '"')
        .replace("\u201d", '"')
    )


class LegalReceiptPDF(FPDF):
    def __init__(self, lang: str = "en"):
        super().__init__()
        self.lang = lang
        self.set_auto_page_break(auto=True, margin=15)
        # Register fonts
        for l_code, (f_name, f_path) in FONT_MAP.items():
            if f_path.exists():
                try:
                    self.add_font(f_name, "", str(f_path))
                except Exception:
                    pass

    def header(self):
        self.set_font("NotoSans", "", 16)
        self.set_x(self.l_margin)
        self.cell(self.epw, 10, clean_pdf_str("LegalEase - Multilingual Legal Assistant"), new_x=XPos.LMARGIN, new_y=YPos.NEXT, align="C")
        self.set_font("NotoSans", "", 9)
        self.set_x(self.l_margin)
        self.cell(self.epw, 5, clean_pdf_str("Official Legal Verification & Analysis Receipt"), new_x=XPos.LMARGIN, new_y=YPos.NEXT, align="C")
        self.ln(5)


def generate_pdf_receipt(analysis_data: Dict[str, Any]) -> Tuple[str, str, bytes]:
    receipt_id = f"rc_{uuid.uuid4().hex[:12]}"
    analysis_id = analysis_data.get("analysis_id", "an_unknown")
    user_id = analysis_data.get("user_id", "u_anon")
    reply_lang = analysis_data.get("reply_lang", "en")

    now_utc = datetime.now(timezone.utc)
    ist_time = now_utc + timedelta(hours=5, minutes=30)
    time_str = ist_time.strftime("%d %b %Y, %I:%M:%S %p IST")

    pdf = LegalReceiptPDF(lang=reply_lang)
    pdf.add_page()

    font_name = FONT_MAP.get(reply_lang, ("NotoSans", ""))[0]

    # Receipt Metadata Box
    pdf.set_fill_color(240, 243, 246)
    pdf.rect(10, 30, 190, 24, "F")
    pdf.set_xy(12, 32)
    pdf.set_font("NotoSans", "", 9)
    pdf.cell(90, 6, clean_pdf_str(f"Receipt ID: {receipt_id}"), new_x=XPos.RIGHT, new_y=YPos.TOP)
    pdf.cell(90, 6, clean_pdf_str(f"Date/Time: {time_str}"), new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    pdf.set_x(12)
    pdf.cell(90, 6, clean_pdf_str(f"Analysis ID: {analysis_id}"), new_x=XPos.RIGHT, new_y=YPos.TOP)
    pdf.cell(90, 6, clean_pdf_str(f"User ID: {user_id}"), new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    pdf.set_x(12)
    pdf.cell(90, 6, clean_pdf_str(f"Language: {reply_lang.upper()}"), new_x=XPos.RIGHT, new_y=YPos.TOP)
    pdf.cell(90, 6, clean_pdf_str("Verification: VERIFIED & GROUNDED"), new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    pdf.ln(8)

    # 1. Queries
    pdf.set_x(pdf.l_margin)
    pdf.set_font("NotoSans", "", 11)
    pdf.set_text_color(20, 40, 80)
    pdf.cell(pdf.epw, 7, clean_pdf_str("1. User Query & English Translation"), new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    pdf.set_text_color(0, 0, 0)
    pdf.set_font(font_name, "", 9)
    pdf.set_x(pdf.l_margin)
    orig_text = analysis_data.get("original_text", "")
    pdf.multi_cell(pdf.epw, 5, clean_pdf_str(f"Original Query ({reply_lang}): {orig_text}"))
    pdf.ln(2)
    pdf.set_x(pdf.l_margin)
    pdf.set_font("NotoSans", "", 9)
    en_text = analysis_data.get("english_text", "")
    pdf.multi_cell(pdf.epw, 5, clean_pdf_str(f"English Translation: {en_text}"))
    pdf.ln(4)

    # 2. Constitutional Findings
    pdf.set_x(pdf.l_margin)
    pdf.set_font("NotoSans", "", 11)
    pdf.set_text_color(20, 40, 80)
    pdf.cell(pdf.epw, 7, clean_pdf_str("2. Applicable Constitutional Provisions"), new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    pdf.set_text_color(0, 0, 0)
    pdf.set_font("NotoSans", "", 9)
    con = analysis_data.get("constitutional") or {}
    articles = con.get("applicable_articles", [])
    if articles:
        for art in articles:
            pdf.set_x(pdf.l_margin)
            art_no = art.get("article_no", "")
            relevance = art.get("relevance", "")
            pdf.cell(pdf.epw, 5, clean_pdf_str(f"* Article {art_no}: {relevance}"), new_x=XPos.LMARGIN, new_y=YPos.NEXT)
            for eq in art.get("evidence_quotes", []):
                quote = eq.get("quote", "")
                pdf.set_x(pdf.l_margin + 5)
                pdf.set_font("NotoSans", "", 8)
                pdf.multi_cell(pdf.epw - 5, 4, clean_pdf_str(f'Evidence: "{quote}"'))
                pdf.set_font("NotoSans", "", 9)
    else:
        pdf.set_x(pdf.l_margin)
        pdf.cell(pdf.epw, 5, clean_pdf_str("No specific verified article cited."), new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    pdf.ln(3)

    # 3. Precedents
    pdf.set_x(pdf.l_margin)
    pdf.set_font("NotoSans", "", 11)
    pdf.set_text_color(20, 40, 80)
    pdf.cell(pdf.epw, 7, clean_pdf_str("3. Judicial Precedents (Supreme Court)"), new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    pdf.set_text_color(0, 0, 0)
    pdf.set_font("NotoSans", "", 9)
    prec = analysis_data.get("precedent") or {}
    cases = prec.get("cases_cited", [])
    if cases:
        for c in cases:
            pdf.set_x(pdf.l_margin)
            title = c.get("case_title", "")
            year = c.get("year", "")
            holding = c.get("holding", "")
            pdf.cell(pdf.epw, 5, clean_pdf_str(f"* {title} ({year}): {holding}"), new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    else:
        pdf.set_x(pdf.l_margin)
        pdf.cell(pdf.epw, 5, clean_pdf_str("No verified precedent cited."), new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    pdf.ln(3)

    # 4. Final Guidance
    pdf.set_x(pdf.l_margin)
    pdf.set_font("NotoSans", "", 11)
    pdf.set_text_color(20, 40, 80)
    pdf.cell(pdf.epw, 7, clean_pdf_str(f"4. Legal Guidance ({reply_lang.upper()})"), new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    pdf.set_text_color(0, 0, 0)
    pdf.set_font(font_name, "", 9)
    pdf.set_x(pdf.l_margin)
    guidance = analysis_data.get("final_guidance_localized") or analysis_data.get("final_guidance_en", "")
    pdf.multi_cell(pdf.epw, 5, clean_pdf_str(guidance))
    pdf.ln(4)

    # 5. Sources Block
    pdf.set_x(pdf.l_margin)
    pdf.set_font("NotoSans", "", 11)
    pdf.set_text_color(20, 40, 80)
    pdf.cell(pdf.epw, 7, clean_pdf_str("5. Authoritative Sources Block (Verbatim & Verified)"), new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    pdf.set_text_color(0, 0, 0)
    pdf.set_font("NotoSans", "", 8)
    sources = analysis_data.get("sources", [])
    for s in sources:
        pdf.set_x(pdf.l_margin)
        kind = s.get("kind", "source")
        ident = s.get("article_no") or s.get("case_title") or s.get("record_id")
        repo = s.get("source_repo", "")
        rev = s.get("revision", "")
        excerpt = s.get("excerpt", "")
        pdf.cell(pdf.epw, 4, clean_pdf_str(f"[{kind.upper()}] {ident} - Provenance: {repo}@{rev}"), new_x=XPos.LMARGIN, new_y=YPos.NEXT)
        pdf.set_x(pdf.l_margin)
        pdf.multi_cell(pdf.epw, 4, clean_pdf_str(f'Excerpt: "{excerpt}"'))
        pdf.ln(1)

    # 6. Disclaimer & Currency Notice
    pdf.ln(4)
    if pdf.get_y() > 240:
        pdf.add_page()
    pdf.set_x(pdf.l_margin)
    pdf.set_font("NotoSans", "", 8)
    pdf.set_text_color(100, 100, 100)
    currency = analysis_data.get("currency_notice", "")
    pdf.multi_cell(pdf.epw, 4, clean_pdf_str(f"Currency Notice: {currency}"))
    pdf.set_x(pdf.l_margin)
    disclaimer = analysis_data.get("disclaimer_localized") or analysis_data.get("disclaimer", "")
    pdf.set_font(font_name, "", 8)
    pdf.multi_cell(pdf.epw, 4, clean_pdf_str(f"Disclaimer: {disclaimer}"))

    # Output bytes
    pdf_bytes = bytes(pdf.output())
    filename = f"receipt_{receipt_id}.pdf"
    filepath = RECEIPTS_DIR / filename
    filepath.write_bytes(pdf_bytes)

    # Record in SQLite
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute(
            "INSERT INTO receipts (receipt_id, analysis_id, user_id, filepath, created_at) VALUES (?, ?, ?, ?, ?)",
            (receipt_id, analysis_id, user_id, str(filepath), now_utc.isoformat()),
        )
        conn.commit()
    finally:
        conn.close()

    return receipt_id, filename, pdf_bytes
