"""Build the downloadable Word templates for authors.

Run from the repository root:
    python3 production/forms/make-templates.py

Writes four .docx files to public/downloads/. The formatting follows the
submission guidelines page (A4, 2.54 cm margins, Times New Roman 12 point or
Mangal 14 point for Hindi, 1.5 line spacing, line and page numbers).
"""
import json
import re
from pathlib import Path

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'public' / 'downloads'
SETTINGS = json.loads((ROOT / 'src' / 'data' / 'settings.json').read_text())
JOURNAL = SETTINGS['journalTitle']
ISSN = SETTINGS['issnOnline']
GREY = RGBColor(0x55, 0x55, 0x55)


def set_font(run_or_style, name, size, cs=False):
    font = run_or_style.font
    font.name = name
    font.size = Pt(size)
    rpr = run_or_style.element.get_or_add_rPr()
    fonts = rpr.find(qn('w:rFonts'))
    if fonts is None:
        fonts = OxmlElement('w:rFonts')
        rpr.insert(0, fonts)
    for attr in ('w:ascii', 'w:hAnsi', 'w:eastAsia', 'w:cs'):
        fonts.set(qn(attr), name)
    # Theme font attributes override explicit fonts, so drop them.
    for attr in ('w:asciiTheme', 'w:hAnsiTheme', 'w:eastAsiaTheme', 'w:cstheme'):
        if fonts.get(qn(attr)) is not None:
            del fonts.attrib[qn(attr)]
    if cs:
        szcs = OxmlElement('w:szCs')
        szcs.set(qn('w:val'), str(size * 2))
        rpr.append(szcs)


def new_doc(font='Times New Roman', size=12, hindi=False, line_numbers=True):
    doc = Document()
    sec = doc.sections[0]
    sec.page_width, sec.page_height = Cm(21), Cm(29.7)
    for side in ('left_margin', 'right_margin', 'top_margin', 'bottom_margin'):
        setattr(sec, side, Cm(2.54))
    if line_numbers:
        ln = OxmlElement('w:lnNumType')
        ln.set(qn('w:countBy'), '1')
        ln.set(qn('w:restart'), 'continuous')
        sec._sectPr.append(ln)
    normal = doc.styles['Normal']
    set_font(normal, font, size, cs=hindi)
    normal.paragraph_format.line_spacing = 1.5
    normal.paragraph_format.space_after = Pt(6)
    for name, sz in (('Title', size + 4), ('Heading 1', size + 1), ('Heading 2', size)):
        st = doc.styles[name]
        set_font(st, font, sz, cs=hindi)
        st.font.bold = True
        st.font.italic = name == 'Heading 2' and not hindi
        st.font.color.rgb = RGBColor(0, 0, 0)
        st.paragraph_format.space_before = Pt(12)
        st.paragraph_format.space_after = Pt(6)
    # Page number in the footer
    p = sec.footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run()
    for tag, text in (('begin', None), (None, 'PAGE'), ('end', None)):
        if tag:
            el = OxmlElement('w:fldChar')
            el.set(qn('w:fldCharType'), tag)
        else:
            el = OxmlElement('w:instrText')
            el.set(qn('xml:space'), 'preserve')
            el.text = text
        run._r.append(el)
    return doc


def note(doc, text):
    """Grey italic guidance the author deletes before submitting."""
    p = doc.add_paragraph()
    r = p.add_run(text)
    r.italic = True
    r.font.color.rgb = GREY
    return p


def table(doc, rows, header=True):
    t = doc.add_table(rows=len(rows), cols=len(rows[0]))
    t.style = 'Table Grid'
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, row in enumerate(rows):
        for j, val in enumerate(row):
            cell = t.cell(i, j)
            cell.text = val
            if header and i == 0:
                for r in cell.paragraphs[0].runs:
                    r.bold = True
    return t


def english_manuscript():
    doc = new_doc()
    note(doc, f'Manuscript template for {JOURNAL} (ISSN {ISSN} Online). Replace every grey note and placeholder, then delete the notes. '
              'Do NOT put author names, affiliations or acknowledgements in this file: they go on the separate title page.')
    doc.add_paragraph('Title of the Paper: Clear, Specific and Under 20 Words', style='Title')
    note(doc, 'State the topic, the setting and, where useful, the method. Avoid abbreviations.')

    doc.add_heading('Abstract', level=1)
    doc.add_paragraph('Write 150 to 250 words in one paragraph (100 to 150 for a short communication). Cover four points in order: '
                      'the research question or purpose; the method, data or sources; the main findings; and the conclusion or implication. '
                      'Do not cite references in the abstract.')
    p = doc.add_paragraph()
    p.add_run('Keywords: ').bold = True
    p.add_run('keyword one; keyword two; keyword three; keyword four (4 to 6 keywords)')

    sections = [
        ('1. Introduction', 'Introduce the problem and why it matters, state what is already known and the gap, and end with your research question or objectives.'),
        ('2. Review of Literature', 'Group earlier studies by theme, not one by one. Show how your study builds on or departs from them.'),
        ('3. Method and Materials', 'Describe the design, setting, sample or sources, tools, procedure and analysis. For human participants, name the ethics approval and consent process. '
                                     'Legal papers may replace this with "Framework of Law"; literary or historical papers with "Sources and Approach".'),
        ('4. Findings', 'Report results in a logical order, using tables and figures where they help. Do not interpret here.'),
        ('5. Discussion', 'Explain what the findings mean, compare them with earlier studies and state the implications.'),
        ('6. Limitations', 'Be honest about the limits of the sample, method or sources.'),
        ('7. Conclusion', 'Answer the research question directly, and suggest further research or practical steps. No new data.'),
    ]
    for head, text in sections:
        doc.add_heading(head, level=1)
        doc.add_paragraph(text)
        if head.startswith('4.'):
            doc.add_heading('4.1 Second-level heading (use at most two levels)', level=2)
            doc.add_paragraph('Body text continues here.')
            cap = doc.add_paragraph()
            cap.add_run('Table 1. ').bold = True
            cap.add_run('Caption goes above the table')
            table(doc, [['Variable', 'Group A (n = 60)', 'Group B (n = 60)'],
                        ['Example row', '00.0', '00.0'],
                        ['Example row', '00.0', '00.0']])
            note(doc, 'Source: state the source below each table. Use editable Word tables, never images of tables.')
            note(doc, 'Figures: insert the figure here with the caption below it, e.g. "Figure 1. Caption", and also upload it as a separate image of at least 300 dpi.')

    doc.add_heading('References', level=1)
    note(doc, 'Use one style throughout: APA 7th (empirical, health, education, social science), Bluebook 20th or ILI style (law), or MLA 9th (literature and language). '
              'Every in-text citation must appear here, and every entry must be cited. Give the DOI where one exists.')
    for ref in [
        'Author, A. A., & Author, B. B. (2024). Title of the article in sentence case. Journal Name in Title Case, 12(3), 45–67. https://doi.org/10.xxxx/xxxxx',
        'Author, C. C. (2023). Title of the book in sentence case (2nd ed.). Publisher Name.',
        'Organisation Name. (2025). Title of the report (Report No. 00). https://www.example.org/report',
    ]:
        p = doc.add_paragraph(ref)
        p.paragraph_format.left_indent = Cm(1.27)
        p.paragraph_format.first_line_indent = Cm(-1.27)
    doc.save(OUT / 'iri-manuscript-template.docx')


def hindi_manuscript():
    doc = new_doc(font='Mangal', size=14, hindi=True)
    note(doc, f'{JOURNAL} (ISSN {ISSN} ऑनलाइन) के लिए हिंदी शोध-पत्र का प्रारूप। सभी धूसर निर्देश और नमूना पाठ बदलें, फिर निर्देश हटा दें। '
              'इस फ़ाइल में लेखक का नाम, संस्थान या आभार न लिखें: ये अलग शीर्षक-पृष्ठ पर जाते हैं। यूनिकोड फ़ॉन्ट (मंगल या कोकिला, 14 पॉइंट) का प्रयोग करें।')
    doc.add_paragraph('शोध-पत्र का शीर्षक: स्पष्ट, विशिष्ट और 20 शब्दों से कम', style='Title')
    p = doc.add_paragraph()
    p.add_run('English Title: ').bold = True
    p.add_run('Title of the paper in English')

    doc.add_heading('सारांश', level=1)
    doc.add_paragraph('150 से 250 शब्दों में एक अनुच्छेद लिखें: शोध-प्रश्न या उद्देश्य, शोध-प्रविधि या स्रोत, मुख्य निष्कर्ष, और शोध का महत्व। सारांश में संदर्भ न दें।')
    p = doc.add_paragraph()
    p.add_run('बीज शब्द: ').bold = True
    p.add_run('पहला; दूसरा; तीसरा; चौथा (4 से 6 शब्द)')
    doc.add_heading('Abstract (English)', level=1)
    note(doc, 'Add an English abstract of 150 to 250 words and English keywords. If you need help, say so in the covering letter: the editorial office will help prepare it.')

    for head, text in [
        ('1. प्रस्तावना', 'विषय का परिचय, उसका महत्व, अब तक हुए कार्य में कमी, और अंत में स्पष्ट शोध-प्रश्न या उद्देश्य।'),
        ('2. पूर्ववर्ती शोध की समीक्षा', 'पहले हुए शोध को विषयवार समूहों में रखें और बताएँ कि आपका शोध उससे कैसे आगे जाता है।'),
        ('3. शोध-प्रविधि', 'शोध की विधि, स्रोत, नमूना, उपकरण और विश्लेषण की प्रक्रिया लिखें। साहित्यिक शोध में आधार-ग्रंथ और आलोचना-दृष्टि बताएँ।'),
        ('4. विश्लेषण और निष्कर्ष', 'तर्क और उदाहरणों के साथ विश्लेषण प्रस्तुत करें। उद्धरण के साथ स्रोत अवश्य दें।'),
        ('5. विवेचन', 'निष्कर्षों का अर्थ, पहले के शोध से तुलना और महत्व।'),
        ('6. उपसंहार', 'शोध-प्रश्न का सीधा उत्तर, सीमाएँ और आगे के शोध के सुझाव।'),
    ]:
        doc.add_heading(head, level=1)
        doc.add_paragraph(text)

    doc.add_heading('संदर्भ-सूची', level=1)
    note(doc, 'एक ही संदर्भ-शैली (MLA 9 या APA 7) पूरे शोध-पत्र में अपनाएँ। हर उद्धरण संदर्भ-सूची में और सूची की हर प्रविष्टि पाठ में होनी चाहिए।')
    for ref in ['लेखक का उपनाम, नाम. पुस्तक का नाम. प्रकाशक, वर्ष.',
                'लेखक का उपनाम, नाम. "लेख का शीर्षक." पत्रिका का नाम, खंड, अंक, वर्ष, पृ. 00–00.']:
        p = doc.add_paragraph(ref)
        p.paragraph_format.left_indent = Cm(1.27)
        p.paragraph_format.first_line_indent = Cm(-1.27)
    doc.save(OUT / 'iri-hindi-manuscript-template.docx')


def title_page():
    doc = new_doc(line_numbers=False)
    note(doc, 'Title page: this is the only file that carries author names. Upload it separately from the anonymous manuscript.')
    doc.add_paragraph('Title of the Paper', style='Title')
    table(doc, [
        ['Field', 'Details'],
        ['Research section', ''],
        ['Article type', 'Research article / Review article / Case comment / Short communication / Book review'],
        ['Word count (excluding references)', ''],
        ['Author 1: name, qualification, designation, institution, ORCID', ''],
        ['Author 2: name, qualification, designation, institution, ORCID', ''],
        ['Author 3: name, qualification, designation, institution, ORCID', ''],
        ['Corresponding author: email and telephone', ''],
        ['Referencing style used', 'APA 7th / Bluebook 20th / ILI / MLA 9th'],
    ])
    for head, text in [
        ('Acknowledgements', 'Thank people or institutions who helped but do not qualify as authors.'),
        ('Funding', 'Name the funder and grant number, or write: "This research received no external funding."'),
        ('Conflict of interest', 'Declare any interests, or write: "The authors declare no conflict of interest."'),
        ('Ethics approval', 'Name the approving committee, reference number and date, or explain why approval was not required.'),
        ('Use of AI tools', 'Name any tool used for language editing and what it was used for, or write: "No AI tools were used."'),
    ]:
        doc.add_heading(head, level=1)
        doc.add_paragraph(text)
    doc.save(OUT / 'iri-title-page-template.docx')


def declaration():
    text = (ROOT / 'src' / 'content' / 'pages' / 'author-declaration.md').read_text()
    body = text.split('## Covering letter and declaration', 1)[1]
    doc = new_doc(line_numbers=False)
    doc.add_paragraph('Covering Letter, Author Declaration and Licence to Publish', style='Title')
    note(doc, 'Complete every field, sign, and upload as the third file (Word or signed PDF). The corresponding author signs for all authors.')
    for raw in body.strip().splitlines():
        line = raw.strip()
        if not line or line == '>':
            continue
        if line.startswith('### '):
            doc.add_heading(line[4:], level=1)
            continue
        if line.startswith('>'):
            line = line.lstrip('> ').strip()
        p = doc.add_paragraph()
        m = re.match(r'\*\*(.+?)\*\*\s*(.*)$', line)
        if m:
            p.add_run(m.group(1)).bold = True
            p.add_run(' ' + (m.group(2) or '____________________________________________'))
        else:
            p.add_run(line)
    doc.save(OUT / 'iri-author-declaration.docx')


if __name__ == '__main__':
    OUT.mkdir(parents=True, exist_ok=True)
    english_manuscript()
    hindi_manuscript()
    title_page()
    declaration()
    for f in sorted(OUT.glob('*.docx')):
        print(f.relative_to(ROOT), f.stat().st_size, 'bytes')
