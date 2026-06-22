# Moléstias graves — art. 6º, XIV, da Lei nº 7.713/88

O laudo de isenção de IR exige **descrever apenas UMA** das moléstias graves previstas em lei
(o formulário oficial usa texto livre, não checkbox). Para câncer, o termo legal é
**"Neoplasia Maligna"**.

## Lista oficial (17 moléstias)

1. Alienação mental
2. Cardiopatia grave
3. Cegueira (inclusive monocular)
4. Contaminação por radiação
5. Doença de Parkinson
6. Esclerose múltipla
7. Espondiloartrose anquilosante
8. Estados avançados da doença de Paget (osteíte deformante)
9. Fibrose cística (mucoviscidose)
10. Hanseníase
11. Hepatopatia grave
12. Nefropatia grave
13. **Neoplasia maligna** ← câncer
14. Paralisia irreversível e incapacitante
15. Síndrome da imunodeficiência adquirida (AIDS)
16. Tuberculose ativa
17. Moléstia profissional ou acidente de trabalho

## Base legal
- **Lei nº 7.713/1988, art. 6º, XIV** — isenção dos proventos de aposentadoria/reforma/pensão.
- **Lei nº 9.250/1995, art. 30, §2º** — laudo emitido por serviço médico oficial; pode fixar
  prazo de validade quando a moléstia for passível de controle.
- **IN RFB nº 1.500/2014, art. 73** — requisitos do laudo pericial.

## Validação na skill
`preencher_laudo.py` emite um **aviso** (não bloqueia) se `molestia.nome` não casar com esta lista.
