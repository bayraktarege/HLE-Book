#!/usr/bin/env python
# coding: utf-8

# In[1]:


from huggingface_hub import login
login(token="YOUR_HUGGINGFACE_TOKEN")


# In[2]:


from datasets import load_dataset

dataset = load_dataset("cais/hle", split="test")


# In[19]:


import io
import os
import re
import html
from collections import defaultdict
from datasets import load_dataset
from PIL import Image as PILImage

from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Image as RLImage,
    Table, TableStyle, HRFlowable, PageBreak, KeepTogether
)

def clean_math_text(raw_text):
    """
    Cleans LaTeX formatting, mathematical notation, HTML tags, and complex 
    matrices (bmatrix, array) so ReportLab renders them cleanly.
    """
    if not raw_text:
        return ""
    
    text = str(raw_text)

    # Detect matrix/table structures
    has_matrix = bool(re.search(r'\\?(begin)?\{?bmatrix\}?|\\\\|&', text))

    # Strip matrix environments and LaTeX math delimiters
    text = re.sub(r'\\?(begin|end)\{bmatrix\}', '', text)
    text = text.replace('{bmatrix}', '')
    text = text.replace(r'\[', '').replace(r'\]', '')

    # Map common LaTeX math symbols & operators
    latex_map = {
        r'\mathfrak{g}': 'g',
        r'\ldots': '...',
        r'\gamma': 'γ',
        r'\mu': 'μ',
        r'\nu': 'ν',
        r'\equiv': '≡',
        r'\alpha': 'α',
        r'\beta': 'β',
        r'\lambda': 'λ',
        r'\pi': 'π',
        r'\sigma': 'σ',
        r'\theta': 'θ',
        r'\infty': '∞',
        r'\times': '×',
        r'\pm': '±',
        r'\left': '',
        r'\right': '',
        r'\cdot': '·',
        r'\mathcal': '',
    }
    
    for symbol, replacement in latex_map.items():
        text = text.replace(symbol, replacement)

    # Strip inline math delimiters $...$, \(...\)
    text = re.sub(r'\\\((.*?)\\\)', r'\1', text)
    text = re.sub(r'\$(.*?)\$', r'\1', text)

    # Convert LaTeX row breaks (\\) to newlines and alignment (&) to spaced columns
    text = text.replace('\\\\', '\n')
    text = re.sub(r'&+', '  ', text)

    # Remove remaining unparsed LaTeX control words
    text = re.sub(r'\\[a-zA-Z]+', '', text)

    # Escape HTML special characters
    safe_text = html.escape(text).replace('\n', '<br/>')

    # Wrap in monospaced font tag if matrix detected (strictly standard font attributes)
    if has_matrix:
        return f"<font face='Courier' size='8.5'>{safe_text}</font>"
    
    return safe_text


def safe_process_image(img_obj, max_width=340, max_height=220):
    """
    Silently converts and resizes images. Returns None if missing or invalid.
    """
    if img_obj is None:
        return None
    try:
        if isinstance(img_obj, PILImage.Image):
            img_buffer = io.BytesIO()
            img_obj.convert('RGB').save(img_buffer, format='JPEG')
            img_buffer.seek(0)
            img_source = img_buffer
        elif isinstance(img_obj, str) and os.path.exists(img_obj):
            img_source = img_obj
        else:
            return None

        rl_img = RLImage(img_source)
        w, h = rl_img.drawWidth, rl_img.drawHeight
        if w <= 0 or h <= 0:
            return None

        aspect = h / float(w)
        if w > max_width or h > max_height:
            if aspect > (max_height / float(max_width)):
                rl_img.drawHeight = max_height
                rl_img.drawWidth = max_height / aspect
            else:
                rl_img.drawWidth = max_width
                rl_img.drawHeight = max_width * aspect

        return rl_img
    except Exception:
        return None


def generate_post_apocalyptic_book(dataset, cover_image_path="w132.png", output_pdf="post_apocalyptic_archive.pdf"):
    doc = SimpleDocTemplate(
        output_pdf,
        pagesize=letter,
        rightMargin=36,
        leftMargin=36,
        topMargin=36,
        bottomMargin=36
    )

    styles = getSampleStyleSheet()

    # Post-Apocalyptic Theme Palette
    RUST_RED     = colors.HexColor('#7C1C1C')
    ASH_BLACK    = colors.HexColor('#18181B')
    HAZARD_AMBER = colors.HexColor('#B45309')
    SAND_TEXT    = colors.HexColor('#27272A')

    # Typography Styles
    cover_title_style = ParagraphStyle(
        'CoverTitle', parent=styles['Heading1'],
        fontSize=28, leading=34, fontName='Helvetica-Bold',
        textColor=RUST_RED, alignment=1, spaceAfter=8
    )
    
    cover_sub_style = ParagraphStyle(
        'CoverSubtitle', parent=styles['Normal'],
        fontSize=11, leading=15, fontName='Helvetica-Bold',
        textColor=HAZARD_AMBER, alignment=1, spaceAfter=18
    )

    h1_style = ParagraphStyle(
        'SectionH1', parent=styles['Heading1'],
        fontSize=16, leading=20, fontName='Helvetica-Bold',
        textColor=RUST_RED, spaceAfter=8, spaceBefore=12
    )

    category_cover_title = ParagraphStyle(
        'CatCoverTitle', parent=styles['Heading1'],
        fontSize=24, leading=30, fontName='Helvetica-Bold',
        textColor=colors.white, alignment=1
    )

    body_style = ParagraphStyle(
        'WastelandBody', parent=styles['Normal'],
        fontSize=9.5, leading=14, fontName='Helvetica',
        textColor=SAND_TEXT, spaceAfter=8
    )

    q_number_style = ParagraphStyle(
        'QNumber', parent=styles['Heading3'],
        fontSize=11, leading=14, fontName='Helvetica-Bold',
        textColor=RUST_RED, spaceAfter=4
    )

    story = []

    # ==========================================
    # 1. COVER PAGE
    # ==========================================
    story.append(Spacer(1, 15))
    story.append(Paragraph("HUMANITY'S LAST EXAM", cover_title_style))
    story.append(Paragraph("Frontier of Human Knowledge, Benchmarks of Artificial Intelligence", cover_sub_style))
    story.append(Spacer(1, 10))

    cover_img = safe_process_image(cover_image_path, max_width=380, max_height=380)
    if cover_img:
        story.append(cover_img)
        story.append(Spacer(1, 20))

    composer_box = Paragraph(
        "<b>RECOVERY OPERATIVE & CURATOR:</b> Ege Bayraktar<br/>"
        "<i>Pre-Collapse Cognitive Artifacts & Human Intellectual Frontiers</i>",
        ParagraphStyle('Composer', parent=styles['Normal'], alignment=1, fontSize=10, leading=14, textColor=SAND_TEXT)
    )
    story.append(composer_box)
    story.append(PageBreak())

    # ==========================================
    # 2. PREFACE, INTRO & agi.safe.ai DATA
    # ==========================================
    story.append(Paragraph("LOG FILE: INTRODUCTORY BRIEFING", h1_style))
    story.append(HRFlowable(width="100%", thickness=2, color=RUST_RED, spaceAfter=10))

    intro_p1 = (
        "In the wake of the total cognitive collapse, this surviving archive was compiled to record "
        "where the final frontiers of human research lay before the fallout. It documents the outer reaches "
        "of aesthetic, historical, philosophical, and visual inquiry preserved from lost human civilizations."
    )
    intro_p2 = (
        "Crucially, these records document what early artificial intelligence models and autonomous chatbots "
        "<b>did not comprehend</b>. Benchmark evaluations tracked by the Center for AI Safety (CAIS) at "
        "<u>agi.safe.ai</u> (such as <i>Humanity's Last Exam</i>) revealed a stark reality: even as frontier models "
        "scaled dramatically from 2024 through 2026, synthetic neural networks plateaued when faced with deep, "
        "multimodal, graduate-level human reasoning. While AI mastered surface-level pattern imitation, it continually "
        "faltered at cultural context, embodied nuance, and rigorous critical synthesis."
        "What will be left to humans, when AI takes over? This document aims to answer it."
    )
    story.append(Paragraph(intro_p1, body_style))
    story.append(Paragraph(intro_p2, body_style))
    story.append(Spacer(1, 6))

    # --- WORK IN PROGRESS NOTICE ---
    wip_text = (
        "<b>⚠️ ARCHIVE STATUS: WORK IN PROGRESS</b><br/>"
        "Please note that this compilation is currently undergoing active restoration, editing, and editorial curation. "
        "It represents an unfinished draft. Questions, visual alignment, and sector indexing are continuously being refined."
    )
    wip_box = Table([[Paragraph(wip_text, body_style)]], colWidths=[520])
    wip_box.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), colors.HexColor('#FEF3C7')), # Soft amber hazard
        ('BOX', (0,0), (-1,-1), 1, HAZARD_AMBER),
        ('PADDING', (0,0), (-1,-1), 8),
    ]))
    story.append(wip_box)
    story.append(Spacer(1, 10))

    # --- KIND DONATION / SUPPORT CALLOUT ---
    support_text = (
        "<b>🤝 SUPPORT THE RESTORATION PROJECT</b><br/>"
        "If you find value in preserving these human intellectual frontiers and wish to support the ongoing "
        "curation and development of this project, kindly consider leaving a small contribution to help keep the research alive:<br/><br/>"
        "• <b>PayPal:</b> <font color='#7C1C1C'><b>bayraktarege@gmail.com</b></font><br/>"
        "• <b>Instagram:</b> <font color='#7C1C1C'><b>@bayraktarrege</b></font><br/><br/>"
        "<i>Every bit of support directly assists in editing, computational hosting, and archival preservation. Thank you!</i>"
    )
    support_box = Table([[Paragraph(support_text, body_style)]], colWidths=[520])
    support_box.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), colors.HexColor('#F4F4F5')),
        ('BOX', (0,0), (-1,-1), 1, colors.HexColor('#D4D4D8')),
        ('PADDING', (0,0), (-1,-1), 10),
    ]))
    story.append(support_box)
    story.append(Spacer(1, 10))

    # Group questions by category
    grouped_questions = defaultdict(list)
    authors_set = set()

    for item in dataset:
        cat = item.get('category') or item.get('raw_subject') or 'RECOVERED FRAGMENTS'
        grouped_questions[cat].append(item)
        
        author = item.get('author_name')
        if author and str(author).strip() not in ['N/A', 'None', 'nan', '']:
            authors_set.add(str(author).strip())

    # Acknowledgements / Author Dedication
    story.append(Paragraph("RECOVERED INTELLECTUAL CREDIT", h1_style))
    story.append(HRFlowable(width="100%", thickness=1, color=HAZARD_AMBER, spaceAfter=8))

    if authors_set:
        author_list_str = ", ".join(sorted(list(authors_set)))
        thanks_text = (
            f"Honor and gratitude are extended to the original pre-collapse scholars and researchers "
            f"whose intellectual artifacts remain preserved here: <b>{html.escape(author_list_str)}</b>."
        )
    else:
        thanks_text = (
            "Honor and gratitude are extended to all anonymous pre-collapse scholars and human researchers "
            "whose inquiries form this final repository."
        )
    story.append(Paragraph(thanks_text, body_style))
    story.append(PageBreak())

    # ==========================================
    # 3. CATEGORY INDEX
    # ==========================================
    story.append(Paragraph("ARCHIVE SECTOR INDEX", h1_style))
    story.append(HRFlowable(width="100%", thickness=2, color=RUST_RED, spaceAfter=12))

    index_table_data = [["Sector / Category Name", "Preserved Items"]]
    for top_name, items in sorted(grouped_questions.items()):
        index_table_data.append([str(top_name), f"{len(items)} Questions"])

    index_table = Table(index_table_data, colWidths=[380, 140])
    index_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), RUST_RED),
        ('TEXTCOLOR', (0,0), (-1,0), colors.white),
        ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
        ('BOTTOMPADDING', (0,0), (-1,0), 6),
        ('BACKGROUND', (0,1), (-1,-1), colors.HexColor('#F4F4F5')),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#D4D4D8')),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
    ]))
    story.append(index_table)
    story.append(PageBreak())

    # ==========================================
    # 4. QUESTION CATALOG (With Category Cover Pages)
    # ==========================================
    global_question_counter = 1

    for category_name, items in grouped_questions.items():
        
        # Dedicated Category Separator Page
        story.append(Spacer(1, 100))
        cat_banner_p = Paragraph(f"<b>SECTOR ARCHIVE</b><br/><br/>{html.escape(str(category_name)).upper()}", category_cover_title)
        
        cat_table = Table([[cat_banner_p]], colWidths=[520], rowHeights=[180])
        cat_table.setStyle(TableStyle([
            ('BACKGROUND', (0,0), (-1,-1), ASH_BLACK),
            ('ALIGN', (0,0), (-1,-1), 'CENTER'),
            ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
            ('BOX', (0,0), (-1,-1), 3, RUST_RED),
            ('PADDING', (0,0), (-1,-1), 20),
        ]))
        
        story.append(cat_table)
        story.append(Spacer(1, 20))
        
        sub_info = Paragraph(
            f"<font color='#B45309'><b>TOTAL PRESERVED ENTRIES IN THIS SECTOR:</b> {len(items)}</font>",
            ParagraphStyle('SubInfo', parent=styles['Normal'], alignment=1, fontSize=10)
        )
        story.append(sub_info)
        story.append(PageBreak())

        # Category Question List
        for item in items:
            q_elements = []

            # Sequential Question Number Header
            q_elements.append(Paragraph(f"Question {global_question_counter}", q_number_style))
            
            # Clean LaTeX math/matrices and render text
            clean_q = clean_math_text(item.get('question', 'No prompt recorded.'))
            q_elements.append(Paragraph(clean_q, body_style))

            # Question Image
            img_obj = item.get('image_preview') or item.get('image')
            rl_img = safe_process_image(img_obj)
            if rl_img:
                q_elements.append(Spacer(1, 4))
                q_elements.append(rl_img)
                q_elements.append(Spacer(1, 4))

            q_elements.append(HRFlowable(
                width="100%", thickness=0.5, 
                color=colors.HexColor('#D4D4D8'), 
                spaceBefore=8, spaceAfter=14
            ))
            
            story.append(KeepTogether(q_elements))
            global_question_counter += 1

    # Build PDF Document
    doc.build(story)
    print(f"Post-Apocalyptic Book PDF created: '{output_pdf}'")


if __name__ == "__main__":
    # generate_post_apocalyptic_book(dataset, cover_image_path="w132.jpg")
    pass


# In[20]:


generate_post_apocalyptic_book(dataset)


# In[ ]:




