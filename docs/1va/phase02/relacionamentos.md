# Relacionamentos do Modelo Conceitual

**Projeto:** Modelagem Relacional e Análise Integrada dos Dados Abertos da Câmara dos Deputados (2023–2026)
**Subtema:** Auditoria da Cota Parlamentar (CEAP) vs. Produção dos Deputados

Relacionamentos entre as entidades de [entidades.md](entidades.md), conferidos nos arquivos de `data/raw/` e `data/complementar/`. **Participação total** significa que toda ocorrência da entidade participa do relacionamento; **parcial**, que pode existir sem participar.

---

## Relacionamentos

| Entidade A | Relacionamento | Entidade B | Card. | Participação (A / B) |
| --- | --- | --- | --- | --- |
| `Deputado` | realiza | `Despesa` | 1:N | parcial / parcial |
| `Fornecedor` | recebe | `Despesa` | 1:N | total / parcial |
| `Deputado` | exerce *(identificador)* | `Mandato` | 1:N | parcial / total |
| `Deputado` | possui *(identificador)* | `Filiacao_Partidaria` | 1:N | parcial / total |
| `Filiacao_Partidaria` | refere-se a | `Partido` | N:1 | total / parcial |
| `Deputado` | `Presenca_Evento` | `Evento` | N:N | parcial / parcial |
| `Deputado` | `Membro_Orgao` | `Orgao` | N:N | parcial / parcial |
| `Evento` | `Evento_Orgao` | `Orgao` | N:N | total / parcial |
| `Proposicao` | `Autoria` | `Deputado` | N:N | parcial / parcial |

Os relacionamentos N:N são as entidades associativas de [entidades.md](entidades.md). `Deputado` é parcial em todos porque `deputados.json` tem deputados de todas as legislaturas.

## Por que algumas participações são parciais

* **Deputado → Despesa:** a ligação é pelo CPF. 767.983 de 775.769 despesas têm deputado; as demais são de lideranças partidárias (sem CPF) e de deputados da legislatura anterior (quase todas de janeiro de 2023), e ficam com a chave estrangeira nula.
* **Fornecedor → Despesa:** 153.460 despesas não têm CNPJ/CPF do fornecedor (passagens aéreas de 2023 a 2025 e complementação do auxílio-moradia). Contam nas perguntas 1 e 3, não na 2.
* **Evento ↔ Órgão:** todo evento tem órgão.

Na carga, as poucas linhas que citam um evento, órgão ou proposição ausente dos arquivos ficam de fora, para manter as chaves estrangeiras válidas.

## Ligações por data

Estas ligações não viram chave estrangeira: são resolvidas na consulta, comparando a data da despesa com o período de outra entidade.

* **Despesa → Mandato** (perguntas 1 e 3): mandato do deputado em exercício na data.
* **Despesa → Teto_CEAP** (pergunta 1): UF do mandato e teto vigente na data.
* **Despesa → Periodo_Recesso** (pergunta 2): data de emissão dentro do recesso. 27.911 despesas não têm `dataEmissao` e só podem ser situadas pelo mês e ano.
* **Despesa → Filiacao_Partidaria** (pergunta 2): partido do deputado na data.
