# -*- coding: utf-8 -*-
"""Gera o template DOCX do Laudo Pericial para Isenção de IR (modelo oficial RFB).

Saída: ../templates/laudo-template.docx (com placeholders {{objeto.campo}}).
Reprodutível: rode novamente a qualquer momento para regenerar o template.
"""
import sys
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ROW_HEIGHT_RULE
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

SKILL_DIR = Path(__file__).resolve().parent.parent
TEMPLATE_PATH = SKILL_DIR / "templates" / "laudo-template.docx"

TITULO = "LAUDO PERICIAL PARA FINS DE ISENÇÃO DO IMPOSTO DE RENDA"
SUBTITULO = "(Consulte as orientações de preenchimento na página seguinte)"
TARJA_TEXT = "EXEMPLO / MODELO — SEM VALIDADE LEGAL"
FRASE_FIXA = (
    "Declaro, sob as penas da Lei, que o(a) paciente identificado(a) é "
    "portador(a) da moléstia grave, ou profissional, acima especificada."
)
HEADER_FILL = "1F3864"   # azul escuro — cabeçalho de seção
LABEL_FILL = "D9E1F2"    # azul claro — rótulos


def shade_cell(cell, fill):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), fill)
    tcPr.append(shd)


def set_cell(cell, text="", bold=False, size=10, italic=False, color=None, align=None):
    cell.text = ""
    p = cell.paragraphs[0]
    if align is not None:
        p.alignment = align
    run = p.add_run(text)
    run.bold = bold
    run.italic = italic
    run.font.size = Pt(size)
    if color:
        run.font.color.rgb = RGBColor.from_string(color)
    return cell


def set_row_height(row, cm):
    row.height = Cm(cm)
    row.height_rule = WD_ROW_HEIGHT_RULE.AT_LEAST


def new_section_table(doc):
    t = doc.add_table(rows=0, cols=2)
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    return t


def section_header(table, title):
    row = table.add_row()
    cell = row.cells[0].merge(row.cells[1])
    set_cell(cell, title, bold=True, size=10, color="FFFFFF")
    shade_cell(cell, HEADER_FILL)
    return row


def label_row(table, left, right=""):
    row = table.add_row()
    set_cell(row.cells[0], left, bold=True, size=8)
    shade_cell(row.cells[0], LABEL_FILL)
    set_cell(row.cells[1], right, bold=True, size=8)
    shade_cell(row.cells[1], LABEL_FILL)
    return row


def value_row(table, left, right="", height_cm=None):
    row = table.add_row()
    set_cell(row.cells[0], left, size=10)
    set_cell(row.cells[1], right, size=10)
    if height_cm:
        set_row_height(row, height_cm)
    return row


def full_row(table, text, label=False, height_cm=None):
    row = table.add_row()
    cell = row.cells[0].merge(row.cells[1])
    if label:
        set_cell(cell, text, bold=True, size=8)
        shade_cell(cell, LABEL_FILL)
    else:
        set_cell(cell, text, size=10)
    if height_cm:
        set_row_height(row, height_cm)
    return row


def spacer(doc, pts=6):
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(pts)
    return p


def build():
    doc = Document()
    for s in doc.sections:
        s.left_margin = Cm(1.8)
        s.right_margin = Cm(1.8)
        s.top_margin = Cm(1.2)
        s.bottom_margin = Cm(1.2)

    # Título + subtítulo
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run(TITULO)
    r.bold = True
    r.font.size = Pt(13)

    ps = doc.add_paragraph()
    ps.alignment = WD_ALIGN_PARAGRAPH.CENTER
    rs = ps.add_run(SUBTITULO)
    rs.italic = True
    rs.font.size = Pt(8)

    # Tarja (removível via --sem-tarja no preenchimento)
    pt = doc.add_paragraph()
    pt.alignment = WD_ALIGN_PARAGRAPH.CENTER
    rt = pt.add_run(TARJA_TEXT)
    rt.bold = True
    rt.font.size = Pt(11)
    rt.font.color.rgb = RGBColor.from_string("C00000")
    spacer(doc, 2)

    # 1. Serviço Médico Emitente
    t1 = new_section_table(doc)
    section_header(t1, "SERVIÇO MÉDICO EMITENTE")
    label_row(t1, "Nome completo do Serviço Médico Oficial", "CNPJ")
    value_row(t1, "{{servico.nome}}", "{{servico.cnpj}}")
    label_row(t1, "", "CNES (Cadastro Nacional de Estabelecimentos de Saúde)")
    value_row(t1, "", "{{servico.cnes}}")
    spacer(doc, 2)

    # 2. Identificação do paciente
    t2 = new_section_table(doc)
    section_header(t2, "IDENTIFICAÇÃO DO(A) PACIENTE")
    label_row(t2, "Nome completo do(a) paciente", "CPF")
    value_row(t2, "{{paciente.nome}}", "{{paciente.cpf}}")
    spacer(doc, 2)

    # 3. Moléstia e fundamentação
    t3 = new_section_table(doc)
    section_header(t3, "IDENTIFICAÇÃO DA MOLÉSTIA E FUNDAMENTAÇÃO")
    label_row(
        t3,
        "Nome da moléstia (art. 6º, XIV, Lei nº 7.713/88 e art. 30, §2º, Lei nº 9.250/95)",
        "CID",
    )
    value_row(t3, "{{molestia.nome}}", "{{molestia.cid}}")
    label_row(t3, "Data em que foi contraída ou diagnosticada", "")
    value_row(t3, "{{molestia.data_diagnostico}}", "")
    full_row(t3, "Fundamentação Médica", label=True)
    full_row(t3, "{{molestia.fundamentacao}}", height_cm=3.8)
    spacer(doc, 2)

    # 4. Identificação e declaração do médico
    t4 = new_section_table(doc)
    section_header(t4, "IDENTIFICAÇÃO E DECLARAÇÃO DO(A) MÉDICO(A)")
    label_row(t4, "Nome completo do(a) médico(a)", "CPF")
    value_row(t4, "{{medico.nome}}", "{{medico.cpf}}")
    label_row(t4, "Matrícula (Nº de Registro no Serviço Médico Oficial)", "CNS")
    value_row(t4, "{{medico.matricula}}", "{{medico.cns}}")
    label_row(t4, "CRM", "")
    value_row(t4, "{{medico.crm}}", "")
    full_row(t4, FRASE_FIXA, label=False)
    spacer(doc, 2)

    # 5. Carimbo e assinatura
    t5 = new_section_table(doc)
    section_header(t5, "CARIMBO E ASSINATURA")
    label_row(t5, "Carimbo do Serviço Médico Oficial", "Carimbo e Assinatura do(a) Médico(a)")
    value_row(t5, "", "", height_cm=2.6)
    label_row(t5, "", "Data")
    value_row(t5, "", "{{assinatura.local_data}}")

    TEMPLATE_PATH.parent.mkdir(parents=True, exist_ok=True)
    doc.save(str(TEMPLATE_PATH))
    print(f"template_gerado: {TEMPLATE_PATH}")


if __name__ == "__main__":
    build()
