
# Dicionário de Dados

## 1. Entidades Fortes

### 1.1. Deputado

**Chave primária:** `idDeputado`

| Atributo | Descrição | Tipo de Dado | Restrições | Observações |
| --- | --- | --- | --- | --- |
| `idDeputado` | Código identificador do deputado | `INTEGER` | Chave primária, NOT NULL | Obtido da URI em `deputados.json` |
| `nome` | Nome parlamentar do deputado | `VARCHAR(150)` | NOT NULL | Utilizado para identificação e exibição |
| `nomeCivil` | Nome civil completo do deputado | `VARCHAR(255)` | NULL | Obtido de `deputados.json` |
| `cpf` | CPF do deputado | `VARCHAR(11)` | NULL, UNIQUE, CHECK de 11 dígitos numéricos | Utilizado para associar despesas ao deputado. Preserva zeros iniciais |

### 1.2. Partido

**Chave primária:** `idPartido`

| Atributo | Descrição | Tipo de Dado | Restrições | Observações |
| --- | --- | --- | --- | --- |
| `idPartido` | Código identificador do partido | `INTEGER` | Chave primária, NOT NULL | Extraído de `uriPartido` em `deputadosHistorico.json` |
| `siglaPartido` | Sigla do partido político | `VARCHAR(20)` | NOT NULL | Não é utilizada como chave primária, pois pode sofrer alterações |

### 1.3. Fornecedor

**Chave primária:** `cnpjCPF`

| Atributo | Descrição | Tipo de Dado | Restrições | Observações |
| --- | --- | --- | --- | --- |
| `cnpjCPF` | CPF ou CNPJ do fornecedor | `VARCHAR(14)` | Chave primária, NOT NULL, CHECK de 11 ou 14 dígitos numéricos | Armazenado sem pontuação, preservando zeros iniciais |
| `nomeFornecedor` | Nome ou razão social do fornecedor | `VARCHAR(255)` | NULL | Obtido do campo `fornecedor` nos arquivos de despesas |

### 1.4. Despesa

**Chave primária:** `idDespesa`

**Chaves estrangeiras:** `idDeputado`, `cnpjCPF`

| Atributo | Descrição | Tipo de Dado | Restrições | Observações |
| --- | --- | --- | --- | --- |
| `idDespesa` | Código interno da despesa | `BIGINT` | Chave primária, NOT NULL, GENERATED ALWAYS AS IDENTITY | Identificador substituto gerado automaticamente |
| `idDocumento` | Código do documento da despesa | `BIGINT` | NULL | Pode apresentar valores repetidos e não serve como chave primária |
| `numeroDocumento` | Número da nota ou comprovante | `VARCHAR(100)` | NULL | Obtido do campo `numero` |
| `tipoDocumento` | Código do tipo de documento | `VARCHAR(20)` | NULL | Identifica o tipo de comprovante |
| `dataEmissao` | Data e hora de emissão do documento | `TIMESTAMP` | NULL | Utilizada na análise de despesas durante recessos |
| `mes` | Mês de competência da despesa | `INTEGER` | NOT NULL, CHECK entre 1 e 12 | Independente do mês de emissão |
| `ano` | Ano de competência da despesa | `INTEGER` | NOT NULL | Utilizado no agrupamento temporal |
| `numeroSubCota` | Código da categoria da despesa | `INTEGER` | NOT NULL | Identifica a categoria do gasto |
| `descricao` | Descrição da categoria da despesa | `VARCHAR(255)` | NOT NULL | Classificação do gasto |
| `valorDocumento` | Valor bruto do documento | `NUMERIC(12,2)` | NOT NULL | Valor monetário em reais |
| `valorGlosa` | Valor glosado da despesa | `NUMERIC(12,2)` | NOT NULL, DEFAULT 0.00 | Valor informado como glosado |
| `valorLiquido` | Valor líquido da despesa | `NUMERIC(12,2)` | NOT NULL | Utilizado nos cálculos de gastos. Admite valores negativos referentes a restituições e estornos |
| `parcela` | Número da parcela | `INTEGER` | NOT NULL, DEFAULT 0 | Identificação da parcela informada |
| `urlDocumento` | Endereço eletrônico do comprovante | `TEXT` | NULL | Permite consultar o documento original |
| `idDeputado` | Identificador do deputado associado | `INTEGER` | Chave estrangeira, NULL, ON DELETE SET NULL, ON UPDATE CASCADE | Referencia `Deputado(idDeputado)`. Algumas despesas pertencem a lideranças partidárias ou deputados não identificados na base |
| `cnpjCPF` | Identificador do fornecedor associado | `VARCHAR(14)` | Chave estrangeira, NULL, ON DELETE SET NULL, ON UPDATE CASCADE | Referencia `Fornecedor(cnpjCPF)`. Existem despesas sem documento do fornecedor |

### 1.5. Proposicao

**Chave primária:** `idProposicao`

| Atributo | Descrição | Tipo de Dado | Restrições | Observações |
| --- | --- | --- | --- | --- |
| `idProposicao` | Código identificador da proposição | `INTEGER` | Chave primária, NOT NULL | Obtido de `proposicoes-YYYY.json` |
| `siglaTipo` | Sigla do tipo da proposição | `VARCHAR(20)` | NOT NULL | `PL` identifica projetos de lei |
| `numero` | Número da proposição | `INTEGER` | NOT NULL | Numeração legislativa |
| `ano` | Ano da proposição | `INTEGER` | NOT NULL | Ano de identificação da proposição |
| `ementa` | Resumo do conteúdo da proposição | `TEXT` | NULL | Descreve o objetivo da proposta |
| `dataApresentacao` | Data e hora de apresentação da proposição | `TIMESTAMP` | NOT NULL | Registro de apresentação |
| `idSituacao` | Código da situação mais recente | `INTEGER` | NULL | Obtido de `ultimoStatus.idSituacao`. O código `1140` identifica a transformação em norma jurídica |
| `descricaoSituacao` | Descrição da situação legislativa | `VARCHAR(255)` | NULL | Obtida de `ultimoStatus.descricaoSituacao` |
| `dataUltimoStatus` | Data e hora do último status informado | `TIMESTAMP` | NULL | Não equivale necessariamente à data de aprovação ou publicação da lei |

### 1.6. Orgao

**Chave primária:** `idOrgao`

| Atributo | Descrição | Tipo de Dado | Restrições | Observações |
| --- | --- | --- | --- | --- |
| `idOrgao` | Código identificador do órgão | `INTEGER` | Chave primária, NOT NULL | Extraído da URI em `orgaos.json` |
| `sigla` | Sigla do órgão legislativo | `VARCHAR(50)` | NULL | Exemplo: `PLEN` |
| `nome` | Nome completo do órgão | `TEXT` | NOT NULL | Identificação institucional |
| `codTipoOrgao` | Código do tipo de órgão | `INTEGER` | NOT NULL | Classificação institucional |
| `tipoOrgao` | Descrição do tipo de órgão | `VARCHAR(100)` | NOT NULL | Indica a categoria institucional |

### 1.7. Evento

**Chave primária:** `idEvento`

| Atributo | Descrição | Tipo de Dado | Restrições | Observações |
| --- | --- | --- | --- | --- |
| `idEvento` | Código identificador do evento | `INTEGER` | Chave primária, NOT NULL | Obtido do campo `id` em `eventos-YYYY.json`. Corrige a identificação incorreta por `idOrgao` no DER anterior |
| `descricao` | Descrição ou assunto do evento | `TEXT` | NOT NULL | Informa o conteúdo do evento |
| `descricaoTipo` | Tipo do evento legislativo | `VARCHAR(100)` | NOT NULL | Exemplo: sessão deliberativa ou reunião |
| `situacao` | Situação do evento | `VARCHAR(50)` | NOT NULL | Exemplo: encerrado ou cancelado. Utilizado para selecionar eventos realizados |
| `dataHoraInicio` | Data e hora de início do evento | `TIMESTAMP` | NOT NULL | Utilizada na análise de assiduidade |
| `dataHoraFim` | Data e hora de encerramento do evento | `TIMESTAMP` | NULL, CHECK igual ou posterior a `dataHoraInicio` | Horário final informado pela fonte |

### 1.8. Teto_CEAP

**Classificação:** Tabela auxiliar.

**Chave primária composta:** (`siglaUF`, `vigenciaInicio`)

| Atributo | Descrição | Tipo de Dado | Restrições | Observações |
| --- | --- | --- | --- | --- |
| `siglaUF` | Sigla da unidade federativa | `VARCHAR(2)` | Parte da chave primária, NOT NULL, CHECK de 2 caracteres | Identifica a unidade federativa |
| `vigenciaInicio` | Data de início da vigência do teto | `DATE` | Parte da chave primária, NOT NULL | Permite identificar reajustes. O término da vigência pode ser derivado da próxima vigência da mesma UF |
| `valorMensal` | Valor mensal do teto parlamentar | `NUMERIC(10,2)` | NOT NULL, CHECK maior que zero | Expresso em reais |
| `origemValor` | Origem do valor do teto | `VARCHAR(100)` | NOT NULL | Diferencia valores publicados de valores derivados pelo grupo |

### 1.9. Periodo_Recesso

**Classificação:** Tabela auxiliar.

**Chave primária:** `dataInicio`

| Atributo | Descrição | Tipo de Dado | Restrições | Observações |
| --- | --- | --- | --- | --- |
| `dataInicio` | Data inicial do recesso | `DATE` | Chave primária, NOT NULL | Primeiro dia do intervalo, inclusive |
| `dataFim` | Data final do recesso | `DATE` | NOT NULL, CHECK maior ou igual a `dataInicio` | Último dia do intervalo, inclusive |
| `ano` | Ano de referência do recesso | `INTEGER` | NOT NULL | O período pode terminar no ano seguinte |

---

## 2. Entidades Fracas

### 2.1. Mandato

**Entidade proprietária:** `Deputado`

**Chave primária composta:** (`idDeputado`, `dataInicio`)

**Chave estrangeira:** `idDeputado`

| Atributo | Descrição | Tipo de Dado | Restrições | Observações |
| --- | --- | --- | --- | --- |
| `idDeputado` | Identificador do deputado proprietário | `INTEGER` | Parte da chave primária, chave estrangeira, NOT NULL, ON DELETE CASCADE, ON UPDATE CASCADE | Referencia `Deputado(idDeputado)` |
| `dataInicio` | Data e hora inicial do mandato | `TIMESTAMP` | Parte da chave primária, NOT NULL | Discriminador da entidade fraca. Obtido do registro de entrada em `deputadosHistorico.json` |
| `dataFim` | Data e hora final do mandato | `TIMESTAMP` | NULL, CHECK maior ou igual a `dataInicio` | Obtido do registro de saída correspondente. Ausência indica término ainda não conhecido |
| `siglaUF` | Unidade federativa representada | `VARCHAR(2)` | NOT NULL, CHECK de 2 caracteres | Utilizada na identificação do teto CEAP |

### 2.2. Filiacao_Partidaria

**Entidade proprietária:** `Deputado`

**Chave primária composta:** (`idDeputado`, `dataInicio`)

**Chaves estrangeiras:** `idDeputado`, `idPartido`

| Atributo | Descrição | Tipo de Dado | Restrições | Observações |
| --- | --- | --- | --- | --- |
| `idDeputado` | Identificador do deputado proprietário | `INTEGER` | Parte da chave primária, chave estrangeira, NOT NULL, ON DELETE CASCADE, ON UPDATE CASCADE | Referencia `Deputado(idDeputado)` |
| `dataInicio` | Data e hora de início da filiação | `TIMESTAMP` | Parte da chave primária, NOT NULL | Discriminador da entidade fraca. Obtido de `deputadosHistorico.json` |
| `dataFim` | Data e hora de encerramento da filiação | `TIMESTAMP` | NULL, CHECK maior que `dataInicio` | Derivada do início da próxima filiação. Considera o fim do intervalo exclusivo |
| `siglaPartidoEpoca` | Sigla do partido no período | `VARCHAR(20)` | NOT NULL | Preserva a identificação histórica do partido na época da despesa |
| `idPartido` | Identificador do partido relacionado | `INTEGER` | Chave estrangeira, NOT NULL, ON DELETE RESTRICT, ON UPDATE CASCADE | Referencia `Partido(idPartido)` |

---

## 3. Entidades Associativas

### 3.1. Presenca_Evento

**Chave primária composta:** (`idEvento`, `idDeputado`)

**Chaves estrangeiras:** `idEvento`, `idDeputado`

| Atributo | Descrição | Tipo de Dado | Restrições | Observações |
| --- | --- | --- | --- | --- |
| `idEvento` | Identificador do evento | `INTEGER` | Parte da chave primária, chave estrangeira, NOT NULL, ON DELETE CASCADE, ON UPDATE CASCADE | Referencia `Evento(idEvento)` |
| `idDeputado` | Identificador do deputado presente | `INTEGER` | Parte da chave primária, chave estrangeira, NOT NULL, ON DELETE CASCADE, ON UPDATE CASCADE | Referencia `Deputado(idDeputado)`. Registra presença em eventos, não participação em votações nominais |

### 3.2. Membro_Orgao

**Chave primária composta:** (`idOrgao`, `idDeputado`, `cargo`, `dataInicio`)

**Chaves estrangeiras:** `idOrgao`, `idDeputado`

| Atributo | Descrição | Tipo de Dado | Restrições | Observações |
| --- | --- | --- | --- | --- |
| `idOrgao` | Identificador do órgão | `INTEGER` | Parte da chave primária, chave estrangeira, NOT NULL, ON DELETE CASCADE, ON UPDATE CASCADE | Referencia `Orgao(idOrgao)` |
| `idDeputado` | Identificador do deputado | `INTEGER` | Parte da chave primária, chave estrangeira, NOT NULL, ON DELETE CASCADE, ON UPDATE CASCADE | Referencia `Deputado(idDeputado)` |
| `cargo` | Cargo ocupado pelo deputado | `VARCHAR(100)` | Parte da chave primária, NOT NULL | Exemplo: titular, suplente ou presidente |
| `dataInicio` | Data de início da participação no órgão | `DATE` | Parte da chave primária, NOT NULL | Identifica o começo do vínculo |
| `dataFim` | Data de término da participação | `DATE` | NULL | Ausência indica término não informado. A ordem cronológica deve ser validada durante a carga |

### 3.3. Evento_Orgao

**Chave primária composta:** (`idEvento`, `idOrgao`)

**Chaves estrangeiras:** `idEvento`, `idOrgao`

| Atributo | Descrição | Tipo de Dado | Restrições | Observações |
| --- | --- | --- | --- | --- |
| `idEvento` | Identificador do evento | `INTEGER` | Parte da chave primária, chave estrangeira, NOT NULL, ON DELETE CASCADE, ON UPDATE CASCADE | Referencia `Evento(idEvento)` |
| `idOrgao` | Identificador do órgão promotor | `INTEGER` | Parte da chave primária, chave estrangeira, NOT NULL, ON DELETE CASCADE, ON UPDATE CASCADE | Referencia `Orgao(idOrgao)` |

### 3.4. Autoria

**Chave primária composta:** (`idProposicao`, `ordemAssinatura`)

**Chaves estrangeiras:** `idProposicao`, `idDeputado`

| Atributo | Descrição | Tipo de Dado | Restrições | Observações |
| --- | --- | --- | --- | --- |
| `idProposicao` | Identificador da proposição | `INTEGER` | Parte da chave primária, chave estrangeira, NOT NULL, ON DELETE CASCADE, ON UPDATE CASCADE | Referencia `Proposicao(idProposicao)` |
| `ordemAssinatura` | Ordem de assinatura do autor | `INTEGER` | Parte da chave primária, NOT NULL, CHECK maior que zero | Diferencia os registros de autoria |
| `idDeputado` | Identificador do deputado autor | `INTEGER` | Chave estrangeira, NOT NULL, ON DELETE CASCADE, ON UPDATE CASCADE | Referencia `Deputado(idDeputado)`. Não compõe a chave primária, pois pode se repetir na mesma proposição |
| `proponente` | Indica se o autor é proponente | `BOOLEAN` | NOT NULL, DEFAULT FALSE | Obtido da normalização de `0` e `1` |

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
| `Presenca_Evento` | Associa deputados aos eventos em que estiveram presentes | Não permite duplicação do par evento/deputado | Utilizado no cálculo de assiduidade, não de participação em votações |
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

### 4.5. Integridade referencial

| Tabela | Chave estrangeira | Tabela referenciada | ON DELETE | ON UPDATE |
| --- | --- | --- | --- | --- |
| `Despesa` | `idDeputado` | `Deputado(idDeputado)` | SET NULL | CASCADE |
| `Despesa` | `cnpjCPF` | `Fornecedor(cnpjCPF)` | SET NULL | CASCADE |
| `Mandato` | `idDeputado` | `Deputado(idDeputado)` | CASCADE | CASCADE |
| `Filiacao_Partidaria` | `idDeputado` | `Deputado(idDeputado)` | CASCADE | CASCADE |
| `Filiacao_Partidaria` | `idPartido` | `Partido(idPartido)` | RESTRICT | CASCADE |
| `Presenca_Evento` | `idEvento` | `Evento(idEvento)` | CASCADE | CASCADE |
| `Presenca_Evento` | `idDeputado` | `Deputado(idDeputado)` | CASCADE | CASCADE |
| `Membro_Orgao` | `idOrgao` | `Orgao(idOrgao)` | CASCADE | CASCADE |
| `Membro_Orgao` | `idDeputado` | `Deputado(idDeputado)` | CASCADE | CASCADE |
| `Evento_Orgao` | `idEvento` | `Evento(idEvento)` | CASCADE | CASCADE |
| `Evento_Orgao` | `idOrgao` | `Orgao(idOrgao)` | CASCADE | CASCADE |
| `Autoria` | `idProposicao` | `Proposicao(idProposicao)` | CASCADE | CASCADE |
| `Autoria` | `idDeputado` | `Deputado(idDeputado)` | CASCADE | CASCADE |

---

## 5. Atributos Derivados

| Atributo | Descrição | Tipo de Dado | Restrições | Observações |
| --- | --- | --- | --- | --- |
| `totalGasto` | Total de gastos de um deputado em determinado período | `NUMERIC` | Calculado por soma | Soma de `Despesa.valorLiquido` |
| `percentualCotaUtilizada` | Percentual do teto CEAP consumido | `NUMERIC` | Teto aplicável maior que zero | `(totalGastoMensal / tetoMensalAplicavel) * 100` |
| `quantidadePresencas` | Quantidade de eventos distintos com presença registrada | `BIGINT` | Valor não negativo | Calculado utilizando `Presenca_Evento` |
| `quantidadeEventosElegiveis` | Quantidade de eventos considerados para presença esperada | `BIGINT` | Valor não negativo | Considera mandato, vínculo com órgãos e eventos realizados |
| `indicePresenca` | Percentual de presença do deputado | `NUMERIC` | Indefinido quando não houver eventos elegíveis | `(quantidadePresencas::NUMERIC / quantidadeEventosElegiveis) * 100` |
| `emRecesso` | Indica se a despesa foi emitida durante recesso legislativo | `BOOLEAN` | Pode ser indeterminado quando não houver data de emissão | Comparação com `Periodo_Recesso` |
| `quantidadePLsConvertidos` | Quantidade de projetos de lei transformados em norma jurídica | `BIGINT` | Valor não negativo | Contagem distinta de proposições com `siglaTipo = 'PL'` e `idSituacao = 1140` |
| `custoMedioPorPL` | Custo médio em cota parlamentar por projeto de lei convertido | `NUMERIC` | Indefinido quando não houver PL convertido | `totalGasto / quantidadePLsConvertidos` |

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
- Tratar referências a deputados, órgãos, eventos e proposições inexistentes.
- Excluir da tabela `Autoria` os registros referentes a autores institucionais.
- Preservar os valores negativos presentes nas despesas.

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

---

## 7. Restrições Gerais

- Todos os componentes das chaves primárias devem ser obrigatórios e garantir a identificação única dos registros.
- As chaves estrangeiras devem referenciar registros existentes nas tabelas relacionadas.
- As referências opcionais de `Despesa` admitem valores nulos.
- CPF e CNPJ devem ser armazenados sem pontuação, preservando os zeros iniciais.
- CPF deve possuir exatamente 11 dígitos quando informado.
- CNPJ deve possuir exatamente 14 dígitos.
- O CPF de `Deputado` possui restrição `UNIQUE`, permitindo múltiplos valores nulos.
- Valores monetários devem ser armazenados com precisão decimal.
- Valores negativos em `valorLiquido` devem ser preservados.
- O atributo `valorGlosa` possui valor padrão igual a `0.00`.
- O atributo `parcela` possui valor padrão igual a `0`.
- O atributo `proponente` possui valor padrão igual a `FALSE`.
- Os valores padrão são aplicados quando o atributo é omitido na inserção, não substituindo automaticamente valores nulos informados.
- O atributo `mes` deve possuir valores entre 1 e 12.
- As siglas das unidades federativas em `Mandato` e `Teto_CEAP` devem possuir exatamente 2 caracteres.
- O atributo `valorMensal` deve ser maior que zero.
- A ordem de assinatura em `Autoria` deve ser maior que zero.
- A data final de `Evento`, `Mandato` e `Periodo_Recesso` deve ser igual ou posterior à data inicial correspondente, conforme as restrições do esquema.
- A data final de `Filiacao_Partidaria` deve ser posterior à data inicial, quando informada.
- A ordem cronológica de `Membro_Orgao` deve ser validada durante a importação.
- Os períodos de filiação partidária de um mesmo deputado não devem apresentar sobreposição indevida, devendo ser validados durante a importação.
- As associações de `Despesa` com `Mandato`, `Filiacao_Partidaria`, `Teto_CEAP` e `Periodo_Recesso` são realizadas por consultas, sem chaves estrangeiras diretas para essas ligações.
- A participação total de `Fornecedor` em `Recebe` e de `Evento` em `Evento_Orgao` deve ser validada durante a importação.
- Os atributos derivados são calculados por meio de consultas e não precisam ser armazenados como colunas das tabelas.

### 7.1. Ações de integridade referencial

| Ação | Descrição |
| --- | --- |
| `ON DELETE SET NULL` | Define a chave estrangeira como nula quando o registro referenciado é excluído |
| `ON DELETE CASCADE` | Exclui os registros dependentes quando o registro referenciado é excluído |
| `ON DELETE RESTRICT` | Impede a exclusão de um registro enquanto existirem registros que o referenciam |
| `ON UPDATE CASCADE` | Atualiza as chaves estrangeiras quando o identificador referenciado é alterado |

### 7.2. Restrições CHECK implementadas

| Tabela | Restrição | Expressão SQL |
| --- | --- | --- |
| `Deputado` | `chk_deputado_cpf_length` | `cpf IS NULL OR char_length(cpf) = 11` |
| `Deputado` | `chk_deputado_cpf_digitos` | `cpf IS NULL OR cpf ~ '^[0-9]+$'` |
| `Fornecedor` | `chk_fornecedor_doc_length` | `char_length(cnpjCPF) IN (11, 14)` |
| `Fornecedor` | `chk_fornecedor_doc_digitos` | `cnpjCPF ~ '^[0-9]+$'` |
| `Evento` | `chk_evento_datas` | `dataHoraFim IS NULL OR dataHoraFim >= dataHoraInicio` |
| `Teto_CEAP` | `chk_teto_uf_length` | `char_length(siglaUF) = 2` |
| `Teto_CEAP` | `chk_teto_valor` | `valorMensal > 0` |
| `Periodo_Recesso` | `chk_recesso_datas` | `dataFim >= dataInicio` |
| `Despesa` | `chk_despesa_mes` | `mes BETWEEN 1 AND 12` |
| `Mandato` | `chk_mandato_uf_length` | `char_length(siglaUF) = 2` |
| `Mandato` | `chk_mandato_datas` | `dataFim IS NULL OR dataFim >= dataInicio` |
| `Filiacao_Partidaria` | `chk_filiacao_datas` | `dataFim IS NULL OR dataFim > dataInicio` |
| `Autoria` | `chk_autoria_ordem` | `ordemAssinatura > 0` |

---

## 8. Avaliação das Dependências Funcionais

| Tabela | Dependência funcional a verificar | Possível solução |
| --- | --- | --- |
| `Proposicao` | `idSituacao → descricaoSituacao` | Criar a tabela `Situacao_Proposicao` |
| `Despesa` | `numeroSubCota → descricao` | Criar a tabela `Subcota` |
| `Orgao` | `codTipoOrgao → tipoOrgao` | Criar a tabela `Tipo_Orgao` |

A criação das tabelas de referência deverá ocorrer caso as dependências funcionais sejam confirmadas nos dados reais, visando eliminar dependências transitivas e atender à terceira forma normal.

O esquema SQL atual mantém as 15 tabelas originais, sem a implementação dessas possíveis tabelas de referência.
