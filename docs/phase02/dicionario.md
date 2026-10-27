# Dicionário Conceitual de Dados

## 1. Entidades Fortes

### 1.1. Deputado

Chave primária: `idDeputado`

| Atributo     | Descrição                        | Tipo de Dado | Restrições                       | Observações                                                        |
| ------------ | -------------------------------- | ------------ | -------------------------------- | ------------------------------------------------------------------ |
| `idDeputado` | Código identificador do deputado | Inteiro      | Chave primária, único e não nulo | Obtido da URI em `deputados.json`                                  |
| `nome`       | Nome parlamentar do deputado     | Texto        | Pode ser nulo conforme a fonte   | Utilizado para identificação e exibição                            |
| `nomeCivil`  | Nome civil completo do deputado  | Texto        | Pode ser nulo                    | Obtido de `deputados.json`                                         |
| `cpf`        | CPF do deputado                  | Texto        | Até 11 dígitos, pode ser nulo    | Usado para associar despesas ao deputado; preservar zeros iniciais |

### 1.2. Partido

Chave primária: `idPartido`

| Atributo       | Descrição                       | Tipo de Dado | Restrições                       | Observações                                   |
| -------------- | ------------------------------- | ------------ | -------------------------------- | --------------------------------------------- |
| `idPartido`    | Código identificador do partido | Inteiro      | Chave primária, único e não nulo | Extraído de `uriPartido`                      |
| `siglaPartido` | Sigla do partido político       | Texto        | Pode ser nulo conforme a fonte   | Não é chave primária, pois siglas podem mudar |

### 1.3. Fornecedor
Chave primária: `cnpjCPF`

| Atributo         | Descrição                          | Tipo de Dado | Restrições                                        | Observações                                                    |
| ---------------- | ---------------------------------- | ------------ | ------------------------------------------------- | -------------------------------------------------------------- |
| `cnpjCPF`        | CPF ou CNPJ do fornecedor          | Texto        | Chave primária, único, não nulo, 11 ou 14 dígitos | Deve ser armazenado sem pontuação e preservando zeros iniciais |
| `nomeFornecedor` | Nome ou razão social do fornecedor | Texto        | Pode ser nulo conforme a fonte                    | Obtido do campo `fornecedor` nas despesas                      |

### 1.4. Despesa
Chave primária: `idDespesa`

| Atributo          | Descrição                          | Tipo de Dado | Restrições                                     | Observações                                       |
| ----------------- | ---------------------------------- | ------------ | ---------------------------------------------- | ------------------------------------------------- |
| `idDespesa`       | Código interno da despesa          | Inteiro      | Chave primária, único e não nulo               | Identificador substituto gerado durante a carga   |
| `idDocumento`     | Código do documento da despesa     | Inteiro      | Pode ser nulo e repetido                       | Não serve como chave primária                     |
| `numeroDocumento` | Número da nota ou comprovante      | Texto        | Pode ser nulo                                  | Obtido do campo `numero`                          |
| `tipoDocumento`   | Código do tipo de documento        | Texto        | Conforme valores da fonte                      | Identifica o tipo de comprovante                  |
| `dataEmissao`     | Data de emissão do documento       | Data/Hora    | Pode ser nulo                                  | Utilizada na análise de despesas durante recessos |
| `mes`             | Mês de competência da despesa      | Inteiro      | Valores de 1 a 12                              | Independente do mês de emissão                    |
| `ano`             | Ano de competência da despesa      | Inteiro      | Ano informado na fonte                         | Utilizado no agrupamento temporal                 |
| `numeroSubCota`   | Código da categoria da despesa     | Inteiro      | Conforme valores da fonte                      | Identifica a categoria do gasto                   |
| `descricao`       | Descrição da categoria da despesa  | Texto        | Pode ser nulo conforme a fonte                 | Classificação do gasto                            |
| `valorDocumento`  | Valor bruto do documento           | Decimal      | Pode conter valores negativos conforme a fonte | Valor monetário em reais                          |
| `valorGlosa`      | Valor glosado da despesa           | Decimal      | Conforme valores da fonte                      | Valor informado como glosado                      |
| `valorLiquido`    | Valor líquido da despesa           | Decimal      | Pode conter valores negativos                  | Utilizado nos cálculos de gastos                  |
| `parcela`         | Número da parcela                  | Inteiro      | Conforme valores da fonte                      | Identificação da parcela informada                |
| `urlDocumento`    | Endereço eletrônico do comprovante | Texto/URL    | Pode ser nulo                                  | Permite consultar o documento original            |

Referências relacionais:

| Atributo     | Descrição                                     | Tipo de Dado | Restrições                       | Observações                                       |
| ------------ | --------------------------------------------- | ------------ | -------------------------------- | ------------------------------------------------- |
| `idDeputado` | Identificador do deputado associado à despesa | Inteiro      | Chave estrangeira, pode ser nula | Referencia `Deputado`; vínculo realizado pelo CPF |
| `cnpjCPF`    | Identificador do fornecedor associado         | Texto        | Chave estrangeira, pode ser nula | Referencia `Fornecedor`                           |
### 1.5. Proposicao
Chave primária: `idProposicao`

| Atributo            | Descrição                           | Tipo de Dado | Restrições                       | Observações                                                           |
| ------------------- | ----------------------------------- | ------------ | -------------------------------- | --------------------------------------------------------------------- |
| `idProposicao`      | Código identificador da proposição  | Inteiro      | Chave primária, único e não nulo | Obtido de `proposicoes-YYYY.json`                                     |
| `siglaTipo`         | Sigla do tipo da proposição         | Texto        | Conforme valores da fonte        | `PL` identifica projetos de lei                                       |
| `numero`            | Número da proposição                | Inteiro      | Conforme valores da fonte        | Numeração legislativa                                                 |
| `ano`               | Ano da proposição                   | Inteiro      | Conforme valores da fonte        | Ano de identificação                                                  |
| `ementa`            | Resumo do conteúdo da proposição    | Texto        | Pode ser nulo                    | Descreve o objetivo da proposta                                       |
| `dataApresentacao`  | Data de apresentação da proposição  | Data/Hora    | Pode ser nula conforme a fonte   | Registro de apresentação                                              |
| `idSituacao`        | Código da situação mais recente     | Inteiro      | Pode ser nulo                    | `1140` é utilizado para identificar transformação em norma jurídica   |
| `descricaoSituacao` | Descrição da situação da proposição | Texto        | Pode ser nulo                    | Situação registrada no último status                                  |
| `dataUltimoStatus`  | Data do último status informado     | Data/Hora    | Pode ser nula                    | Não equivale necessariamente à data da aprovação ou publicação da lei |

### 1.6. Orgao
Chave primária: `idOrgao`

| Atributo       | Descrição                     | Tipo de Dado | Restrições                       | Observações                      |
| -------------- | ----------------------------- | ------------ | -------------------------------- | -------------------------------- |
| `idOrgao`      | Código identificador do órgão | Inteiro      | Chave primária, único e não nulo | Extraído da URI em `orgaos.json` |
| `sigla`        | Sigla do órgão legislativo    | Texto        | Pode ser nulo conforme a fonte   | Exemplo: `PLEN`                  |
| `nome`         | Nome completo do órgão        | Texto        | Pode ser nulo conforme a fonte   | Identificação institucional      |
| `codTipoOrgao` | Código do tipo de órgão       | Inteiro      | Conforme valores da fonte        | Classificação institucional      |
| `tipoOrgao`    | Descrição do tipo de órgão    | Texto        | Pode ser nulo conforme a fonte   | Indica a categoria institucional |

### 1.7. Evento
Chave primária: `idEvento`

| Atributo         | Descrição                             | Tipo de Dado | Restrições                        | Observações                             |
| ---------------- | ------------------------------------- | ------------ | --------------------------------- | --------------------------------------- |
| `idEvento`       | Código identificador do evento        | Inteiro      | Chave primária, único e não nulo  | Obtido de `eventos-YYYY.json`           |
| `descricao`      | Descrição ou assunto do evento        | Texto        | Pode ser nulo                     | Informa o conteúdo do evento            |
| `descricaoTipo`  | Tipo do evento legislativo            | Texto        | Conforme valores da fonte         | Exemplo: sessão deliberativa ou reunião |
| `situacao`       | Situação do evento                    | Texto        | Conforme valores da fonte         | Exemplo: encerrado ou cancelado         |
| `dataHoraInicio` | Data e hora de início do evento       | Data/Hora    | Conforme disponibilidade da fonte | Utilizada na análise de assiduidade     |
| `dataHoraFim`    | Data e hora de encerramento do evento | Data/Hora    | Pode ser nula                     | Horário final informado                 |

### 1.8. Teto_CEAP
Chave primária composta: (`siglaUF`, `vigenciaInicio`)

| Atributo         | Descrição                          | Tipo de Dado | Restrições                                      | Observações                                             |
| ---------------- | ---------------------------------- | ------------ | ----------------------------------------------- | ------------------------------------------------------- |
| `siglaUF`        | Sigla da unidade federativa        | Texto        | Parte da chave primária, 2 caracteres, não nulo | Identifica o estado                                     |
| `vigenciaInicio` | Data de início da vigência do teto | Data         | Parte da chave primária, não nula               | Permite identificar reajustes                           |
| `valorMensal`    | Valor mensal do teto parlamentar   | Decimal      | Valor positivo                                  | Expresso em reais                                       |
| `origemValor`    | Origem do valor do teto            | Texto        | Conforme valores da fonte                       | Diferencia valor publicado de valor derivado pelo grupo |

### 1.9. Periodo_Recesso
Chave primária: `dataInicio`

| Atributo     | Descrição                    | Tipo de Dado | Restrições                             | Observações                             |
| ------------ | ---------------------------- | ------------ | -------------------------------------- | --------------------------------------- |
| `dataInicio` | Data inicial do recesso      | Data         | Chave primária, única e não nula       | Primeiro dia do intervalo               |
| `dataFim`    | Data final do recesso        | Data         | Deve ser maior ou igual à data inicial | Último dia do intervalo, inclusive      |
| `ano`        | Ano de referência do recesso | Inteiro      | Conforme valores da fonte              | O período pode terminar no ano seguinte |

## 2. Entidades Fracas

### 2.1. Mandato
Entidade proprietária: `Deputado`

Chave primária composta: (`idDeputado`, `dataInicio`)

| Atributo     | Descrição                              | Tipo de Dado | Restrições                                            | Observações                                       |
| ------------ | -------------------------------------- | ------------ | ----------------------------------------------------- | ------------------------------------------------- |
| `idDeputado` | Identificador do deputado proprietário | Inteiro      | Parte da chave primária e chave estrangeira, não nulo | Referencia `Deputado`                             |
| `dataInicio` | Data e hora inicial do mandato         | Data/Hora    | Discriminador, não nulo                               | Diferencia mandatos do mesmo deputado             |
| `dataFim`    | Data e hora final do mandato           | Data/Hora    | Pode ser nula                                         | Ausência indica término ainda não conhecido       |
| `siglaUF`    | Unidade federativa representada        | Texto        | 2 caracteres, conforme a fonte                        | Utilizada na identificação do teto CEAP aplicável |

### 2.2. Filiacao_Partidaria

Entidade proprietária: `Deputado`

Chave primária composta: (`idDeputado`, `dataInicio`)

| Atributo            | Descrição                               | Tipo de Dado | Restrições                                            | Observações                                      |
| ------------------- | --------------------------------------- | ------------ | ----------------------------------------------------- | ------------------------------------------------ |
| `idDeputado`        | Identificador do deputado proprietário  | Inteiro      | Parte da chave primária e chave estrangeira, não nulo | Referencia `Deputado`                            |
| `dataInicio`        | Data e hora de início da filiação       | Data/Hora    | Discriminador, não nulo                               | Identifica a filiação dentro do histórico        |
| `dataFim`           | Data e hora de encerramento da filiação | Data/Hora    | Derivado, pode ser nulo                               | Calculado a partir do início da próxima filiação |
| `siglaPartidoEpoca` | Sigla do partido no período             | Texto        | Conforme valores da fonte                             | Preserva a identificação histórica               |
| `idPartido`         | Identificador do partido relacionado    | Inteiro      | Chave estrangeira obrigatória                         | Referencia `Partido` no modelo relacional        |

## 3. Entidades Associativas

### 3.1. Presenca_Evento


Chave primária composta: (`idEvento`, `idDeputado`)

| Atributo     | Descrição                          | Tipo de Dado | Restrições                                            | Observações           |
| ------------ | ---------------------------------- | ------------ | ----------------------------------------------------- | --------------------- |
| `idEvento`   | Identificador do evento            | Inteiro      | Parte da chave primária e chave estrangeira, não nulo | Referencia `Evento`   |
| `idDeputado` | Identificador do deputado presente | Inteiro      | Parte da chave primária e chave estrangeira, não nulo | Referencia `Deputado` |

### 3.2. Membro_Orgao

Chave primária composta: (`idOrgao`, `idDeputado`, `cargo`, `dataInicio`)

| Atributo     | Descrição                               | Tipo de Dado | Restrições                                            | Observações                              |
| ------------ | --------------------------------------- | ------------ | ----------------------------------------------------- | ---------------------------------------- |
| `idOrgao`    | Identificador do órgão                  | Inteiro      | Parte da chave primária e chave estrangeira, não nulo | Referencia `Orgao`                       |
| `idDeputado` | Identificador do deputado               | Inteiro      | Parte da chave primária e chave estrangeira, não nulo | Referencia `Deputado`                    |
| `cargo`      | Cargo ocupado pelo deputado             | Texto        | Parte da chave primária, não nulo                     | Exemplo: titular, suplente ou presidente |
| `dataInicio` | Data de início da participação no órgão | Data         | Parte da chave primária, não nula                     | Identifica o começo do vínculo           |
| `dataFim`    | Data de término da participação         | Data         | Pode ser nula                                         | Ausência indica término não informado    |

### 3.3. Evento_Orgao

Chave primária composta: (`idEvento`, `idOrgao`)

| Atributo   | Descrição                       | Tipo de Dado | Restrições                                            | Observações         |
| ---------- | ------------------------------- | ------------ | ----------------------------------------------------- | ------------------- |
| `idEvento` | Identificador do evento         | Inteiro      | Parte da chave primária e chave estrangeira, não nulo | Referencia `Evento` |
| `idOrgao`  | Identificador do órgão promotor | Inteiro      | Parte da chave primária e chave estrangeira, não nulo | Referencia `Orgao`  |

### 3.4. Autoria

Chave primária composta: (`idProposicao`, `ordemAssinatura`)

| Atributo          | Descrição                       | Tipo de Dado | Restrições                                            | Observações                                        |
| ----------------- | ------------------------------- | ------------ | ----------------------------------------------------- | -------------------------------------------------- |
| `idProposicao`    | Identificador da proposição     | Inteiro      | Parte da chave primária e chave estrangeira, não nulo | Referencia `Proposicao`                            |
| `ordemAssinatura` | Ordem de assinatura do autor    | Inteiro      | Parte da chave primária, positivo e não nulo          | Diferencia os registros de autoria                 |
| `idDeputado`      | Identificador do deputado autor | Inteiro      | Chave estrangeira obrigatória                         | Referencia `Deputado`; não compõe a chave primária |
| `proponente`      | Indica se o autor é proponente  | Booleano     | Valores verdadeiro ou falso                           | Obtido da normalização de `0` e `1`                |

## 4. Dicionário dos Relacionamentos

| Entidade A            | Relacionamento                          | Entidade B            | Cardinalidade | Participação (A / B) |
| --------------------- | --------------------------------------- | --------------------- | ------------- | -------------------- |
| `Deputado`            | realiza                                 | `Despesa`             | 1:N           | Parcial / Parcial    |
| `Fornecedor`          | recebe                                  | `Despesa`             | 1:N           | Total / Parcial      |
| `Deputado`            | exerce                                  | `Mandato`             | 1:N           | Parcial / Total      |
| `Deputado`            | possui                                  | `Filiacao_Partidaria` | 1:N           | Parcial / Total      |
| `Filiacao_Partidaria` | refere-se a                             | `Partido`             | N:1           | Total / Parcial      |
| `Deputado`            | participa por meio de `Presenca_Evento` | `Evento`              | N:N           | Parcial / Parcial    |
| `Deputado`            | integra por meio de `Membro_Orgao`      | `Orgao`               | N:N           | Parcial / Parcial    |
| `Evento`              | vincula-se por meio de `Evento_Orgao`   | `Orgao`               | N:N           | Total / Parcial      |
| `Proposicao`          | possui autoria por meio de `Autoria`    | `Deputado`            | N:N           | Parcial / Parcial    |

### 4.1. Descrição dos relacionamentos

| Relacionamento                     | Descrição                                                   | Restrições                                           | Observações                                                         |
| ---------------------------------- | ----------------------------------------------------------- | ---------------------------------------------------- | ------------------------------------------------------------------- |
| `Deputado` — `Despesa`             | Deputado realiza despesas parlamentares                     | Uma despesa pode não possuir deputado identificado   | Associação por CPF                                                  |
| `Fornecedor` — `Despesa`           | Fornecedor recebe pagamentos registrados em despesas        | Uma despesa pode não possuir fornecedor identificado | Associação pelo CPF/CNPJ normalizado                                |
| `Deputado` — `Mandato`             | Deputado exerce mandatos em períodos determinados           | Todo mandato pertence a um deputado                  | Relacionamento identificador                                        |
| `Deputado` — `Filiacao_Partidaria` | Deputado possui histórico de filiação partidária            | Toda filiação pertence a um deputado                 | Relacionamento identificador                                        |
| `Filiacao_Partidaria` — `Partido`  | Filiação está vinculada a determinado partido               | Toda filiação válida deve possuir partido            | Permite recuperar o partido histórico                               |
| `Presenca_Evento`                  | Associa deputados aos eventos nos quais estiveram presentes | Não permitir duplicação do par deputado/evento       | Utilizado no cálculo de assiduidade                                 |
| `Membro_Orgao`                     | Associa deputados aos órgãos legislativos                   | Identificação considera cargo e início do vínculo    | Permite vínculos em períodos diferentes                             |
| `Evento_Orgao`                     | Associa eventos aos órgãos promotores                       | Todo evento possui órgão no modelo informado         | Um evento pode ter múltiplos órgãos                                 |
| `Autoria`                          | Associa deputados às proposições de sua autoria             | Identificada pela proposição e ordem da assinatura   | Um deputado pode aparecer mais de uma vez em determinada proposição |

### 4.2. Relacionamentos temporais

| Entidade A | Entidade B            | Critério de associação                                       | Finalidade                                    |
| ---------- | --------------------- | ------------------------------------------------------------ | --------------------------------------------- |
| `Despesa`  | `Mandato`             | Período de exercício do mandato na data da despesa           | Identificar o mandato correspondente ao gasto |
| `Despesa`  | `Teto_CEAP`           | UF do mandato e vigência do teto                             | Calcular o percentual de utilização da cota   |
| `Despesa`  | `Periodo_Recesso`     | Data de emissão dentro do intervalo de recesso               | Identificar despesas em períodos de recesso   |
| `Despesa`  | `Filiacao_Partidaria` | Partido ao qual o deputado estava filiado na data da despesa | Analisar despesas por partido político        |

## 5. Atributos Derivados

| Atributo                     | Descrição                                                     | Tipo de Dado | Restrições                                 | Observações                                                |
| ---------------------------- | ------------------------------------------------------------- | ------------ | ------------------------------------------ | ---------------------------------------------------------- |
| `totalGasto`                 | Total de gastos de um deputado em determinado período         | Decimal      | Calculado por soma                         | Soma de `valorLiquido`                                     |
| `percentualCotaUtilizada`    | Percentual do teto CEAP consumido                             | Decimal      | Teto aplicável deve ser positivo           | `(totalGastoMensal / tetoMensalAplicavel) × 100`           |
| `quantidadePresencas`        | Quantidade de eventos distintos com presença registrada       | Inteiro      | Valor não negativo                         | Calculado com `Presenca_Evento`                            |
| `quantidadeEventosElegiveis` | Quantidade de eventos considerados para presença esperada     | Inteiro      | Valor não negativo                         | Considera mandato, vínculo com órgãos e eventos realizados |
| `indicePresenca`             | Percentual de presença do deputado                            | Decimal      | Indefinido se não houver eventos elegíveis | `(quantidadePresencas / quantidadeEventosElegiveis) × 100` |
| `emRecesso`                  | Indica se a despesa foi emitida durante recesso legislativo   | Booleano     | Pode ser indeterminado                     | Comparação com `Periodo_Recesso`                           |
| `quantidadePLsConvertidos`   | Quantidade de projetos de lei transformados em norma jurídica | Inteiro      | Valor não negativo                         | Contagem distinta de PLs com `idSituacao = 1140`           |
| `custoMedioPorPL`            | Custo médio em cota parlamentar por PL convertido             | Decimal      | Indefinido se não houver PL convertido     | `totalGasto / quantidadePLsConvertidos`                    |


