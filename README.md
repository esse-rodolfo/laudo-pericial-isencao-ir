# laudo-pericial-isencao-ir

Skill (Claude Code / Agent Skills) que gera o **Laudo Pericial para Fins de Isenção do Imposto de
Renda** — modelo oficial da Receita Federal (moléstia grave / neoplasia maligna, Lei 7.713/88
art. 6º XIV) — como `.docx` editável, a partir de um template versionado com placeholders
`{{objeto.campo}}`.

> **why use many doc when few placeholder fill trick.**

## ⚠️ Disclaimer

- Gera um **MODELO / RASCUNHO**. Um laudo **válido** exige emissão por **Serviço Médico Oficial
  real**, com **assinatura, carimbo e CRM** de médico responsável.
- A skill **nunca** fabrica declaração médica verdadeira nem inventa CRM/CNPJ/CNES reais.
- Por padrão todo documento sai com a tarja **"EXEMPLO / MODELO — SEM VALIDADE LEGAL"**; ela só é
  removida com `--sem-tarja` (modo produção, para um médico real preencher e assinar).
- Dados em `exemplos/laudo-exemplo.json` são **fictícios** (números reprovam dígito verificador).

## Requisitos
- Python ≥ 3.9
- `pip install -r requirements.txt` (python-docx)
- (Opcional) LibreOffice para converter o `.docx` em PDF.

## Instalação como skill

Copie a pasta para o diretório de skills do seu agente:

```bash
# Claude Code (global)
git clone https://github.com/esse-rodolfo/laudo-pericial-isencao-ir ~/.claude/skills/laudo-pericial-isencao-ir
cd ~/.claude/skills/laudo-pericial-isencao-ir
pip install -r requirements.txt
```

No Windows (Atlas):
```powershell
git clone https://github.com/esse-rodolfo/laudo-pericial-isencao-ir C:\Atlas\core\.claude\skills\laudo-pericial-isencao-ir
```

A skill aparece na próxima sessão do agente.

## Uso

```bash
# 1) gerar o template (1x)
python scripts/preencher_laudo.py build

# 2) demo com dados fictícios
python scripts/preencher_laudo.py exemplo --out exemplos/laudo-exemplo.docx

# 3) preencher com dados reais (modo produção, sem tarja — médico assina)
python scripts/preencher_laudo.py fill --vars @dados.json --out laudo.docx --sem-tarja

# 4) checar placeholders não preenchidos
python scripts/preencher_laudo.py scan --docx laudo.docx
```

Saída em JSON: `{filled, unfilled_placeholders, avisos}` — `unfilled_placeholders` deve vir vazio.

### Campos (`dados.json`)

```json
{
  "servico":   { "nome": "", "cnpj": "", "cnes": "" },
  "paciente":  { "nome": "", "cpf": "" },
  "molestia":  { "nome": "Neoplasia Maligna", "cid": "", "data_diagnostico": "", "fundamentacao": "" },
  "medico":    { "nome": "", "cpf": "", "matricula": "", "cns": "", "crm": "" },
  "assinatura":{ "local_data": "Cidade/UF, DD de mês de AAAA" }
}
```

Todos obrigatórios, exceto `servico.cnes` (só se emitido por estabelecimento de saúde).
`molestia.nome` deve ser uma das 17 moléstias legais — veja [`references/molestias-art6.md`](references/molestias-art6.md).
Câncer = **"Neoplasia Maligna"**.

## Estrutura

```
SKILL.md                      contrato da skill (descrição/triggers) + disclaimer
scripts/construir_template.py recria o formulário RFB do zero (python-docx)
scripts/preencher_laudo.py    CLI: build | fill | exemplo | scan
templates/laudo-template.docx template com {{placeholders}}
references/                    campos-map.yaml · molestias-art6.md · instrucoes-oficiais.md
exemplos/                      laudo-exemplo.json + laudo-exemplo.docx (demo)
```

## Base legal
Lei nº 7.713/1988 (art. 6º, XIV) · Lei nº 9.250/1995 (art. 30, §2º) · IN RFB nº 1.500/2014 (art. 73).

## Licença
MIT.
