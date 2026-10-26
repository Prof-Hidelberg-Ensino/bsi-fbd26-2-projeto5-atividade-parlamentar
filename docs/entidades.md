# Entidades do Modelo Conceitual

**Projeto:** Modelagem Relacional e Análise Integrada dos Dados Abertos da Câmara dos Deputados (2023–2026)
**Subtema:** Auditoria da Cota Parlamentar (CEAP) vs. Produção dos Deputados
**Verificação:** chaves conferidas nos arquivos de `data/raw/` e de `data/complementar/`.

---

# 1. Perguntas que o Modelo Precisa Responder

1. **Gastos vs. assiduidade:** existe correlação entre os parlamentares que consomem mais de 90% do teto da CEAP e baixos índices de presença em sessões e eventos?
2. **Padrões de fornecedores:** quais CNPJs concentram pagamentos recorrentes de múltiplos parlamentares de diferentes partidos em períodos de recesso legislativo?
3. **Custo por produção efetiva:** qual o custo médio em cota parlamentar por projeto de lei efetivamente transformado em norma jurídica?

O modelo contém apenas as entidades necessárias para responder a essas três perguntas.

---

# 2. Entidades Fortes

| Entidade | Chave primária | Origem | Uso |
| --- | --- | --- | --- |
| `Deputado` | `idDeputado` | `deputados.json` (o número vem do final da `uri`). O CPF vem de `deputadosDetalhes.json`. | Perguntas 1, 2 e 3. O CPF liga o deputado às despesas. |
| `Partido` | `idPartido` | `uriPartido` e `siglaPartido` de `deputadosHistorico.json` | Pergunta 2. A sigla não serve como chave porque muda em fusões (PSL + DEM → UNIÃO). |
| `Fornecedor` | `cnpjCPF` | Despesas | Pergunta 2. O arquivo traz a máscara fora do lugar e espaço no final (`085.324.290/0013-1 `); a chave guarda só os dígitos. |
| `Despesa` | `idDespesa` (chave substituta) | `Ano-YYYY.json` | Perguntas 1, 2 e 3. `idDocumento` não serve como chave: vem nulo em 29.854 linhas e se repete em 39.414. |
| `Proposicao` | `idProposicao` | `proposicoes-YYYY.json` | Pergunta 3. O projeto de lei é `siglaTipo = 'PL'`; transformado em norma é `ultimoStatus.idSituacao = '1140'`. |
| `Orgao` | `idOrgao` | `orgaos.json` (o número vem do final da `uri`) | Pergunta 1: Plenário e comissões que promovem os eventos. |
| `Evento` | `idEvento` | `eventos-YYYY.json` | Pergunta 1: sessões e reuniões, base da presença. |
| `Teto_CEAP` | (`siglaUF`, `vigenciaInicio`) | `tetoCEAP.json` | Pergunta 1: valor mensal da cota por UF. É reajustado (em 2023 e 2026), por isso é guardado com vigência. |
| `Periodo_Recesso` | `dataInicio` | `periodosRecesso.json` | Pergunta 2: 18 a 31 de julho e 23 de dezembro a 1º de fevereiro (CF, art. 57). |

---

# 3. Entidades Fracas

| Entidade | Proprietária | Chave primária | Uso |
| --- | --- | --- | --- |
| `Mandato` | `Deputado` | (`idDeputado`, `dataInicio`) | Perguntas 1 e 3: período em exercício e UF (`siglaUF`). Vem de `deputadosHistorico.json`: cada registro *Entrada* abre um mandato e a *Saída* seguinte o fecha (`dataFim` nula se ainda em exercício). Saídas seguidas, sem entrada entre elas, são licenças renovadas: só a primeira conta. |
| `Filiacao_Partidaria` | `Deputado` | (`idDeputado`, `dataInicio`) | Pergunta 2: partido do deputado na data da despesa. Vem de `deputadosHistorico.json`: o partido no início da 57ª legislatura (1º/02/2023) mais cada *Alteração de partido*; termina quando começa a seguinte. 5 alterações aparecem duas vezes e entram uma só. |

---

# 4. Entidades Associativas

| Associação | Entre | Chave primária | Origem | Uso |
| --- | --- | --- | --- | --- |
| `Presenca_Evento` | `Deputado` × `Evento` | (`idEvento`, `idDeputado`) | `eventosPresencaDeputados-YYYY.json` | Pergunta 1: eventos em que o deputado esteve. |
| `Membro_Orgao` | `Deputado` × `Orgao` | (`idOrgao`, `idDeputado`, `cargo`, `dataInicio`) | `orgaosDeputados-L57.json` | Pergunta 1: eventos de comissão em que o deputado deveria estar. O Plenário não tem membros: nas sessões dele, contam todos os deputados com `Mandato` em exercício. |
| `Evento_Orgao` | `Evento` × `Orgao` | (`idEvento`, `idOrgao`) | `eventosOrgaos-YYYY.json` | Pergunta 1: órgão que promoveu o evento (pode haver mais de um). |
| `Autoria` | `Proposicao` × `Deputado` | (`idProposicao`, `ordemAssinatura`) | `proposicoesAutores-YYYY.json` | Pergunta 3: deputados autores do PL. Autores que não são deputados ficam fora. `idDeputado` não entra na chave porque se repete na mesma proposição em 18 casos. |
