import os
import json
from datetime import datetime
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.units import mm, cm
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT, TA_JUSTIFY
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
    HRFlowable, PageBreak, KeepTogether
)
from reportlab.graphics.shapes import Drawing, Rect, String, Circle, Line
from reportlab.graphics.charts.barcharts import VerticalBarChart
from reportlab.graphics.charts.piecharts import Pie
from reportlab.graphics import renderPDF
from reportlab.pdfgen import canvas as pdfcanvas

# ─────────────────────────────────────────
# COLOR PALETTE
# ─────────────────────────────────────────
PRIMARY      = colors.HexColor("#1a1a2e")   # Dark navy
SECONDARY    = colors.HexColor("#16213e")   # Deep blue
ACCENT       = colors.HexColor("#0f3460")   # Medium blue
HIGHLIGHT    = colors.HexColor("#e94560")   # Red accent
SUCCESS      = colors.HexColor("#0be881")   # Green
WARNING      = colors.HexColor("#f8b739")   # Yellow
DANGER       = colors.HexColor("#e84545")   # Red
INFO         = colors.HexColor("#53d8fb")   # Cyan
LIGHT_BG     = colors.HexColor("#f8f9fa")   # Light background
CARD_BG      = colors.HexColor("#ffffff")   # White
BORDER       = colors.HexColor("#dee2e6")   # Border gray
TEXT_DARK    = colors.HexColor("#212529")   # Dark text
TEXT_GRAY    = colors.HexColor("#6c757d")   # Gray text
TEXT_LIGHT   = colors.HexColor("#adb5bd")   # Light text
GOLD         = colors.HexColor("#ffd700")   # Gold for grade A
SCORE_HIGH   = colors.HexColor("#28a745")   # High score green
SCORE_MED    = colors.HexColor("#ffc107")   # Medium score yellow
SCORE_LOW    = colors.HexColor("#dc3545")   # Low score red

PAGE_W, PAGE_H = A4

# ─────────────────────────────────────────
# HELPER — SCORE COLOR
# ─────────────────────────────────────────
def score_color(score):
    if score >= 75:
        return SCORE_HIGH
    elif score >= 50:
        return SCORE_MED
    return SCORE_LOW

def grade_color(grade):
    if grade.startswith("A"):
        return GOLD
    elif grade.startswith("B"):
        return SCORE_HIGH
    elif grade.startswith("C"):
        return SCORE_MED
    return SCORE_LOW

# ─────────────────────────────────────────
# CUSTOM PAGE TEMPLATE (header/footer)
# ─────────────────────────────────────────
class InterviewReportCanvas(pdfcanvas.Canvas):
    def __init__(self, *args, **kwargs):
        self.job_title   = kwargs.pop("job_title", "Interview Report")
        self.candidate   = kwargs.pop("candidate", "Candidate")
        self.report_date = kwargs.pop("report_date", "")
        pdfcanvas.Canvas.__init__(self, *args, **kwargs)
        self._saved_page_states = []

    def showPage(self):
        self._saved_page_states.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        num_pages = len(self._saved_page_states)
        for state in self._saved_page_states:
            self.__dict__.update(state)
            self.draw_header_footer(num_pages)
            pdfcanvas.Canvas.showPage(self)
        pdfcanvas.Canvas.save(self)

    def draw_header_footer(self, page_count):
        page_num = self._pageNumber

        # ── Header bar ──
        self.setFillColor(PRIMARY)
        self.rect(0, PAGE_H - 18*mm, PAGE_W, 18*mm, fill=1, stroke=0)

        # Header left — logo text
        self.setFillColor(colors.white)
        self.setFont("Helvetica-Bold", 10)
        self.drawString(15*mm, PAGE_H - 11*mm, "AI MOCK INTERVIEW ANALYZER")

        # Header right — job title
        self.setFont("Helvetica", 9)
        self.setFillColor(INFO)
        title_text = f"Position: {self.job_title}"
        self.drawRightString(PAGE_W - 15*mm, PAGE_H - 11*mm, title_text)

        # ── Footer bar ──
        self.setFillColor(PRIMARY)
        self.rect(0, 0, PAGE_W, 12*mm, fill=1, stroke=0)

        # Footer left — date
        self.setFillColor(TEXT_LIGHT)
        self.setFont("Helvetica", 8)
        self.drawString(15*mm, 4*mm, f"Generated: {self.report_date}")

        # Footer center — confidential
        self.setFillColor(WARNING)
        self.setFont("Helvetica-Bold", 8)
        self.drawCentredString(PAGE_W/2, 4*mm, "CONFIDENTIAL — AI INTERVIEW REPORT")

        # Footer right — page number
        self.setFillColor(TEXT_LIGHT)
        self.setFont("Helvetica", 8)
        self.drawRightString(
            PAGE_W - 15*mm, 4*mm,
            f"Page {page_num} of {page_count}"
        )

# ─────────────────────────────────────────
# STYLES
# ─────────────────────────────────────────
def build_styles():
    styles = getSampleStyleSheet()

    custom = {
        "cover_title": ParagraphStyle(
            "cover_title",
            fontName="Helvetica-Bold",
            fontSize=32,
            textColor=colors.white,
            alignment=TA_CENTER,
            spaceAfter=8
        ),
        "cover_sub": ParagraphStyle(
            "cover_sub",
            fontName="Helvetica",
            fontSize=14,
            textColor=INFO,
            alignment=TA_CENTER,
            spaceAfter=4
        ),
        "cover_detail": ParagraphStyle(
            "cover_detail",
            fontName="Helvetica",
            fontSize=11,
            textColor=colors.white,
            alignment=TA_CENTER,
            spaceAfter=3
        ),
        "section_heading": ParagraphStyle(
            "section_heading",
            fontName="Helvetica-Bold",
            fontSize=14,
            textColor=PRIMARY,
            spaceBefore=14,
            spaceAfter=6,
            borderPad=4
        ),
        "sub_heading": ParagraphStyle(
            "sub_heading",
            fontName="Helvetica-Bold",
            fontSize=11,
            textColor=ACCENT,
            spaceBefore=8,
            spaceAfter=4
        ),
        "body": ParagraphStyle(
            "body",
            fontName="Helvetica",
            fontSize=10,
            textColor=TEXT_DARK,
            leading=16,
            spaceAfter=4,
            alignment=TA_JUSTIFY
        ),
        "body_small": ParagraphStyle(
            "body_small",
            fontName="Helvetica",
            fontSize=9,
            textColor=TEXT_GRAY,
            leading=14,
            spaceAfter=3
        ),
        "label": ParagraphStyle(
            "label",
            fontName="Helvetica-Bold",
            fontSize=9,
            textColor=TEXT_GRAY,
            spaceAfter=2
        ),
        "value": ParagraphStyle(
            "value",
            fontName="Helvetica",
            fontSize=10,
            textColor=TEXT_DARK,
            spaceAfter=2
        ),
        "bullet": ParagraphStyle(
            "bullet",
            fontName="Helvetica",
            fontSize=10,
            textColor=TEXT_DARK,
            leading=16,
            leftIndent=12,
            spaceAfter=3
        ),
        "question_text": ParagraphStyle(
            "question_text",
            fontName="Helvetica-Bold",
            fontSize=10,
            textColor=PRIMARY,
            leading=15,
            spaceAfter=4
        ),
        "answer_text": ParagraphStyle(
            "answer_text",
            fontName="Helvetica-Oblique",
            fontSize=9,
            textColor=TEXT_GRAY,
            leading=14,
            spaceAfter=4,
            alignment=TA_JUSTIFY
        ),
        "score_big": ParagraphStyle(
            "score_big",
            fontName="Helvetica-Bold",
            fontSize=28,
            textColor=PRIMARY,
            alignment=TA_CENTER
        ),
        "score_label": ParagraphStyle(
            "score_label",
            fontName="Helvetica",
            fontSize=9,
            textColor=TEXT_GRAY,
            alignment=TA_CENTER
        ),
        "feedback_text": ParagraphStyle(
            "feedback_text",
            fontName="Helvetica",
            fontSize=10,
            textColor=TEXT_DARK,
            leading=16,
            spaceAfter=4,
            alignment=TA_JUSTIFY,
            leftIndent=8
        ),
        "tip_text": ParagraphStyle(
            "tip_text",
            fontName="Helvetica",
            fontSize=9,
            textColor=TEXT_DARK,
            leading=14,
            leftIndent=16,
            spaceAfter=2
        ),
    }

    return {**{k: styles[k] for k in styles.byName}, **custom}

# ─────────────────────────────────────────
# SCORE BAR DRAWING
# ─────────────────────────────────────────
def score_bar(score, width=120, height=14, label=""):
    d    = Drawing(width + 60, height + 4)
    bg   = Rect(0, 2, width, height, fillColor=LIGHT_BG,
                strokeColor=BORDER, strokeWidth=0.5)
    fill = Rect(0, 2, width * (score/100), height,
                fillColor=score_color(score), strokeColor=None)
    d.add(bg)
    d.add(fill)
    d.add(String(width + 6, 4, f"{score:.1f}%",
                 fontName="Helvetica-Bold", fontSize=9,
                 fillColor=score_color(score)))
    return d

# ─────────────────────────────────────────
# EMOTION PIE CHART
# ─────────────────────────────────────────
def emotion_pie_chart(emotion_summary, size=120):
    if not emotion_summary:
        return Drawing(size, size)

    emotion_colors = {
        "Happy"  : SUCCESS,
        "Neutral": INFO,
        "Tired"  : WARNING,
        "Nervous": DANGER,
        "No Face": TEXT_LIGHT,
    }

    d    = Drawing(size, size)
    pie  = Pie()
    pie.x = size // 4
    pie.y = 10
    pie.width  = size // 2
    pie.height = size // 2

    labels = list(emotion_summary.keys())
    values = list(emotion_summary.values())

    pie.data   = values
    pie.labels = [f"{l}\n{v:.0f}%" for l, v in zip(labels, values)]
    pie.sideLabels     = 1
    pie.sideLabelsOffset = 0.05

    for i, label in enumerate(labels):
        pie.slices[i].fillColor   = emotion_colors.get(label, TEXT_GRAY)
        pie.slices[i].strokeColor = colors.white
        pie.slices[i].strokeWidth = 1
        pie.slices[i].labelRadius = 1.2
        pie.slices[i].fontSize    = 7

    d.add(pie)
    return d

# ─────────────────────────────────────────
# SCORES BAR CHART
# ─────────────────────────────────────────
def scores_bar_chart(per_question):
    n = len(per_question)
    if n == 0:
        return Drawing(300, 150)

    d = Drawing(320, 160)

    chart              = VerticalBarChart()
    chart.x            = 40
    chart.y            = 20
    chart.width        = 260
    chart.height       = 120
    chart.data         = [
        [q["nlp_score"]  for q in per_question],
        [q["confidence"]["confidence_score"] for q in per_question],
    ]
    chart.categoryAxis.categoryNames = [f"Q{i+1}" for i in range(n)]
    chart.bars[0].fillColor = ACCENT
    chart.bars[1].fillColor = SUCCESS
    chart.valueAxis.valueMin = 0
    chart.valueAxis.valueMax = 100
    chart.valueAxis.valueStep = 20
    chart.groupSpacing = 5
    chart.categoryAxis.labels.fontSize  = 8
    chart.valueAxis.labels.fontSize     = 8
    chart.categoryAxis.labels.textAnchor = "middle"

    d.add(chart)

    # Legend
    d.add(Rect(40,  148, 10, 8, fillColor=ACCENT,   strokeColor=None))
    d.add(String(54, 148, "NLP Score",
                 fontName="Helvetica", fontSize=8, fillColor=TEXT_DARK))
    d.add(Rect(130, 148, 10, 8, fillColor=SUCCESS,  strokeColor=None))
    d.add(String(144, 148, "Confidence Score",
                 fontName="Helvetica", fontSize=8, fillColor=TEXT_DARK))

    return d

# ─────────────────────────────────────────
# DIVIDER LINE
# ─────────────────────────────────────────
def divider(color=BORDER, thickness=0.5):
    return HRFlowable(
        width="100%", thickness=thickness,
        color=color, spaceAfter=6, spaceBefore=6
    )

# ─────────────────────────────────────────
# SECTION HEADER
# ─────────────────────────────────────────
def section_header(title, styles, icon=""):
    items = [
        Spacer(1, 4*mm),
        Table(
            [[Paragraph(f"{icon}  {title}", styles["section_heading"])]],
            colWidths=["100%"],
            style=TableStyle([
                ("BACKGROUND", (0,0), (-1,-1), LIGHT_BG),
                ("LEFTPADDING",  (0,0), (-1,-1), 10),
                ("RIGHTPADDING", (0,0), (-1,-1), 10),
                ("TOPPADDING",   (0,0), (-1,-1), 6),
                ("BOTTOMPADDING",(0,0), (-1,-1), 6),
                ("LINEBELOW", (0,0), (-1,-1), 2, ACCENT),
                ("ROUNDEDCORNERS", [4]),
            ])
        ),
        Spacer(1, 3*mm),
    ]
    return items

# ─────────────────────────────────────────
# COVER PAGE
# ─────────────────────────────────────────
def build_cover_page(data, styles, summary):
    story = []
    job_title   = data.get("job_title",  "N/A")
    timestamp   = data.get("timestamp",  "")
    final_score = summary.get("final_score", 0)
    grade       = summary.get("grade", "N/A")

    try:
        dt = datetime.strptime(timestamp, "%Y%m%d_%H%M%S")
        date_str = dt.strftime("%B %d, %Y at %I:%M %p")
    except:
        date_str = timestamp

    # ── Cover background table ──
    cover_data = [[
        Paragraph("AI MOCK INTERVIEW", styles["cover_title"]),
    ]]
    cover_table = Table(cover_data, colWidths=[170*mm])
    cover_table.setStyle(TableStyle([
        ("BACKGROUND",    (0,0), (-1,-1), PRIMARY),
        ("ALIGN",         (0,0), (-1,-1), "CENTER"),
        ("TOPPADDING",    (0,0), (-1,-1), 20),
        ("BOTTOMPADDING", (0,0), (-1,-1), 10),
    ]))
    story.append(cover_table)

    # ── Subtitle ──
    sub_data = [[
        Paragraph("PERFORMANCE ANALYSIS REPORT", styles["cover_sub"]),
    ]]
    sub_table = Table(sub_data, colWidths=[170*mm])
    sub_table.setStyle(TableStyle([
        ("BACKGROUND",    (0,0), (-1,-1), SECONDARY),
        ("ALIGN",         (0,0), (-1,-1), "CENTER"),
        ("TOPPADDING",    (0,0), (-1,-1), 8),
        ("BOTTOMPADDING", (0,0), (-1,-1), 8),
    ]))
    story.append(sub_table)
    story.append(Spacer(1, 10*mm))

    # ── Score card ──
    score_data = [[
        Paragraph(f"{final_score}", styles["score_big"]),
        Paragraph(grade, ParagraphStyle(
            "grade_cover", fontName="Helvetica-Bold",
            fontSize=22, textColor=grade_color(grade),
            alignment=TA_CENTER
        )),
    ]]
    score_labels = [[
        Paragraph("FINAL SCORE / 100", styles["score_label"]),
        Paragraph("GRADE", styles["score_label"]),
    ]]

    score_card = Table(
        score_data + score_labels,
        colWidths=[85*mm, 85*mm]
    )
    score_card.setStyle(TableStyle([
        ("BACKGROUND",    (0,0), (-1,-1), LIGHT_BG),
        ("ALIGN",         (0,0), (-1,-1), "CENTER"),
        ("VALIGN",        (0,0), (-1,-1), "MIDDLE"),
        ("TOPPADDING",    (0,0), (-1,-1), 10),
        ("BOTTOMPADDING", (0,0), (-1,-1), 6),
        ("LINEBELOW",     (0,0), (1,0),   1, BORDER),
        ("BOX",           (0,0), (-1,-1), 1, BORDER),
        ("LINEBEFORE",    (1,0), (1,-1),  1, BORDER),
    ]))
    story.append(score_card)
    story.append(Spacer(1, 8*mm))

    # ── Interview details ──
    details = [
        ["Position Applied",  job_title],
        ["Interview Date",    date_str],
        ["Total Questions",   str(len(data.get("results", [])))],
        ["Avg NLP Score",     f"{summary.get('avg_nlp', 0)}/100"],
        ["Avg Emotion Score", f"{summary.get('avg_emotion', 0)}/100"],
        ["Report Generated",  datetime.now().strftime("%B %d, %Y")],
    ]

    detail_rows = []
    for label, value in details:
        detail_rows.append([
            Paragraph(label, styles["label"]),
            Paragraph(value, styles["value"]),
        ])

    detail_table = Table(detail_rows, colWidths=[60*mm, 110*mm])
    detail_table.setStyle(TableStyle([
        ("BACKGROUND",    (0,0), (0,-1), LIGHT_BG),
        ("BACKGROUND",    (1,0), (1,-1), colors.white),
        ("ALIGN",         (0,0), (0,-1), "RIGHT"),
        ("ALIGN",         (1,0), (1,-1), "LEFT"),
        ("TOPPADDING",    (0,0), (-1,-1), 5),
        ("BOTTOMPADDING", (0,0), (-1,-1), 5),
        ("LEFTPADDING",   (0,0), (-1,-1), 8),
        ("RIGHTPADDING",  (0,0), (-1,-1), 8),
        ("LINEBELOW",     (0,0), (-1,-2), 0.3, BORDER),
        ("BOX",           (0,0), (-1,-1), 1,   BORDER),
        ("LINEBEFORE",    (1,0), (1,-1),  1,   BORDER),
    ]))
    story.append(detail_table)
    story.append(Spacer(1, 8*mm))

    # ── Disclaimer ──
    disclaimer = Table([[
        Paragraph(
            "This report was generated by an AI system. Scores and feedback are "
            "based on automated analysis of your interview responses, facial "
            "expressions, and emotional patterns. Use this report as a guide "
            "for self-improvement.",
            styles["body_small"]
        )
    ]], colWidths=[170*mm])
    disclaimer.setStyle(TableStyle([
        ("BACKGROUND",    (0,0), (-1,-1), colors.HexColor("#fff3cd")),
        ("LEFTPADDING",   (0,0), (-1,-1), 10),
        ("RIGHTPADDING",  (0,0), (-1,-1), 10),
        ("TOPPADDING",    (0,0), (-1,-1), 8),
        ("BOTTOMPADDING", (0,0), (-1,-1), 8),
        ("LINEBELOW",     (0,0), (-1,-1), 2, WARNING),
    ]))
    story.append(disclaimer)
    story.append(PageBreak())

    return story

# ─────────────────────────────────────────
# EXECUTIVE SUMMARY PAGE
# ─────────────────────────────────────────
def build_summary_page(data, styles, summary, feedback):
    story = []
    story += section_header("Executive Summary", styles, "")

    final_score = summary["final_score"]
    avg_nlp     = summary["avg_nlp"]
    avg_emotion = summary["avg_emotion"]
    avg_conf    = summary.get("avg_confidence", 0)
    grade       = summary["grade"]

    # ── 4 score cards ──
    scores = [
        ("FINAL\nSCORE",      final_score, HIGHLIGHT),
        ("NLP\nSCORE",        avg_nlp,     ACCENT),
        ("EMOTION\nSCORE",    avg_emotion, SUCCESS),
        ("CONFIDENCE\nSCORE", avg_conf,    WARNING),
    ]

    card_data = [[
        Table([[
            Paragraph(f"{s:.1f}", ParagraphStyle(
                f"sc_{i}", fontName="Helvetica-Bold",
                fontSize=22, textColor=c, alignment=TA_CENTER
            )),
            Paragraph(label, ParagraphStyle(
                f"sl_{i}", fontName="Helvetica-Bold",
                fontSize=7, textColor=TEXT_GRAY, alignment=TA_CENTER
            )),
        ]], colWidths=[38*mm],
        style=TableStyle([
            ("BACKGROUND",    (0,0), (-1,-1), colors.white),
            ("ALIGN",         (0,0), (-1,-1), "CENTER"),
            ("TOPPADDING",    (0,0), (-1,-1), 8),
            ("BOTTOMPADDING", (0,0), (-1,-1), 8),
            ("BOX",           (0,0), (-1,-1), 1.5, c),
            ("LINEBELOW",     (0,0), (-1,0),  2, c),
        ]))
        for i, (label, s, c) in enumerate(scores)
    ]]

    card_table = Table(card_data, colWidths=[42*mm]*4)
    card_table.setStyle(TableStyle([
        ("ALIGN",  (0,0), (-1,-1), "CENTER"),
        ("VALIGN", (0,0), (-1,-1), "MIDDLE"),
        ("LEFTPADDING",  (0,0), (-1,-1), 1),
        ("RIGHTPADDING", (0,0), (-1,-1), 1),
    ]))
    story.append(card_table)
    story.append(Spacer(1, 6*mm))

    # ── Overall feedback ──
    if feedback:
        overall = feedback.get("overall_feedback", "")
        if overall:
            story += section_header("Overall Performance", styles, "")
            story.append(Paragraph(overall, styles["body"]))
            story.append(Spacer(1, 3*mm))

    # ── Score breakdown bars ──
    story += section_header("Score Breakdown", styles, "")

    bar_items = [
        ("Answer Quality (NLP)",   avg_nlp,     160),
        ("Emotional Presence",     avg_emotion, 160),
        ("Confidence Level",       avg_conf,    160),
        ("Overall Score",          final_score, 160),
    ]

    bar_rows = []
    for label, score, width in bar_items:
        bar_rows.append([
            Paragraph(label, styles["label"]),
            score_bar(score, width, 12),
        ])

    bar_table = Table(bar_rows, colWidths=[65*mm, 105*mm])
    bar_table.setStyle(TableStyle([
        ("VALIGN",        (0,0), (-1,-1), "MIDDLE"),
        ("TOPPADDING",    (0,0), (-1,-1), 4),
        ("BOTTOMPADDING", (0,0), (-1,-1), 4),
        ("LINEBELOW",     (0,0), (-1,-2), 0.3, BORDER),
    ]))
    story.append(bar_table)
    story.append(Spacer(1, 4*mm))

    # ── Bar chart ──
    story += section_header("Per-Question Score Comparison", styles, "")
    story.append(scores_bar_chart(summary["per_question"]))
    story.append(Spacer(1, 4*mm))

    # ── Grade box ──
    grade_data = [[
        Paragraph("YOUR GRADE", ParagraphStyle(
            "gl", fontName="Helvetica-Bold",
            fontSize=10, textColor=TEXT_GRAY, alignment=TA_CENTER
        )),
        Paragraph(grade, ParagraphStyle(
            "gv", fontName="Helvetica-Bold",
            fontSize=16, textColor=grade_color(grade), alignment=TA_CENTER
        )),
    ]]
    grade_table = Table(grade_data, colWidths=[85*mm, 85*mm])
    grade_table.setStyle(TableStyle([
        ("BACKGROUND",    (0,0), (-1,-1), LIGHT_BG),
        ("ALIGN",         (0,0), (-1,-1), "CENTER"),
        ("TOPPADDING",    (0,0), (-1,-1), 8),
        ("BOTTOMPADDING", (0,0), (-1,-1), 8),
        ("BOX",           (0,0), (-1,-1), 1.5, grade_color(grade)),
        ("LINEBEFORE",    (1,0), (1,-1),  1,   BORDER),
    ]))
    story.append(grade_table)
    story.append(PageBreak())

    return story

# ─────────────────────────────────────────
# PER QUESTION PAGES
# ─────────────────────────────────────────
def build_question_pages(data, styles, summary):
    story = []
    results = data.get("results", [])

    story += section_header("Detailed Question Analysis", styles, "")

    for i, r in enumerate(results, 1):
        question        = r.get("question", "")
        user_answer     = r.get("user_answer", "")
        evaluation      = r.get("evaluation", {})
        emotion_summary = r.get("emotion_summary", {})
        emotion_score   = r.get("emotion_score", 0)
        nlp_score       = evaluation.get("score", 0)
        relevance       = evaluation.get("relevance", "N/A")
        feedback_text   = evaluation.get("feedback", "")
        strengths       = evaluation.get("strengths", [])
        improvements    = evaluation.get("missing_points", [])
        audio_path      = r.get("audio_path", "N/A")
        video_path      = r.get("video_path", "N/A")

        conf_data  = summary["per_question"][i-1] if i <= len(summary["per_question"]) else {}
        conf_score = conf_data.get("confidence", {}).get("confidence_score", 0)
        conf_level = conf_data.get("confidence", {}).get("confidence_level", "N/A")
        conf_tip   = conf_data.get("confidence", {}).get("tip", "")
        combined   = round((nlp_score * 0.7) + (emotion_score * 0.3), 1)

        # ── Question header ──
        q_header = Table([[
            Paragraph(
                f"Question {i} of {len(results)}",
                ParagraphStyle("qnum", fontName="Helvetica-Bold",
                               fontSize=11, textColor=colors.white)
            ),
            Paragraph(
                f"Combined Score: {combined}/100",
                ParagraphStyle("qscore", fontName="Helvetica-Bold",
                               fontSize=11, textColor=score_color(combined),
                               alignment=TA_RIGHT)
            ),
        ]], colWidths=[85*mm, 85*mm])
        q_header.setStyle(TableStyle([
            ("BACKGROUND",    (0,0), (-1,-1), PRIMARY),
            ("TOPPADDING",    (0,0), (-1,-1), 7),
            ("BOTTOMPADDING", (0,0), (-1,-1), 7),
            ("LEFTPADDING",   (0,0), (-1,-1), 10),
            ("RIGHTPADDING",  (0,0), (-1,-1), 10),
        ]))

        # ── Question text ──
        q_text = Table([[
            Paragraph(question, styles["question_text"])
        ]], colWidths=[170*mm])
        q_text.setStyle(TableStyle([
            ("BACKGROUND",    (0,0), (-1,-1), colors.HexColor("#e8f4fd")),
            ("LEFTPADDING",   (0,0), (-1,-1), 10),
            ("RIGHTPADDING",  (0,0), (-1,-1), 10),
            ("TOPPADDING",    (0,0), (-1,-1), 7),
            ("BOTTOMPADDING", (0,0), (-1,-1), 7),
            ("LINEBELOW",     (0,0), (-1,-1), 1.5, ACCENT),
        ]))

        # ── Answer text ──
        answer_display = user_answer if user_answer else "No answer recorded"
        q_answer = Table([[
            Paragraph("Your Answer:", styles["label"]),
        ], [
            Paragraph(f'"{answer_display}"', styles["answer_text"]),
        ]], colWidths=[170*mm])
        q_answer.setStyle(TableStyle([
            ("BACKGROUND",    (0,0), (-1,-1), colors.white),
            ("LEFTPADDING",   (0,0), (-1,-1), 10),
            ("RIGHTPADDING",  (0,0), (-1,-1), 10),
            ("TOPPADDING",    (0,0), (-1,-1), 5),
            ("BOTTOMPADDING", (0,0), (-1,-1), 5),
            ("LINEBELOW",     (0,0), (-1,-1), 0.5, BORDER),
        ]))

        # ── Score metrics ──
        metric_rows = [
            [
                Paragraph("NLP Score", styles["label"]),
                score_bar(nlp_score, 100, 10),
                Paragraph("Emotion Score", styles["label"]),
                score_bar(emotion_score, 100, 10),
            ],
            [
                Paragraph("Confidence", styles["label"]),
                score_bar(conf_score, 100, 10),
                Paragraph("Relevance", styles["label"]),
                Paragraph(relevance, ParagraphStyle(
                    "rel", fontName="Helvetica-Bold",
                    fontSize=9, textColor=score_color(nlp_score)
                )),
            ],
        ]
        metrics_table = Table(
            metric_rows,
            colWidths=[30*mm, 55*mm, 30*mm, 55*mm]
        )
        metrics_table.setStyle(TableStyle([
            ("BACKGROUND",    (0,0), (-1,-1), LIGHT_BG),
            ("VALIGN",        (0,0), (-1,-1), "MIDDLE"),
            ("TOPPADDING",    (0,0), (-1,-1), 5),
            ("BOTTOMPADDING", (0,0), (-1,-1), 5),
            ("LEFTPADDING",   (0,0), (-1,-1), 8),
            ("RIGHTPADDING",  (0,0), (-1,-1), 8),
            ("LINEBELOW",     (0,0), (-1,-2), 0.3, BORDER),
        ]))

        # ── AI Feedback ──
        fb_table = Table([[
            Paragraph("AI Feedback:", styles["label"]),
        ],[
            Paragraph(feedback_text, styles["feedback_text"]),
        ]], colWidths=[170*mm])
        fb_table.setStyle(TableStyle([
            ("BACKGROUND",    (0,0), (-1,-1), colors.HexColor("#f0fff4")),
            ("LEFTPADDING",   (0,0), (-1,-1), 10),
            ("RIGHTPADDING",  (0,0), (-1,-1), 10),
            ("TOPPADDING",    (0,0), (-1,-1), 5),
            ("BOTTOMPADDING", (0,0), (-1,-1), 5),
            ("LINEBELOW",     (0,0), (-1,-1), 1.5, SUCCESS),
        ]))

        # ── Strengths + Improvements ──
        str_items  = [Paragraph(f"+ {s}", styles["tip_text"]) for s in strengths]
        imp_items  = [Paragraph(f"- {m}", styles["tip_text"]) for m in improvements]

        str_block  = [Paragraph("Strengths", styles["sub_heading"])] + (str_items or [Paragraph("N/A", styles["body_small"])])
        imp_block  = [Paragraph("Areas to Improve", styles["sub_heading"])] + (imp_items or [Paragraph("N/A", styles["body_small"])])

        si_table = Table([[str_block, imp_block]], colWidths=[85*mm, 85*mm])
        si_table.setStyle(TableStyle([
            ("VALIGN",        (0,0), (-1,-1), "TOP"),
            ("LEFTPADDING",   (0,0), (-1,-1), 6),
            ("RIGHTPADDING",  (0,0), (-1,-1), 6),
            ("TOPPADDING",    (0,0), (-1,-1), 4),
            ("BOTTOMPADDING", (0,0), (-1,-1), 4),
            ("LINEBEFORE",    (1,0), (1,-1), 0.5, BORDER),
        ]))

        # ── Emotion breakdown ──
        emo_rows = []
        for emo, pct in emotion_summary.items():
            emo_rows.append([
                Paragraph(emo, styles["label"]),
                score_bar(pct, 80, 10),
            ])

        emo_table = Table(emo_rows, colWidths=[35*mm, 135*mm]) if emo_rows else None
        emo_table.setStyle(TableStyle([
            ("VALIGN",        (0,0), (-1,-1), "MIDDLE"),
            ("TOPPADDING",    (0,0), (-1,-1), 3),
            ("BOTTOMPADDING", (0,0), (-1,-1), 3),
            ("LEFTPADDING",   (0,0), (-1,-1), 6),
        ])) if emo_table else None

        # ── File paths ──
        paths_data = [[
            Paragraph("Audio File:", styles["label"]),
            Paragraph(audio_path,   styles["body_small"]),
        ],[
            Paragraph("Video File:", styles["label"]),
            Paragraph(video_path,   styles["body_small"]),
        ],[
            Paragraph("Confidence Tip:", styles["label"]),
            Paragraph(conf_tip,     styles["body_small"]),
        ]]
        paths_table = Table(paths_data, colWidths=[35*mm, 135*mm])
        paths_table.setStyle(TableStyle([
            ("BACKGROUND",    (0,0), (0,-1), LIGHT_BG),
            ("TOPPADDING",    (0,0), (-1,-1), 3),
            ("BOTTOMPADDING", (0,0), (-1,-1), 3),
            ("LEFTPADDING",   (0,0), (-1,-1), 6),
            ("LINEBELOW",     (0,0), (-1,-2), 0.3, BORDER),
        ]))

        # ── Assemble question block ──
        block = KeepTogether([
            q_header,
            q_text,
            q_answer,
            Spacer(1, 2*mm),
            metrics_table,
            Spacer(1, 2*mm),
            fb_table,
            Spacer(1, 2*mm),
            si_table,
        ])

        story.append(block)
        story.append(Spacer(1, 2*mm))

        # Emotion section
        if emo_table:
            story.append(Table([[
                Paragraph("Emotion Breakdown", styles["sub_heading"])
            ]], colWidths=[170*mm]))
            story.append(emo_table)

        story.append(Spacer(1, 2*mm))
        story.append(paths_table)
        story.append(Spacer(1, 5*mm))
        story.append(divider(BORDER))

    story.append(PageBreak())
    return story

# ─────────────────────────────────────────
# FEEDBACK PAGE
# ─────────────────────────────────────────
def build_feedback_page(styles, feedback, summary):
    story = []

    if not feedback:
        return story

    story += section_header("Personalized Coaching Feedback", styles, "")

    # ── Top strengths ──
    strengths = feedback.get("top_strengths", [])
    if strengths:
        story.append(Table([[
            Paragraph("Top Strengths", styles["sub_heading"])
        ]], colWidths=[170*mm],
        style=TableStyle([
            ("LINEBELOW", (0,0), (-1,-1), 1.5, SUCCESS)
        ])))
        for s in strengths:
            story.append(Paragraph(
                f'<font color="#28a745">&#10003;</font>  {s}',
                styles["bullet"]
            ))
        story.append(Spacer(1, 3*mm))

    # ── Improvements ──
    improvements = feedback.get("top_improvements", [])
    if improvements:
        story.append(Table([[
            Paragraph("Key Areas to Improve", styles["sub_heading"])
        ]], colWidths=[170*mm],
        style=TableStyle([
            ("LINEBELOW", (0,0), (-1,-1), 1.5, DANGER)
        ])))
        for imp in improvements:
            story.append(Paragraph(
                f'<font color="#dc3545">&#10007;</font>  {imp}',
                styles["bullet"]
            ))
        story.append(Spacer(1, 3*mm))

    # ── Tips grid ──
    tip_sections = [
        ("Communication Tips",  feedback.get("communication_tips", []),  ACCENT),
        ("Technical Tips",      feedback.get("technical_tips",      []),  SUCCESS),
        ("Confidence Tips",     feedback.get("confidence_tips",     []),  WARNING),
    ]

    for title, tips, color in tip_sections:
        if not tips:
            continue
        tip_items = [Paragraph(f"• {t}", styles["tip_text"]) for t in tips]
        tip_block = Table([[
            Paragraph(title, ParagraphStyle(
                f"th_{title}", fontName="Helvetica-Bold",
                fontSize=10, textColor=colors.white
            ))
        ]] + [[item] for item in tip_items],
        colWidths=[170*mm])
        tip_block.setStyle(TableStyle([
            ("BACKGROUND",    (0,0), (0,0),  color),
            ("BACKGROUND",    (0,1), (-1,-1), LIGHT_BG),
            ("LEFTPADDING",   (0,0), (-1,-1), 10),
            ("RIGHTPADDING",  (0,0), (-1,-1), 10),
            ("TOPPADDING",    (0,0), (-1,-1), 5),
            ("BOTTOMPADDING", (0,0), (-1,-1), 5),
            ("BOX",           (0,0), (-1,-1), 0.5, color),
        ]))
        story.append(tip_block)
        story.append(Spacer(1, 3*mm))

    # ── Action plan ──
    action_plan = feedback.get("action_plan", [])
    if action_plan:
        story += section_header("Your Action Plan", styles, "")
        for idx, action in enumerate(action_plan, 1):
            action_row = Table([[
                Paragraph(str(idx), ParagraphStyle(
                    "an", fontName="Helvetica-Bold",
                    fontSize=12, textColor=colors.white,
                    alignment=TA_CENTER
                )),
                Paragraph(action, styles["body"]),
            ]], colWidths=[12*mm, 158*mm])
            action_row.setStyle(TableStyle([
                ("BACKGROUND",    (0,0), (0,-1), ACCENT),
                ("BACKGROUND",    (1,0), (1,-1), colors.white),
                ("VALIGN",        (0,0), (-1,-1), "MIDDLE"),
                ("TOPPADDING",    (0,0), (-1,-1), 6),
                ("BOTTOMPADDING", (0,0), (-1,-1), 6),
                ("LEFTPADDING",   (0,0), (-1,-1), 6),
                ("LINEBELOW",     (0,0), (-1,-1), 0.5, BORDER),
                ("BOX",           (0,0), (-1,-1), 0.5, BORDER),
            ]))
            story.append(action_row)
            story.append(Spacer(1, 1.5*mm))

    story.append(Spacer(1, 5*mm))

    # ── Encouragement ──
    encouragement = feedback.get("encouragement", "")
    if encouragement:
        enc_table = Table([[
            Paragraph(f'"{encouragement}"', ParagraphStyle(
                "enc", fontName="Helvetica-Oblique",
                fontSize=12, textColor=PRIMARY,
                alignment=TA_CENTER, leading=18
            ))
        ]], colWidths=[170*mm])
        enc_table.setStyle(TableStyle([
            ("BACKGROUND",    (0,0), (-1,-1), colors.HexColor("#fff3cd")),
            ("TOPPADDING",    (0,0), (-1,-1), 12),
            ("BOTTOMPADDING", (0,0), (-1,-1), 12),
            ("LEFTPADDING",   (0,0), (-1,-1), 16),
            ("RIGHTPADDING",  (0,0), (-1,-1), 16),
            ("BOX",           (0,0), (-1,-1), 1.5, WARNING),
        ]))
        story.append(enc_table)

    story.append(PageBreak())
    return story

# ─────────────────────────────────────────
# EMOTION ANALYSIS PAGE
# ─────────────────────────────────────────
def build_emotion_page(data, styles):
    story = []
    results = data.get("results", [])

    story += section_header("Emotion & Confidence Analysis", styles, "")

    for i, r in enumerate(results, 1):
        emotion_summary = r.get("emotion_summary", {})
        emotion_score   = r.get("emotion_score",   0)

        story.append(Paragraph(f"Question {i}", styles["sub_heading"]))

        # Pie chart + table side by side
        pie    = emotion_pie_chart(emotion_summary, size=130)
        emo_rows = [[
            Paragraph("Emotion", styles["label"]),
            Paragraph("Percentage", styles["label"]),
            Paragraph("Bar", styles["label"]),
        ]]
        for emo, pct in emotion_summary.items():
            emo_rows.append([
                Paragraph(emo, styles["body_small"]),
                Paragraph(f"{pct:.1f}%", styles["body_small"]),
                score_bar(pct, 60, 8),
            ])
        emo_rows.append([
            Paragraph("Emotion Score", styles["label"]),
            Paragraph(f"{emotion_score}/100", ParagraphStyle(
                "es", fontName="Helvetica-Bold",
                fontSize=10, textColor=score_color(emotion_score)
            )),
            score_bar(emotion_score, 60, 8),
        ])

        emo_detail = Table(emo_rows, colWidths=[30*mm, 25*mm, 45*mm])
        emo_detail.setStyle(TableStyle([
            ("BACKGROUND",    (0,0), (-1,0),  LIGHT_BG),
            ("FONTNAME",      (0,0), (-1,0),  "Helvetica-Bold"),
            ("VALIGN",        (0,0), (-1,-1), "MIDDLE"),
            ("TOPPADDING",    (0,0), (-1,-1), 3),
            ("BOTTOMPADDING", (0,0), (-1,-1), 3),
            ("LEFTPADDING",   (0,0), (-1,-1), 5),
            ("LINEBELOW",     (0,0), (-1,-2), 0.3, BORDER),
            ("BOX",           (0,0), (-1,-1), 0.5, BORDER),
            ("BACKGROUND",    (0,-1), (-1,-1), colors.HexColor("#e8f4fd")),
        ]))

        combined = Table([[pie, emo_detail]], colWidths=[65*mm, 105*mm])
        combined.setStyle(TableStyle([
            ("VALIGN",  (0,0), (-1,-1), "TOP"),
            ("LEFTPADDING", (0,0), (-1,-1), 2),
        ]))

        story.append(combined)
        story.append(Spacer(1, 4*mm))
        story.append(divider(BORDER, 0.3))

    return story

# ─────────────────────────────────────────
# LOAD DATA
# ─────────────────────────────────────────
def load_interview_data(interview_path=None, feedback_path=None):
    reports_dir = "reports"

    # Auto-find latest interview
    if not interview_path:
        files = sorted([
            f for f in os.listdir(reports_dir)
            if f.startswith("interview_") and f.endswith(".json")
        ])
        if not files:
            raise FileNotFoundError("No interview JSON found in reports/")
        interview_path = os.path.join(reports_dir, files[-1])

    print(f"   📂 Interview data : {interview_path}")

    with open(interview_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    # Auto-find matching feedback
    feedback = None
    if not feedback_path:
        base     = os.path.basename(interview_path).replace("interview_", "feedback_")
        fb_path  = os.path.join(reports_dir, base)
        if os.path.exists(fb_path):
            with open(fb_path, "r", encoding="utf-8") as f:
                fb_data  = json.load(f)
                feedback = fb_data.get("feedback", {})
            print(f"   📂 Feedback data  : {fb_path}")

    return data, feedback

# ─────────────────────────────────────────
# BUILD SUMMARY FROM DATA
# ─────────────────────────────────────────
def build_summary_from_data(data):
    results = data.get("results", [])
    n       = len(results)

    if n == 0:
        return {}

    per_question = []
    for r in results:
        evaluation      = r.get("evaluation", {})
        emotion_summary = r.get("emotion_summary", {})
        nlp_score       = evaluation.get("score", 0)
        emotion_score   = r.get("emotion_score", 0)

        happy   = emotion_summary.get("Happy",   0)
        neutral = emotion_summary.get("Neutral", 0)
        nervous = emotion_summary.get("Nervous", 0)
        tired   = emotion_summary.get("Tired",   0)
        no_face = emotion_summary.get("No Face", 0)

        emotion_calc  = min(100,
            happy*1.0 + neutral*0.8 + nervous*0.2 + tired*0.3)
        face_score    = max(0, 100 - no_face)
        conf_score    = round(
            (emotion_calc*0.4) + (nlp_score*0.4) + (face_score*0.2), 1)

        if conf_score >= 80:   conf_level, conf_tip = "High",     "Excellent confidence!"
        elif conf_score >= 60: conf_level, conf_tip = "Medium",   "Work on staying calm."
        elif conf_score >= 40: conf_level, conf_tip = "Low",      "Focus on eye contact."
        else:                  conf_level, conf_tip = "Very Low", "Practice regularly."

        per_question.append({
            "question"    : r.get("question", ""),
            "user_answer" : r.get("user_answer", ""),
            "nlp_score"   : nlp_score,
            "emotion_score": emotion_score,
            "feedback"    : evaluation.get("feedback", ""),
            "strengths"   : evaluation.get("strengths", []),
            "improvements": evaluation.get("missing_points", []),
            "confidence"  : {
                "confidence_score": conf_score,
                "confidence_level": conf_level,
                "tip"             : conf_tip,
            }
        })

    avg_nlp     = round(sum(r["evaluation"]["score"] for r in results) / n, 1)
    avg_emotion = round(sum(r.get("emotion_score", 0) for r in results) / n, 1)
    avg_conf    = round(sum(q["confidence"]["confidence_score"] for q in per_question) / n, 1)
    final_score = round((avg_nlp*0.5) + (avg_conf*0.3) + (avg_emotion*0.2), 1)

    if final_score >= 80:   grade = "A — Excellent"
    elif final_score >= 65: grade = "B — Good"
    elif final_score >= 50: grade = "C — Average"
    elif final_score >= 35: grade = "D — Below Average"
    else:                   grade = "F — Needs Improvement"

    return {
        "final_score"   : final_score,
        "grade"         : grade,
        "avg_nlp"       : avg_nlp,
        "avg_emotion"   : avg_emotion,
        "avg_confidence": avg_conf,
        "per_question"  : per_question,
    }

# ─────────────────────────────────────────
# MAIN — GENERATE PDF
# ─────────────────────────────────────────
def generate_pdf_report(interview_path=None, feedback_path=None):
    print(f"\n{'=' * 50}")
    print(f"   📄 GENERATING PDF REPORT")
    print(f"{'=' * 50}")

    # Load data
    data, feedback = load_interview_data(interview_path, feedback_path)

    # Build summary
    summary   = build_summary_from_data(data)
    job_title = data.get("job_title", "Interview")
    timestamp = data.get("timestamp", datetime.now().strftime("%Y%m%d_%H%M%S"))

    try:
        dt       = datetime.strptime(timestamp, "%Y%m%d_%H%M%S")
        date_str = dt.strftime("%B %d, %Y")
    except:
        date_str = datetime.now().strftime("%B %d, %Y")

    # Output path
    os.makedirs("reports", exist_ok=True)
    pdf_path = os.path.join("reports", f"report_{timestamp}.pdf")

    # Build styles
    styles = build_styles()

    # Build document
    doc = SimpleDocTemplate(
        pdf_path,
        pagesize=A4,
        leftMargin=15*mm,
        rightMargin=15*mm,
        topMargin=22*mm,
        bottomMargin=16*mm,
        title=f"AI Interview Report — {job_title}",
        author="AI Mock Interview Analyzer",
        subject="Interview Performance Report",
    )

    # Build story (all pages)
    story = []
    story += build_cover_page(data, styles, summary)
    story += build_summary_page(data, styles, summary, feedback)
    story += build_question_pages(data, styles, summary)
    story += build_emotion_page(data, styles)
    if feedback:
        story += build_feedback_page(styles, feedback, summary)

    # Build with custom canvas
    def make_canvas(*args, **kwargs):
        kwargs["job_title"]   = job_title
        kwargs["candidate"]   = "Candidate"
        kwargs["report_date"] = date_str
        return InterviewReportCanvas(*args, **kwargs)

    doc.build(story, canvasmaker=make_canvas)

    print(f"\n   ✅ PDF Report Generated!")
    print(f"   📁 Saved to : {pdf_path}")
    print(f"   💼 Job      : {job_title}")
    print(f"   🎯 Score    : {summary['final_score']}/100")
    print(f"   📊 Grade    : {summary['grade']}")
    print(f"{'=' * 50}\n")

    return pdf_path

# ─────────────────────────────────────────
# RUN
# ─────────────────────────────────────────
if __name__ == "__main__":
    generate_pdf_report()