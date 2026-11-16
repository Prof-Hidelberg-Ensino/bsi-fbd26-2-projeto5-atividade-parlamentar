# Avaliação do Modelo Relacional com as 3 Formas Normais

**Projeto:** Modelagem Relacional e Análise Integrada da Câmara dos Deputados (2023–2026)
**Disciplina:** Fundamentos de Banco de Dados (FBD) - UAST / UFRPE
**Etapa:** 2VA - Fase 01

## 1. Regras de normalização

| Forma normal | Regra |
| --- | --- |
| 1FN | Todos os atributos são atômicos (sem campos multivalorados ou compostos) e a tabela possui chave primária |
| 2FN | Está na 1FN e nenhum atributo não-chave depende de apenas parte da chave primária composta |
| 3FN | Está na 2FN e nenhum atributo não-chave depende de outro atributo não-chave (sem dependência transitiva) |

## 2. Grau de normalização por tabela

| Tabela | Chave primária | 1FN | 2FN | 3FN | Grau |
| --- | --- | --- | --- | --- | --- |
| Deputado | idDeputado | Sim | Sim | Sim | **3FN** |
| Partido | idPartido | Sim | Sim | Sim | **3FN** |
| Fornecedor | cnpjCPF | Sim | Sim | Sim | **3FN** |
| Orgao | idOrgao | Sim | Sim | Não | **2FN** |
| Evento | idEvento | Sim | Sim | Sim | **3FN** |
| Proposicao | idProposicao | Sim | Sim | Não | **2FN** |
| Teto_CEAP | (siglaUF, vigenciaInicio) | Sim | Sim | Sim | **3FN** |
| Periodo_Recesso | dataInicio | Sim | Sim | Sim | **3FN** |
| Despesa | idDespesa | Sim | Sim | Não | **2FN** |
| Mandato | (idDeputado, dataInicio) | Sim | Sim | Sim | **3FN** |
| Filiacao_Partidaria | (idDeputado, dataInicio) | Sim | Sim | Sim | **3FN** |
| Presenca_Evento | (idEvento, idDeputado) | Sim | Sim | Sim | **3FN** |
| Membro_Orgao | (idOrgao, idDeputado, cargo, dataInicio) | Sim | Sim | Sim | **3FN** |
| Evento_Orgao | (idEvento, idOrgao) | Sim | Sim | Sim | **3FN** |
| Autoria | (idProposicao, ordemAssinatura) | Sim | Sim | Sim | **3FN** |

## 3. Justificativa por regra

### 1FN

Todas as tabelas satisfazem a 1FN. Todos os atributos são atômicos, sem campos multivalorados nem compostos, e todas as tabelas possuem chave primária definida.

### 2FN

Todas as tabelas satisfazem a 2FN.

- As tabelas com chave primária simples satisfazem a 2FN automaticamente.
- Nas tabelas com chave composta (`Teto_CEAP`, `Mandato`, `Filiacao_Partidaria`, `Presenca_Evento`, `Membro_Orgao`, `Evento_Orgao` e `Autoria`), todo atributo não-chave depende da chave inteira, e não de apenas parte dela.

### 3FN

Doze tabelas satisfazem a 3FN. Três tabelas apresentam dependência transitiva, isto é, um atributo não-chave determina outro atributo não-chave:

| Tabela | Dependência transitiva |
| --- | --- |
| Orgao | `codTipoOrgao → tipoOrgao` |
| Proposicao | `idSituacao → descricaoSituacao` |
| Despesa | `numeroSubCota → descricao` |

Essas dependências coincidem com as listadas na seção 8 do dicionário de dados ("Avaliação das Dependências Funcionais"). Por isso, essas três tabelas ficam no grau **2FN**.

## 4. Resumo

| Grau | Quantidade | Tabelas |
| --- | --- | --- |
| 3FN | 12 | Deputado, Partido, Fornecedor, Evento, Teto_CEAP, Periodo_Recesso, Mandato, Filiacao_Partidaria, Presenca_Evento, Membro_Orgao, Evento_Orgao, Autoria |
| 2FN | 3 | Orgao, Proposicao, Despesa |
| 1FN | 15 | Todas as tabelas satisfazem a 1FN |
