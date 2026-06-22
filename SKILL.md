---
name: laudo-pericial-isencao-ir
description: "Preenche o Laudo Pericial para Fins de Isenção do Imposto de Renda (modelo oficial RFB, moléstia grave / neoplasia maligna) gerando um .docx editável a partir de um template versionado com placeholders. Use quando pedirem para montar/preencher/simular um laudo de isenção de IR por doença grave (câncer, cardiopatia, etc.)."
risk: medium
source: custom
date_added: "2026-06-19"
---

# Laudo Pericial — Isenção de Imposto de Renda

Gera o **Laudo Pericial para Fins de Isenção do Imposto de Renda** (modelo oficial da Receita
Federal, Lei 7.713/88 art. 6º XIV) como `.docx` editável. Template recriado por código com
placeholders `{{objeto.campo}}`; preenchimento via run-merge (reaproveitado da `legal-contracts`).

## ⚠️ Disclaimer (leia primeiro)

- Esta skill gera um **MODELO / RASCUNHO**. Um laudo **válido** exige emissão por **Serviço
  Médico Oficial real**, com **assinatura, carimbo e CRM** de médico responsável.
- A skill **nunca** fabrica uma declaração médica verdadeira nem inventa CRM/CNPJ/CNES reais.
- Os dados de `exemplos/laudo-exemplo.json` são **fictícios** (números reprovam dígito verificador).
- Por padrão, todo documento gerado leva a tarja **"EXEMPLO / MODELO — SEM VALIDADE LEGAL"**.
  Ela só sai com a flag `--sem-tarja` (modo produção, para um médico real preencher e assinar).

## Use esta skill quando
- Pedirem para preencher/montar/simular um laudo de isenção de IR por moléstia grave.
- Precisar de um modelo editável do laudo pericial RFB para um paciente (ex.: câncer).

## Não use quando
- For necessária validade legal sem um médico/serviço oficial real assinando (a skill não supre isso).
- A tarefa não envolver o laudo de isenção de IR.

## Pré-requisito
```
pip install -r requirements.txt   # python-docx
```

## Comandos (`scripts/preencher_laudo.py`)
```
build                                          # gera templates/laudo-template.docx
exemplo [--out <docx>] [--sem-tarja]           # preenche com exemplos/laudo-exemplo.json
fill --vars <json|@arquivo> [--out] [--sem-tarja]
scan --docx <docx>                             # lista {{placeholders}} não preenchidos
```

Exemplos:
```
python scripts/preencher_laudo.py build
python scripts/preencher_laudo.py exemplo --out exemplos/laudo-exemplo.docx
python scripts/preencher_laudo.py fill --vars @dados.json --out saida.docx --sem-tarja
python scripts/preencher_laudo.py scan --docx saida.docx
```

A saída é JSON: `{filled, unfilled_placeholders, avisos}`. `unfilled_placeholders` deve vir vazio.

## Campos (vars)
Estrutura aninhada (ver `references/campos-map.yaml`):
`servico{nome,cnpj,cnes}`, `paciente{nome,cpf}`,
`molestia{nome,cid,data_diagnostico,fundamentacao}`,
`medico{nome,cpf,matricula,cns,crm}`, `assinatura{local_data}`.
Todos obrigatórios, exceto `servico.cnes` (só se emitido por estabelecimento de saúde).

## Regras
- `molestia.nome` deve ser uma das 17 moléstias legais (`references/molestias-art6.md`).
  Câncer = **"Neoplasia Maligna"**. Fora da lista → aviso (não bloqueia).
- A frase legal "Declaro, sob as penas da Lei…" é **literal no template** — não vem de vars,
  para não poder ser adulterada.
- Toda geração é registrada em `memory/_index.jsonl`.

## Referências
- `references/campos-map.yaml` — placeholders e condicionais.
- `references/molestias-art6.md` — moléstias legais + base legal.
- `references/instrucoes-oficiais.md` — orientações oficiais (pág. 2 do PDF RFB).
