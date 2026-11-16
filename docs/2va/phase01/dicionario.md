
# Dicionário de Dados

## 1. Entidades Fortes

### 1.1. Deputado

**Chave primária:** `idDeputado`

| Atributo | Descrição | Tipo de Dado | Restrições | Observações |
| --- | --- | --- | --- | --- |
| `idDeputado` | Código identificador do deputado | INTEGER | Chave primária, único e não nulo | Obtido da URI em `deputados.json` |
| `nome` | Nome parlamentar do deputado | TEXT | Pode ser nulo conforme a fonte | Utilizado para identificação e exibição |
| `nomeCivil` | Nome civil completo do deputado | TEXT | Pode ser nulo | Obtido de `deputados.json` |
| `cpf` | CPF do deputado | VARCHAR(11) | Exatamente 11 dígitos quando preenchido; pode ser nulo | Utilizado para associar despesas ao deputado. Preservar zeros iniciais |

### 1.2. Partido

**Chave primária:** `idPartido`

| Atributo | Descrição | Tipo de Dado | Restrições | Observações |
| --- | --- | --- | --- | --- |
| `idPartido` | Código identificador do partido | INTEGER | Chave primária, único e não nulo | Extraído de `uriPartido` em `deputadosHistorico.json` |
| `siglaPartido` | Sigla do partido político | TEXT | Pode ser nulo conforme a fonte | Não é utilizada como chave primária, pois pode sofrer alterações |

### 1.3. Fornecedor

**Chave primária:** `cnpjCPF`

| Atributo | Descrição | Tipo de Dado | Restrições | Observações |
| --- | --- | --- | --- | --- |
| `cnpjCPF` | CPF ou CNPJ do fornecedor | VARCHAR(14) | Chave primária, único, não nulo, 11 ou 14 dígitos | Armazenado sem pontuação, preservando zeros iniciais |
| `nomeFornecedor` | Nome ou razão social do fornecedor | TEXT | Pode ser nulo conforme a fonte | Obtido do campo `fornecedor` nas despesas |

### 1.4. Despesa

**Chave primária:** `idDespesa`

**Chaves estrangeiras:** `idDeputado`, `cnpjCPF`

| Atributo | Descrição | Tipo de Dado | Restrições | Observações |
| --- | --- | --- | --- | --- |
| `idDespesa` | Código interno da despesa | BIGINT | Chave primária, único e não nulo | Identificador substituto gerado durante a carga |
| `idDocumento` | Código do documento da despesa | INTEGER | Pode ser nulo e repetido | Não serve como chave primária |
| `numeroDocumento` | Número da nota ou comprovante | TEXT | Pode ser nulo | Obtido do campo `numero` |
| `tipoDocumento` | Código do tipo de documento | TEXT | Pode ser nulo | Identifica o tipo de comprovante |
| `dataEmissao` | Data e hora de emissão do documento | TIMESTAMP | Pode ser nulo | Utilizada na análise de despesas durante recessos |
| `mes` | Mês de competência da despesa | SMALLINT | Não nulo; valores de 1 a 12 | Independente do mês de emissão |
| `ano` | Ano de competência da despesa | INTEGER | Não nulo | Utilizado no agrupamento temporal |
| `numeroSubCota` | Código da categoria da despesa | INTEGER | Conforme valores da fonte | Identifica a categoria do gasto |
| `descricao` | Descrição da categoria da despesa | TEXT | Pode ser nulo | Classificação do gasto |
| `valorDocumento` | Valor bruto do documento | NUMERIC(15,2) | Conforme valores da fonte | Valor monetário em reais |
| `valorGlosa` | Valor glosado da despesa | NUMERIC(15,2) | Conforme valores da fonte | Valor informado como glosado |
| `valorLiquido` | Valor líquido da despesa | NUMERIC(15,2) | Pode conter valores negativos | Utilizado nos cálculos de gastos |
| `parcela` | Número da parcela | INTEGER | Pode ser nulo | Identificação da parcela informada |
| `urlDocumento` | Endereço eletrônico do comprovante | TEXT | Pode ser nulo | Permite consultar o documento original |
| `idDeputado` | Identificador do deputado associado | INTEGER | Chave estrangeira, pode ser nula | Referencia `Deputado(idDeputado)` |
| `cnpjCPF` | Identificador do fornecedor associado | VARCHAR(14) | Chave estrangeira, pode ser nula | Referencia `Fornecedor(cnpjCPF)` |

**Observações:**

- Das 775.769 despesas identificadas no levantamento anterior, 767.983 possuem deputado associado.
- As demais incluem despesas de lideranças partidárias e registros de deputados não identificados na base utilizada.
- Foram identificadas 153.460 despesas sem CPF ou CNPJ do fornecedor.
- Por esse motivo, as chaves estrangeiras `idDeputado` e `cnpjCPF` admitem valores nulos.
- As despesas sem fornecedor identificado podem ser utilizadas nas análises de gastos, desde que possuam deputado associado.
- Os valores líquidos devem ser armazenados conforme publicados pela fonte.

### 1.5. Proposicao

**Chave primária:** `idProposicao`

| Atributo | Descrição | Tipo de Dado | Restrições | Observações |
| --- | --- | --- | --- | --- |
| `idProposicao` | Código identificador da proposição | INTEGER | Chave primária, único e não nulo | Obtido de `proposicoes-YYYY.json` |
| `siglaTipo` | Sigla do tipo da proposição | TEXT | Conforme valores da fonte | `PL` identifica projetos de lei |
| `numero` | Número da proposição | INTEGER | Conforme valores da fonte | Numeração legislativa |
| `ano` | Ano da proposição | INTEGER | Conforme valores da fonte | Ano de identificação |
| `ementa` | Resumo do conteúdo da proposição | TEXT | Pode ser nulo | Descreve o objetivo da proposta |
| `dataApresentacao` | Data e hora de apresentação | TIMESTAMP | Pode ser nula | Registro de apresentação |
| `idSituacao` | Código da situação mais recente | INTEGER | Pode ser nulo | Obtido de `ultimoStatus.idSituacao` |
| `descricaoSituacao` | Descrição da situação legislativa | TEXT | Pode ser nulo | Obtida de `ultimoStatus.descricaoSituacao` |
| `dataUltimoStatus` | Data do último status informado | TIMESTAMP | Pode ser nulo | Não equivale necessariamente à data de aprovação |

**Observações:**

- Os atributos `idSituacao` e `descricaoSituacao` são provenientes do objeto `ultimoStatus` dos arquivos de proposições.
- O código `1140`, associado ao tipo `PL`, é utilizado para identificar projetos de lei transformados em norma jurídica.
- Deve ser verificado se `idSituacao` determina unicamente `descricaoSituacao`.
- Caso essa dependência funcional seja confirmada, os atributos poderão ser separados em uma tabela de referência denominada `Situacao_Proposicao`, para atender à terceira forma normal.

### 1.6. Orgao

**Chave primária:** `idOrgao`

| Atributo | Descrição | Tipo de Dado | Restrições | Observações |
| --- | --- | --- | --- | --- |
| `idOrgao` | Código identificador do órgão | INTEGER | Chave primária, único e não nulo | Extraído da URI em `orgaos.json` |
| `sigla` | Sigla do órgão legislativo | TEXT | Pode ser nulo | Exemplo: `PLEN` |
| `nome` | Nome completo do órgão | TEXT | Pode ser nulo | Identificação institucional |
| `codTipoOrgao` | Código do tipo de órgão | INTEGER | Conforme valores da fonte | Classificação institucional |
| `tipoOrgao` | Descrição do tipo de órgão | TEXT | Pode ser nulo | Indica a categoria institucional |

**Observações:**

- Os órgãos permitem distinguir os eventos do Plenário e das comissões.
- Deve ser avaliada a dependência funcional entre `codTipoOrgao` e `tipoOrgao` durante a normalização.

### 1.7. Evento

**Chave primária:** `idEvento`

| Atributo | Descrição | Tipo de Dado | Restrições | Observações |
| --- | --- | --- | --- | --- |
| `idEvento` | Código identificador do evento | INTEGER | Chave primária, único e não nulo | Obtido do campo `id` em `eventos-YYYY.json` |
| `descricao` | Descrição ou assunto do evento | TEXT | Pode ser nulo | Informa o conteúdo do evento |
| `descricaoTipo` | Tipo do evento legislativo | TEXT | Conforme valores da fonte | Exemplo: sessão deliberativa ou reunião |
| `situacao` | Situação do evento | TEXT | Conforme valores da fonte | Exemplo: encerrado ou cancelado |
| `dataHoraInicio` | Data e hora de início do evento | TIMESTAMP | Conforme disponibilidade da fonte | Utilizada na análise de assiduidade |
| `dataHoraFim` | Data e hora de encerramento do evento | TIMESTAMP | Pode ser nula | Deve ser igual ou posterior à data inicial quando ambas estiverem preenchidas |

**Observações:**

- O identificador correto da entidade é `idEvento`, e não `idOrgao`, corrigindo a inconsistência identificada no DER.
- A associação com os órgãos legislativos ocorre por meio de `Evento_Orgao`.
- Eventos cancelados ou apenas previstos não devem ser automaticamente incluídos no cálculo de assiduidade.
- A presença em eventos não equivale necessariamente à participação em votações nominais.

### 1.8. Teto_CEAP

**Chave primária composta:** (`siglaUF`, `vigenciaInicio`)

| Atributo | Descrição | Tipo de Dado | Restrições | Observações |
| --- | --- | --- | --- | --- |
| `siglaUF` | Sigla da unidade federativa | CHAR(2) | Parte da chave primária, não nulo | Identifica a unidade federativa |
| `vigenciaInicio` | Data de início da vigência do teto | DATE | Parte da chave primária, não nula | Permite identificar reajustes |
| `valorMensal` | Valor mensal do teto parlamentar | NUMERIC(15,2) | Não nulo, maior que zero | Expresso em reais |
| `origemValor` | Origem do valor do teto | TEXT | Conforme valores da fonte | Diferencia valores publicados de valores derivados pelo grupo |

**Observações:**

- Tabela auxiliar utilizada na análise dos limites da Cota Parlamentar.
- Não possui relacionamento direto por chave estrangeira com `Despesa`.
- A associação é realizada por meio da UF do mandato e da vigência do teto.
- O término da vigência pode ser derivado do início da próxima vigência da mesma UF.
- O identificador é composto por `siglaUF` e `vigenciaInicio`, permitindo armazenar o histórico de reajustes.

### 1.9. Periodo_Recesso

**Chave primária:** `dataInicio`

| Atributo | Descrição | Tipo de Dado | Restrições | Observações |
| --- | --- | --- | --- | --- |
| `dataInicio` | Data inicial do recesso | DATE | Chave primária, única e não nula | Primeiro dia do intervalo |
| `dataFim` | Data final do recesso | DATE | Não nula; maior ou igual à data inicial | Último dia do intervalo, inclusive |
| `ano` | Ano de referência do recesso | INTEGER | Não nulo | O período pode terminar no ano seguinte |

**Observações:**

- Tabela auxiliar utilizada para identificar despesas emitidas durante períodos de recesso legislativo.
- Não possui relacionamento direto por chave estrangeira com `Despesa`.
- A associação é realizada comparando `dataEmissao` com o intervalo do recesso.
- Despesas sem data de emissão não devem ser classificadas automaticamente como realizadas durante ou fora do recesso.

---

## 2. Entidades Fracas

### 2.1. Mandato

**Entidade proprietária:** `Deputado`

**Chave primária composta:** (`idDeputado`, `dataInicio`)

**Chave estrangeira:** `idDeputado`

| Atributo | Descrição | Tipo de Dado | Restrições | Observações |
| --- | --- | --- | --- | --- |
| `idDeputado` | Identificador do deputado proprietário | INTEGER | Parte da chave primária e chave estrangeira, não nulo | Referencia `Deputado(idDeputado)` |
| `dataInicio` | Data e hora inicial do mandato | TIMESTAMP | Parte da chave primária, não nulo | Discriminador da entidade fraca |
| `dataFim` | Data e hora final do mandato | TIMESTAMP | Pode ser nula; posterior à data inicial quando preenchida | Ausência indica término ainda não conhecido |
| `siglaUF` | Unidade federativa representada | CHAR(2) | Conforme valores da fonte | Utilizada na identificação do teto CEAP |

**Observações:**

- Os registros são obtidos de `deputadosHistorico.json`.
- O atributo `dataInicio` identifica um mandato dentro do conjunto de mandatos do mesmo deputado.
- Cada entrada abre um período de exercício e a saída correspondente encerra esse período.
- Saídas consecutivas sem nova entrada não devem gerar novos mandatos.
- Devem ser considerados os registros pertinentes à 57ª legislatura.

### 2.2. Filiacao_Partidaria

**Entidade proprietária:** `Deputado`

**Chave primária composta:** (`idDeputado`, `dataInicio`)

**Chaves estrangeiras:** `idDeputado`, `idPartido`

| Atributo | Descrição | Tipo de Dado | Restrições | Observações |
| --- | --- | --- | --- | --- |
| `idDeputado` | Identificador do deputado proprietário | INTEGER | Parte da chave primária e chave estrangeira, não nulo | Referencia `Deputado(idDeputado)` |
| `dataInicio` | Data e hora de início da filiação | TIMESTAMP | Parte da chave primária, não nulo | Discriminador da entidade fraca |
| `dataFim` | Data e hora de encerramento da filiação | TIMESTAMP | Pode ser nula; posterior à data inicial quando preenchida | Derivada do início da próxima filiação |
| `siglaPartidoEpoca` | Sigla do partido no período | TEXT | Conforme valores da fonte | Preserva a identificação histórica |
| `idPartido` | Identificador do partido relacionado | INTEGER | Chave estrangeira, não nulo | Referencia `Partido(idPartido)` |

**Observações:**

- Os registros são obtidos de `deputadosHistorico.json`.
- Cada alteração de partido gera um novo período de filiação.
- O atributo `dataFim` pode ser calculado durante a importação a partir do início da próxima filiação.
- A ausência de `dataFim` indica que não existe alteração posterior conhecida.
- Os períodos de filiação de um mesmo deputado não devem apresentar sobreposição indevida.
- A sigla histórica deve ser preservada para permitir a identificação do partido na época da despesa.
- Os intervalos são considerados no formato `[dataInicio, dataFim)`.

---

## 3. Entidades Associativas

### 3.1. Presenca_Evento

**Chave primária composta:** (`idEvento`, `idDeputado`)

**Chaves estrangeiras:** `idEvento`, `idDeputado`

| Atributo | Descrição | Tipo de Dado | Restrições | Observações |
| --- | --- | --- | --- | --- |
| `idEvento` | Identificador do evento | INTEGER | Parte da chave primária e chave estrangeira, não nulo | Referencia `Evento(idEvento)` |
| `idDeputado` | Identificador do deputado presente | INTEGER | Parte da chave primária e chave estrangeira, não nulo | Referencia `Deputado(idDeputado)` |

**Observações:**

- Os registros são obtidos de `eventosPresencaDeputados-YYYY.json`.
- A existência do registro indica presença registrada no evento.
- A combinação de evento e deputado não pode ser repetida.
- A ausência de um registro não comprova automaticamente a ausência do deputado, pois é necessário considerar a cobertura dos dados.
- Os registros representam presença em eventos legislativos, não participação em votações nominais.

### 3.2. Membro_Orgao

**Chave primária composta:** (`idOrgao`, `idDeputado`, `cargo`, `dataInicio`)

**Chaves estrangeiras:** `idOrgao`, `idDeputado`

| Atributo | Descrição | Tipo de Dado | Restrições | Observações |
| --- | --- | --- | --- | --- |
| `idOrgao` | Identificador do órgão | INTEGER | Parte da chave primária e chave estrangeira, não nulo | Referencia `Orgao(idOrgao)` |
| `idDeputado` | Identificador do deputado | INTEGER | Parte da chave primária e chave estrangeira, não nulo | Referencia `Deputado(idDeputado)` |
| `cargo` | Cargo ocupado pelo deputado | TEXT | Parte da chave primária, não nulo | Exemplo: titular, suplente ou presidente |
| `dataInicio` | Data de início da participação no órgão | DATE | Parte da chave primária, não nula | Identifica o começo do vínculo |
| `dataFim` | Data de término da participação | DATE | Pode ser nula; igual ou posterior à data inicial | Ausência indica término não informado |

**Observações:**

- Os registros são obtidos de `orgaosDeputados-L57.json`.
- Um deputado pode ocupar diferentes cargos em um mesmo órgão.
- A chave composta permite identificar os diferentes períodos e cargos.
- O vínculo com uma comissão não comprova automaticamente a obrigatoriedade de presença em todos os seus eventos.
- Para calcular a assiduidade, devem ser considerados os critérios de elegibilidade definidos pelo grupo.

### 3.3. Evento_Orgao

**Chave primária composta:** (`idEvento`, `idOrgao`)

**Chaves estrangeiras:** `idEvento`, `idOrgao`

| Atributo | Descrição | Tipo de Dado | Restrições | Observações |
| --- | --- | --- | --- | --- |
| `idEvento` | Identificador do evento | INTEGER | Parte da chave primária e chave estrangeira, não nulo | Referencia `Evento(idEvento)` |
| `idOrgao` | Identificador do órgão promotor | INTEGER | Parte da chave primária e chave estrangeira, não nulo | Referencia `Orgao(idOrgao)` |

**Observações:**

- Os registros são obtidos de `eventosOrgaos-YYYY.json`.
- Um evento pode estar associado a mais de um órgão.
- Todo evento deve possuir pelo menos um órgão associado.
- Um órgão pode não possuir eventos registrados.
- A participação total de Evento deve ser validada durante a carga dos dados.

### 3.4. Autoria

**Chave primária composta:** (`idProposicao`, `ordemAssinatura`)

**Chaves estrangeiras:** `idProposicao`, `idDeputado`

| Atributo | Descrição | Tipo de Dado | Restrições | Observações |
| --- | --- | --- | --- | --- |
| `idProposicao` | Identificador da proposição | INTEGER | Parte da chave primária e chave estrangeira, não nulo | Referencia `Proposicao(idProposicao)` |
| `ordemAssinatura` | Ordem de assinatura do autor | INTEGER | Parte da chave primária, positivo e não nulo | Diferencia os registros de autoria |
| `idDeputado` | Identificador do deputado autor | INTEGER | Chave estrangeira, não nulo | Referencia `Deputado(idDeputado)` |
| `proponente` | Indica se o autor é proponente | BOOLEAN | Verdadeiro ou falso quando informado; pode ser nulo | Obtido da normalização de `0` e `1` |

**Observações:**

- Os registros são obtidos de `proposicoesAutores-YYYY.json`.
- O atributo `idDeputado` não compõe a chave primária, pois um mesmo deputado pode aparecer mais de uma vez na mesma proposição.
- Apenas autorias de deputados identificados são consideradas.
- Para contabilizar projetos por deputado, cada proposição deve ser considerada uma única vez.

---

## 4. Dicionário dos Relacionamentos

### 4.1. Cardinalidades e participação

| Entidade A | Relacionamento | Entidade B | Cardinalidade | Participação (A / B) |
| --- | --- | --- | --- | --- |
| `Deputado` | Realiza | `Despesa` | 1:N | Parcial / Parcial |
| `Fornecedor` | Recebe | `Despesa` | 1:N | Total / Parcial |
| `Deputado` | Exerce | `Mandato` | 1:N | Parcial / Total |
| `Deputado` | Possui | `Filiacao_Partidaria` | 1:N | Parcial / Total |
| `Filiacao_Partidaria` | Refere-se a | `Partido` | N:1 | Total / Parcial |
| `Deputado` | Presenca_Evento | `Evento` | N:N | Parcial / Parcial |
| `Deputado` | Membro_Orgao | `Orgao` | N:N | Parcial / Parcial |
| `Evento` | Evento_Orgao | `Orgao` | N:N | Total / Parcial |
| `Proposicao` | Autoria | `Deputado` | N:N | Parcial / Parcial |

### 4.2. Cardinalidades mínimas e máximas

| Relacionamento | Cardinalidade da Entidade A | Cardinalidade da Entidade B |
| --- | --- | --- |
| Deputado — Despesa | (0,N) | (0,1) |
| Fornecedor — Despesa | (1,N) | (0,1) |
| Deputado — Mandato | (0,N) | (1,1) |
| Deputado — Filiacao_Partidaria | (0,N) | (1,1) |
| Filiacao_Partidaria — Partido | (1,1) | (0,N) |
| Deputado — Evento | (0,N) | (0,N) |
| Deputado — Orgao | (0,N) | (0,N) |
| Evento — Orgao | (1,N) | (0,N) |
| Proposicao — Deputado | (0,N) | (0,N) |

### 4.3. Descrição dos relacionamentos

| Relacionamento | Descrição | Restrições | Observações |
| --- | --- | --- | --- |
| `Realiza` | Deputado realiza despesas parlamentares | Uma despesa pode não possuir deputado identificado | Associação por CPF durante a importação |
| `Recebe` | Fornecedor recebe pagamentos registrados em despesas | Uma despesa pode não possuir fornecedor identificado | Associação por CPF/CNPJ normalizado |
| `Exerce` | Deputado exerce mandatos em períodos determinados | Todo mandato pertence a um deputado | Relacionamento identificador |
| `Possui` | Deputado possui histórico de filiação partidária | Toda filiação pertence a um deputado | Relacionamento identificador |
| `Refere-se` | Filiação está vinculada a determinado partido | Toda filiação válida deve possuir partido | Permite recuperar o partido histórico |
| `Presenca_Evento` | Associa deputados aos eventos em que estiveram presentes | Não permite duplicação do par evento/deputado | Utilizado no cálculo de assiduidade |
| `Membro_Orgao` | Associa deputados aos órgãos legislativos | Identificação considera órgão, deputado, cargo e data inicial | Permite vínculos em diferentes períodos |
| `Evento_Orgao` | Associa eventos aos órgãos promotores | Todo evento deve possuir pelo menos um órgão | Um evento pode possuir múltiplos órgãos |
| `Autoria` | Associa deputados às proposições de sua autoria | Identificação considera proposição e ordem de assinatura | Um deputado pode possuir múltiplas assinaturas na mesma proposição |

### 4.4. Relacionamentos temporais

| Entidade A | Entidade B | Critério de associação | Finalidade |
| --- | --- | --- | --- |
| `Despesa` | `Mandato` | Período de exercício do mandato na data pertinente à despesa | Identificar o mandato correspondente |
| `Despesa` | `Teto_CEAP` | UF do mandato e vigência do teto | Calcular o percentual de utilização da cota |
| `Despesa` | `Periodo_Recesso` | Data de emissão dentro do intervalo de recesso | Identificar despesas emitidas durante o recesso |
| `Despesa` | `Filiacao_Partidaria` | Filiação partidária vigente na data da despesa | Identificar o partido do parlamentar na época |

**Observações:**

- As associações temporais são realizadas por meio de consultas, sem chaves estrangeiras diretas.
- `Teto_CEAP` e `Periodo_Recesso` são tabelas auxiliares.
- O mês e o ano de competência não devem substituir automaticamente uma data de emissão desconhecida.

---

## 5. Atributos Derivados

| Atributo | Descrição | Tipo de Dado | Restrições | Observações |
| --- | --- | --- | --- | --- |
| `totalGasto` | Total de gastos de um deputado em determinado período | NUMERIC | Calculado por soma | Soma de `Despesa.valorLiquido` |
| `percentualCotaUtilizada` | Percentual do teto CEAP consumido | NUMERIC | Teto aplicável maior que zero | `(totalGastoMensal / tetoMensalAplicavel) * 100` |
| `quantidadePresencas` | Quantidade de eventos distintos com presença registrada | BIGINT | Valor não negativo | Calculado utilizando `Presenca_Evento` |
| `quantidadeEventosElegiveis` | Quantidade de eventos considerados para presença esperada | BIGINT | Valor não negativo | Considera mandato, vínculo com órgãos e eventos realizados |
| `indicePresenca` | Percentual de presença do deputado | NUMERIC | Indefinido quando não houver eventos elegíveis | `(quantidadePresencas / quantidadeEventosElegiveis) * 100` |
| `emRecesso` | Indica se a despesa foi emitida durante recesso legislativo | BOOLEAN | Pode ser indeterminado | Comparação com `Periodo_Recesso` |
| `quantidadePLsConvertidos` | Quantidade de projetos de lei transformados em norma jurídica | BIGINT | Valor não negativo | Contagem distinta de PLs com `idSituacao = 1140` |
| `custoMedioPorPL` | Custo médio em cota parlamentar por projeto de lei convertido | NUMERIC | Indefinido quando não houver PL convertido | `totalGasto / quantidadePLsConvertidos` |

**Observações:**

- Os atributos derivados são calculados por meio de consultas e não precisam ser armazenados nas tabelas.
- Os gastos são calculados utilizando o valor líquido publicado pela fonte.
- A presença deve ser contabilizada considerando eventos distintos.
- A ausência de eventos elegíveis torna o índice de presença indefinido.
- A ausência de projetos convertidos torna o custo médio indefinido.
- O percentual superior a 90% do teto representa um critério analítico, não uma comprovação de irregularidade.
- O custo médio por projeto convertido representa uma razão descritiva, não o custo causal da produção de uma lei.

---

## 6. Preparação e Importação dos Dados

Para a importação dos dados provenientes dos diferentes arquivos JSON, serão utilizadas tabelas de apoio antes da inserção nas tabelas definitivas.

As tabelas de apoio permitirão:

- Preservar os registros originais.
- Extrair identificadores das URIs.
- Normalizar CPF e CNPJ.
- Converter os tipos de dados.
- Identificar registros duplicados.
- Validar as chaves estrangeiras.
- Registrar inconsistências e registros rejeitados.

### 6.1. Ordem de importação

| Ordem | Tabela | Dependências |
| --- | --- | --- |
| 1 | `Deputado` | Nenhuma |
| 2 | `Partido` | Nenhuma |
| 3 | `Fornecedor` | Dados brutos das despesas |
| 4 | `Orgao` | Nenhuma |
| 5 | `Evento` | Nenhuma |
| 6 | `Proposicao` | Nenhuma |
| 7 | `Teto_CEAP` | Nenhuma |
| 8 | `Periodo_Recesso` | Nenhuma |
| 9 | `Mandato` | Deputado |
| 10 | `Filiacao_Partidaria` | Deputado e Partido |
| 11 | `Despesa` | Deputado e Fornecedor |
| 12 | `Presenca_Evento` | Deputado e Evento |
| 13 | `Membro_Orgao` | Deputado e Orgao |
| 14 | `Evento_Orgao` | Evento e Orgao |
| 15 | `Autoria` | Proposicao e Deputado |

As tabelas de apoio não fazem parte das 15 entidades do modelo conceitual.

---

## 7. Restrições Gerais

- Todos os componentes das chaves primárias devem ser obrigatórios.
- As chaves estrangeiras devem referenciar registros existentes.
- As referências opcionais de `Despesa` admitem valores nulos.
- CPF e CNPJ devem ser armazenados como texto, sem pontuação e preservando zeros iniciais.
- CPF deve possuir exatamente 11 dígitos quando informado.
- CNPJ deve possuir exatamente 14 dígitos.
- Valores monetários devem ser armazenados com precisão decimal.
- Valores ausentes devem ser representados por `NULL`, e não automaticamente por zero.
- As datas finais devem respeitar as datas iniciais dos períodos correspondentes.
- As associações temporais devem considerar a vigência das informações.
- A participação total de `Fornecedor` em `Recebe` e de `Evento` em `Evento_Orgao` deve ser validada durante a importação.

---

## 8. Avaliação das Dependências Funcionais

| Tabela | Dependência funcional a verificar | Possível solução |
| --- | --- | --- |
| `Proposicao` | `idSituacao → descricaoSituacao` | Criar `Situacao_Proposicao` |
| `Despesa` | `numeroSubCota → descricao` | Criar `Subcota` |
| `Orgao` | `codTipoOrgao → tipoOrgao` | Criar `Tipo_Orgao` |

A criação das tabelas de referência deverá ocorrer caso as dependências funcionais sejam confirmadas nos dados reais, visando eliminar dependências transitivas e atender à terceira forma normal.

---

## 9. Resumo do Modelo

| Categoria | Quantidade | Entidades |
| --- | --- | --- |
| Entidades fortes | 9 | Deputado, Partido, Fornecedor, Despesa, Proposicao, Orgao, Evento, Teto_CEAP e Periodo_Recesso |
| Entidades fracas | 2 | Mandato e Filiacao_Partidaria |
| Entidades associativas | 4 | Presenca_Evento, Membro_Orgao, Evento_Orgao e Autoria |
| **Total** | **15** | |

