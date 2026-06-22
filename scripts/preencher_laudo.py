# -*- coding: utf-8 -*-
"""CLI do Laudo Pericial para Isenção de IR.

Subcomandos:
  build                                   gera templates/laudo-template.docx
  fill --vars <json|@arquivo> [--out] [--sem-tarja]
  exemplo [--out] [--sem-tarja]           preenche com exemplos/laudo-exemplo.json
  scan --docx <docx>                      lista placeholders não preenchidos

Motor de preenchimento (run-merge) reaproveitado de legal-contracts/scripts/contratos.py.
Saída sempre em JSON (UTF-8).
"""
import sys
import re
import json
import argparse
import subprocess
from pathlib import Path
from datetime import datetime, timezone

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

SKILL_DIR = Path(__file__).resolve().parent.parent
TEMPLATE_PATH = SKILL_DIR / "templates" / "laudo-template.docx"
EXEMPLO_JSON = SKILL_DIR / "exemplos" / "laudo-exemplo.json"
MEMORY = SKILL_DIR / "memory" / "_index.jsonl"
BUILDER = SKILL_DIR / "scripts" / "construir_template.py"

TARJA_MARK = "SEM VALIDADE LEGAL"
TEMPLATE_VAR_RE = re.compile(r"\{\{([\w.]+)\}\}")

# 17 moléstias graves do art. 6º, XIV, Lei 7.713/88 (+ alterações). Usadas só p/ validação.
MOLESTIAS = [
    "Alienação mental",
    "Cardiopatia grave",
    "Cegueira",
    "Contaminação por radiação",
    "Doença de Parkinson",
    "Esclerose múltipla",
    "Espondiloartrose anquilosante",
    "Estados avançados da doença de Paget (osteíte deformante)",
    "Fibrose cística (mucoviscidose)",
    "Hanseníase",
    "Hepatopatia grave",
    "Nefropatia grave",
    "Neoplasia maligna",
    "Paralisia irreversível e incapacitante",
    "Síndrome da imunodeficiência adquirida (AIDS)",
    "Tuberculose ativa",
    "Moléstia profissional ou acidente de trabalho",
]


def flatten_vars(vars, prefix=""):
    out = {}
    for k, v in vars.items():
        key = f"{prefix}{k}"
        if isinstance(v, dict):
            out.update(flatten_vars(v, prefix=f"{key}."))
        else:
            out[key] = "" if v is None else str(v)
    return out


def replace_in_paragraph(paragraph, flat):
    """Run-merge: junta runs, substitui {{var}}, reescreve no run[0] e zera o resto."""
    full = "".join(r.text for r in paragraph.runs)
    if "{{" not in full:
        return
    new = TEMPLATE_VAR_RE.sub(lambda m: flat.get(m.group(1), m.group(0)), full)
    if new == full:
        return
    if paragraph.runs:
        paragraph.runs[0].text = new
        for r in paragraph.runs[1:]:
            r.text = ""


def iter_all_paragraphs(doc):
    for p in doc.paragraphs:
        yield p
    for t in doc.tables:
        for row in t.rows:
            for cell in row.cells:
                for p in cell.paragraphs:
                    yield p
    for s in doc.sections:
        for p in s.header.paragraphs:
            yield p
        for p in s.footer.paragraphs:
            yield p


def remover_tarja(doc):
    n = 0
    for p in list(doc.paragraphs):
        if TARJA_MARK in p.text:
            p._element.getparent().remove(p._element)
            n += 1
    return n


def scan_unfilled(docx_path):
    from docx import Document
    doc = Document(str(docx_path))
    found = set()
    for p in iter_all_paragraphs(doc):
        for m in TEMPLATE_VAR_RE.finditer(p.text):
            found.add(m.group(1))
    return sorted(found)


def fill(vars, out_path, sem_tarja=False):
    from docx import Document
    if not TEMPLATE_PATH.exists():
        raise SystemExit(json.dumps(
            {"erro": "template_inexistente",
             "dica": "rode primeiro: python scripts/preencher_laudo.py build"},
            ensure_ascii=False))
    flat = flatten_vars(vars)
    doc = Document(str(TEMPLATE_PATH))
    if sem_tarja:
        remover_tarja(doc)
    for p in iter_all_paragraphs(doc):
        replace_in_paragraph(p, flat)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    doc.save(str(out_path))
    return flat


def avisos_for(flat):
    av = []
    nome = (flat.get("molestia.nome") or "").strip().lower()
    if nome and not any(nome == m.lower() or nome in m.lower() for m in MOLESTIAS):
        av.append(
            f"Moléstia '{flat.get('molestia.nome')}' não confere com a lista legal "
            f"(art. 6º, XIV). Veja references/molestias-art6.md."
        )
    if not (flat.get("servico.cnes") or "").strip():
        av.append("CNES vazio: obrigatório quando o laudo é emitido por estabelecimento de saúde.")
    return av


def append_index(rec):
    MEMORY.parent.mkdir(parents=True, exist_ok=True)
    with open(MEMORY, "a", encoding="utf-8") as f:
        f.write(json.dumps(rec, ensure_ascii=False) + "\n")


def _now_iso():
    return datetime.now(timezone.utc).isoformat()


def _do_fill(vars, out, sem_tarja):
    out = Path(out).resolve()
    flat = fill(vars, out, sem_tarja)
    leftover = scan_unfilled(out)
    av = avisos_for(flat)
    append_index({
        "ts": _now_iso(),
        "paciente_cpf": flat.get("paciente.cpf"),
        "molestia": flat.get("molestia.nome"),
        "cid": flat.get("molestia.cid"),
        "servico_cnpj": flat.get("servico.cnpj"),
        "out": str(out),
        "sem_tarja": bool(sem_tarja),
    })
    print(json.dumps(
        {"filled": str(out), "unfilled_placeholders": leftover, "avisos": av},
        ensure_ascii=False))


def cmd_build(args):
    r = subprocess.run([sys.executable, str(BUILDER)], capture_output=True, text=True, encoding="utf-8")
    if r.stdout:
        sys.stdout.write(r.stdout)
    if r.stderr:
        sys.stderr.write(r.stderr)
    print(json.dumps(
        {"build": "ok" if r.returncode == 0 else "erro", "template": str(TEMPLATE_PATH)},
        ensure_ascii=False))


def _load_vars(arg):
    # aceita JSON inline, caminho de arquivo, ou @arquivo
    if arg.startswith("@"):
        arg = arg[1:]
    p = Path(arg)
    raw = p.read_text(encoding="utf-8") if p.exists() else arg
    return json.loads(raw)


def cmd_fill(args):
    vars = _load_vars(args.vars)
    out = args.out or str(SKILL_DIR / "exemplos" / "laudo-preenchido.docx")
    _do_fill(vars, out, args.sem_tarja)


def cmd_exemplo(args):
    vars = json.loads(EXEMPLO_JSON.read_text(encoding="utf-8"))
    out = args.out or str(SKILL_DIR / "exemplos" / "laudo-exemplo.docx")
    _do_fill(vars, out, args.sem_tarja)


def cmd_scan(args):
    print(json.dumps(
        {"unfilled_placeholders": scan_unfilled(Path(args.docx).resolve())},
        ensure_ascii=False))


def main():
    ap = argparse.ArgumentParser(description="Laudo Pericial Isenção IR — gerador de modelo DOCX")
    sub = ap.add_subparsers(dest="cmd", required=True)

    sub.add_parser("build")

    pf = sub.add_parser("fill")
    pf.add_argument("--vars", required=True, help="JSON inline ou caminho/@arquivo .json")
    pf.add_argument("--out")
    pf.add_argument("--sem-tarja", action="store_true", dest="sem_tarja")

    pe = sub.add_parser("exemplo")
    pe.add_argument("--out")
    pe.add_argument("--sem-tarja", action="store_true", dest="sem_tarja")

    ps = sub.add_parser("scan")
    ps.add_argument("--docx", required=True)

    args = ap.parse_args()
    {"build": cmd_build, "fill": cmd_fill, "exemplo": cmd_exemplo, "scan": cmd_scan}[args.cmd](args)


if __name__ == "__main__":
    main()
