
# Dicionário de Dados — Grupo 5

**Projeto:** Me diga aí, meu Parlamentar?!  
**Subtema:** Auditoria da Cota Parlamentar (CEAP) vs. Produção dos Deputados  
**Disciplina:** Fundamentos de Banco de Dados  
**Etapa:** 2ª VA — Entregável 01  
**Fonte:** Dados Abertos da Câmara dos Deputados (2023–2026).

---
### 1.2. Convenções

- **PK:** chave primária.
- **FK:** chave estrangeira.
- **NOT NULL:** atributo obrigatório.
- **NULL:** atributo que admite ausência de informação.
- **UNIQUE:** restrição de unicidade.
- **CHECK:** restrição de validação de valores.
- **Chave composta:** identificador formado por dois ou mais atributos.
- **Atributo derivado:** informação calculada a partir de outros dados.

Os atributos armazenados são simples e monovalorados. Os documentos CPF e CNPJ são armazenados como texto, preservando os zeros iniciais.

---

## 2. Entidades Fortes

### 2.1. Deputado

**Descrição:** Armazena as informações de identificação dos deputados federais.

**Chave primária:** `idDeputado`

| Atributo | Descrição | Tipo de Dado | Restrições | Observações |
| --- | --- | --- | --- | --- |
| `idDeputado` | Código identificador do deputado | INTEGER | PK, NOT NULL, UNIQUE | Obtido da URI em `deputados.json` |
| `nome` | Nome parlamentar do deputado | TEXT | NULL | Utilizado para identificação e exibição |
| `nomeCivil` | Nome civil completo do deputado | TEXT | NULL | Obtido de `deputados.json` |
| `cpf` | CPF do deputado | VARCHAR(11) | NULL; exatamente 11 dígitos quando preenchido | Utilizado para associar despesas ao deputado. Preservar zeros iniciais |

**Observações:**

- O CPF deve ser armazenado sem pontuação.
- A restrição de unicidade do CPF deve ser aplicada após a validação dos registros disponíveis.
- O partido e a UF do deputado não são armazenados diretamente nesta tabela, pois podem mudar ao longo do tempo.
- Essas informações são recuperadas por meio das tabelas `Filiacao_Partidaria` e `Mandato`.

---

### 2.2. Partido

**Descrição:** Representa os partidos políticos aos quais os deputados podem estar filiados.

**Chave primária:** `idPartido`

| Atributo | Descrição | Tipo de Dado | Restrições | Observações |
| --- | --- | --- | --- | --- |
| `idPartido` | Código identificador do partido | INTEGER | PK, NOT NULL, UNIQUE | Extraído de `uriPartido`, em `deputadosHistorico.json` |
| `siglaPartido` | Sigla do partido político | TEXT | NULL | Não é utilizada como chave, pois pode sofrer alterações |

**Observações:**

- O identificador numérico permite distinguir os partidos independentemente de mudanças de sigla.
- A sigla histórica do partido é preservada na tabela `Filiacao_Partidaria`.
- Não devem ser gerados identificadores fictícios quando a URI do partido estiver ausente.

---

### 2.3. Fornecedor

**Descrição:** Armazena informações dos fornecedores que recebem pagamentos relacionados às despesas parlamentares.

**Chave primária:** `cnpjCPF`

| Atributo | Descrição | Tipo de Dado | Restrições | Observações |
| --- | --- | --- | --- | --- |
| `cnpjCPF` | CPF ou CNPJ do fornecedor | VARCHAR(14) | PK, NOT NULL, UNIQUE; 11 ou 14 dígitos | Armazenado sem pontuação, preservando zeros iniciais |
| `nomeFornecedor` | Nome ou razão social do fornecedor | TEXT | NULL | Obtido do campo `fornecedor` nos arquivos de despesas |

**Observações:**

- O documento identifica o fornecedor, independentemente de variações no nome.
- O CPF deve possuir 11 dígitos e o CNPJ deve possuir 14 dígitos.
- Documentos ausentes ou inválidos não devem gerar fornecedores fictícios.
- Na análise de fornecedores empresariais, devem ser considerados apenas os documentos identificados como CNPJs válidos.
- Os fornecedores são cadastrados a partir dos registros de despesas, possuindo participação total no relacionamento `Recebe`.

---

### 2.4. Despesa

**Descrição:** Registra os lançamentos referentes à Cota para o Exercício da Atividade Parlamentar (CEAP).

**Chave primária:** `idDespesa`

**Chaves estrangeiras:** `idDeputado` e `cnpjCPF`

| Atributo | Descrição | Tipo de Dado | Restrições | Observações |
| --- | --- | --- | --- | --- |
| `idDespesa` | Código interno da despesa | BIGINT | PK, NOT NULL, UNIQUE | Identificador substituto gerado durante a carga |
| `idDocumento` | Código do documento da despesa | INTEGER | NULL; pode ser repetido | Não pode ser utilizado como chave primária |
| `numeroDocumento` | Número da nota ou comprovante | TEXT | NULL | Obtido do campo `numero` |
| `tipoDocumento` | Código do tipo de documento | TEXT | NULL | Identifica o tipo de comprovante |
| `dataEmissao` | Data e hora de emissão do documento | TIMESTAMP | NULL | Utilizada na análise de despesas durante recessos |
| `mes` | Mês de competência da despesa | SMALLINT | NOT NULL; CHECK entre 1 e 12 | Não deve ser deduzido automaticamente da data de emissão |
| `ano` | Ano de competência da despesa | INTEGER | NOT NULL | Utilizado no agrupamento temporal |
| `numeroSubCota` | Código da categoria da despesa | INTEGER | NULL | Identifica a categoria do gasto |
| `descricao` | Descrição da categoria da despesa | TEXT | NULL | Classificação do gasto |
| `valorDocumento` | Valor bruto do documento | NUMERIC(15,2) | NULL | Valor monetário em reais |
| `valorGlosa` | Valor glosado da despesa | NUMERIC(15,2) | NULL | Valor informado como glosado |
| `valorLiquido` | Valor líquido da despesa | NUMERIC(15,2) | NULL | Utilizado nos cálculos de gastos. Pode conter valores negativos |
| `parcela` | Número da parcela | INTEGER | NULL | Identificação da parcela informada |
| `urlDocumento` | Endereço eletrônico do comprovante | TEXT | NULL | Permite consultar o documento original |
| `idDeputado` | Identificador do deputado associado à despesa | INTEGER | FK, NULL | Referencia `Deputado(idDeputado)` |
| `cnpjCPF` | Identificador do fornecedor associado | VARCHAR(14) | FK, NULL | Referencia `Fornecedor(cnpjCPF)` |

#### Justificativa das chaves estrangeiras opcionais

A entidade `Despesa` possui participação parcial nos relacionamentos `Realiza` e `Recebe`.

Essa decisão foi tomada devido às características dos dados disponibilizados pela Câmara dos Deputados.

No levantamento realizado pelo grupo:

- Foram identificadas 775.769 despesas.
- Destas, 767.983 possuem deputado associado.
- As demais incluem despesas de lideranças partidárias e registros de deputados não identificados na base utilizada.
- Foram identificadas 153.460 despesas sem CPF ou CNPJ do fornecedor.

Dessa forma, os atributos `idDeputado` e `cnpjCPF` admitem valores nulos para preservar os registros originais.

As despesas sem deputado identificado não são utilizadas nos indicadores individuais dos parlamentares.

As despesas sem fornecedor identificado podem ser consideradas nos cálculos de gastos, desde que possuam deputado associado, mas não nas análises que dependem da identificação do fornecedor.

Os quantitativos apresentados correspondem ao levantamento realizado na etapa anterior e devem ser atualizados caso a base de dados seja modificada.

**Observações adicionais:**

- Cada registro representa um lançamento de despesa, não necessariamente uma nota fiscal exclusiva.
- O atributo `idDocumento` pode apresentar valores nulos e repetidos.
- O atributo `valorLiquido` deve ser armazenado conforme publicado pela fonte.
- Valores negativos não devem ser automaticamente substituídos por zero.
- O identificador `idDespesa` deve ser gerado de forma rastreável durante a importação.
- O atributo `numeroDeputadoID` da fonte não deve ser confundido com o identificador da API da Câmara.

---

### 2.5. Proposicao

**Descrição:** Armazena informações sobre as proposições legislativas apresentadas na Câmara dos Deputados.

**Chave primária:** `idProposicao`

| Atributo | Descrição | Tipo de Dado | Restrições | Observações |
| --- | --- | --- | --- | --- |
| `idProposicao` | Código identificador da proposição | INTEGER | PK, NOT NULL, UNIQUE | Obtido de `proposicoes-YYYY.json` |
| `siglaTipo` | Sigla do tipo da proposição | TEXT | NULL | O valor `PL` identifica projetos de lei |
| `numero` | Número da proposição | INTEGER | NULL | Numeração legislativa |
| `ano` | Ano da proposição | INTEGER | NULL | Ano de identificação da proposição |
| `ementa` | Resumo do conteúdo da proposição | TEXT | NULL | Descreve o conteúdo da proposta |
| `dataApresentacao` | Data e hora de apresentação | TIMESTAMP | NULL | Registro de apresentação da proposição |
| `idSituacao` | Código da situação mais recente | INTEGER | NULL | Obtido de `ultimoStatus.idSituacao` |
| `descricaoSituacao` | Descrição da situação da proposição | TEXT | NULL | Obtida de `ultimoStatus.descricaoSituacao` |
| `dataUltimoStatus` | Data e hora do último status informado | TIMESTAMP | NULL | Obtida de `ultimoStatus.data` |

#### Justificativa dos atributos de situação

Os arquivos de proposições apresentam o objeto `ultimoStatus`, que contém informações sobre a situação mais recente de cada proposição.

O atributo `idSituacao` representa o código utilizado para identificar a situação legislativa, enquanto `descricaoSituacao` apresenta sua descrição textual.

Para identificar projetos de lei transformados em norma jurídica, o grupo utiliza os seguintes critérios:

- `siglaTipo = 'PL'`
- `idSituacao = 1140`

O atributo `dataUltimoStatus` representa a data do último status disponível e não deve ser interpretado automaticamente como data de aprovação, transformação em norma jurídica ou publicação da lei.

Para determinar a data exata da transformação em norma jurídica, será necessário consultar o histórico de tramitação, caso essa informação seja exigida na análise.

#### Avaliação para normalização

Deve ser verificado se existe a seguinte dependência funcional:

`idSituacao → descricaoSituacao`

Caso cada código determine uma única descrição, recomenda-se criar uma tabela de referência denominada `Situacao_Proposicao`, contendo os atributos:

- `idSituacao`: chave primária.
- `descricaoSituacao`: descrição da situação.

Nesse caso, `Proposicao` passará a armazenar somente `idSituacao` como chave estrangeira, eliminando a repetição da descrição.

A alteração deverá ser realizada após a validação dos dados reais.

---

### 2.6. Orgao

**Descrição:** Representa os órgãos legislativos, incluindo o Plenário e as comissões da Câmara dos Deputados.

**Chave primária:** `idOrgao`

| Atributo | Descrição | Tipo de Dado | Restrições | Observações |
| --- | --- | --- | --- | --- |
| `idOrgao` | Código identificador do órgão | INTEGER | PK, NOT NULL, UNIQUE | Extraído da URI em `orgaos.json` |
| `sigla` | Sigla do órgão legislativo | TEXT | NULL | Exemplo: `PLEN` |
| `nome` | Nome completo do órgão | TEXT | NULL | Identificação institucional |
| `codTipoOrgao` | Código do tipo de órgão | INTEGER | NULL | Classificação institucional |
| `tipoOrgao` | Descrição do tipo de órgão | TEXT | NULL | Indica a categoria institucional |

**Observações:**

- Os órgãos são utilizados para distinguir eventos do Plenário e das comissões.
- A participação dos deputados nos órgãos é representada pela tabela `Membro_Orgao`.
- Os órgãos responsáveis pelos eventos são identificados por meio da tabela `Evento_Orgao`.

**Avaliação para normalização:**

Deve ser verificado se `codTipoOrgao` determina unicamente `tipoOrgao`.

Caso essa dependência seja confirmada, recomenda-se criar uma tabela de referência `Tipo_Orgao`.

---

### 2.7. Evento

**Descrição:** Registra sessões, reuniões e demais eventos legislativos utilizados na análise de assiduidade dos deputados.

**Chave primária:** `idEvento`

| Atributo | Descrição | Tipo de Dado | Restrições | Observações |
| --- | --- | --- | --- | --- |
| `idEvento` | Código identificador do evento | INTEGER | PK, NOT NULL, UNIQUE | Obtido do campo `id` em `eventos-YYYY.json` |
| `descricao` | Descrição ou assunto do evento | TEXT | NULL | Informa o conteúdo do evento |
| `descricaoTipo` | Tipo do evento legislativo | TEXT | NULL | Exemplo: sessão deliberativa ou reunião |
| `situacao` | Situação do evento | TEXT | NULL | Exemplo: encerrado ou cancelado |
| `dataHoraInicio` | Data e hora de início do evento | TIMESTAMP | NULL | Utilizada na análise de assiduidade |
| `dataHoraFim` | Data e hora de encerramento | TIMESTAMP | NULL | Horário final informado pela fonte |

**Correção do DER:**

A entidade `Evento` possui `idEvento` como identificador, e não `idOrgao`.

O identificador `idOrgao` pertence à entidade `Orgao`.

A associação entre eventos e órgãos é representada pela tabela `Evento_Orgao`, permitindo que um evento esteja relacionado a mais de um órgão.

**Observações:**

- Eventos cancelados ou apenas previstos não devem ser automaticamente considerados no cálculo de assiduidade.
- Devem ser selecionados eventos efetivamente realizados e pertinentes ao recorte da análise.
- Presença em evento não representa necessariamente participação em votação nominal.
- Quando ambas as datas estiverem preenchidas, `dataHoraFim` deve ser igual ou posterior a `dataHoraInicio`.

---

### 2.8. Teto_CEAP

**Descrição:** Armazena os limites mensais da Cota Parlamentar por unidade federativa e período de vigência.

**Classificação:** Tabela auxiliar.

**Chave primária composta:** (`siglaUF`, `vigenciaInicio`)

| Atributo | Descrição | Tipo de Dado | Restrições | Observações |
| --- | --- | --- | --- | --- |
| `siglaUF` | Sigla da unidade federativa | CHAR(2) | Parte da PK, NOT NULL | Identifica a unidade federativa |
| `vigenciaInicio` | Data inicial da vigência do teto | DATE | Parte da PK, NOT NULL | Permite identificar alterações no valor do teto |
| `valorMensal` | Valor mensal do teto parlamentar | NUMERIC(15,2) | NOT NULL; CHECK maior que zero | Valor monetário em reais |
| `origemValor` | Origem do valor do teto | TEXT | NULL | Diferencia valores publicados de valores derivados pelo grupo |

**Observações:**

- A chave primária é composta por `siglaUF` e `vigenciaInicio`.
- Uma mesma UF pode possuir diferentes valores de teto em períodos distintos.
- O término da vigência pode ser calculado a partir do início da próxima vigência da mesma UF.
- O intervalo de vigência deve considerar a data inicial inclusiva e a próxima data inicial exclusiva.
- Não devem ser utilizados valores anteriores à primeira vigência disponível sem justificativa.
- A última vigência deve ser considerada dentro do período de cobertura dos dados.

**Relacionamento temporal:**

A tabela `Teto_CEAP` não possui relacionamento direto por chave estrangeira com `Despesa`.

A associação é realizada durante as consultas, considerando:

1. A unidade federativa do mandato do deputado.
2. O período de vigência do teto.
3. A competência ou data pertinente à análise da despesa.

A utilização de valores derivados pelo grupo deve ser diferenciada dos valores oficialmente publicados.

---

### 2.9. Periodo_Recesso

**Descrição:** Armazena os intervalos de recesso legislativo utilizados na análise das despesas parlamentares.

**Classificação:** Tabela auxiliar.

**Chave primária:** `dataInicio`

| Atributo | Descrição | Tipo de Dado | Restrições | Observações |
| --- | --- | --- | --- | --- |
| `dataInicio` | Data inicial do recesso | DATE | PK, NOT NULL, UNIQUE | Primeiro dia do intervalo |
| `dataFim` | Data final do recesso | DATE | NOT NULL; CHECK maior ou igual à data inicial | Último dia do intervalo, inclusive |
| `ano` | Ano de referência do recesso | INTEGER | NOT NULL | O período pode terminar no ano seguinte |

**Observações:**

- As datas são obtidas de `periodosRecesso.json`.
- Os limites inicial e final do intervalo são inclusivos.
- O calendário cadastrado não comprova, por si só, a ausência de atividades legislativas extraordinárias.

**Relacionamento temporal:**

A tabela `Periodo_Recesso` não possui relacionamento direto por chave estrangeira com `Despesa`.

A associação é realizada durante as consultas, verificando se a data de emissão da despesa pertence a algum intervalo de recesso.

Despesas sem `dataEmissao` não devem ser classificadas automaticamente como realizadas durante ou fora do recesso.

---

## 3. Entidades Fracas

### 3.1. Mandato

**Descrição:** Representa os períodos contínuos em que determinado deputado esteve em exercício.

**Entidade proprietária:** `Deputado`

**Chave primária composta:** (`idDeputado`, `dataInicio`)

**Chave estrangeira:** `idDeputado`

| Atributo | Descrição | Tipo de Dado | Restrições | Observações |
| --- | --- | --- | --- | --- |
| `idDeputado` | Identificador do deputado proprietário | INTEGER | Parte da PK, FK, NOT NULL | Referencia `Deputado(idDeputado)` |
| `dataInicio` | Data e hora inicial do mandato | TIMESTAMP | Parte da PK, NOT NULL | Discriminador da entidade fraca |
| `dataFim` | Data e hora final do mandato | TIMESTAMP | NULL; quando preenchida, posterior à data inicial | Ausência indica término ainda não conhecido |
| `siglaUF` | Unidade federativa representada | CHAR(2) | NULL | Utilizada na identificação do teto CEAP |

**Observações:**

- Os dados são obtidos de `deputadosHistorico.json`.
- O atributo `dataInicio` funciona como discriminador, não identificando sozinho um mandato.
- O identificador completo é formado pela chave do deputado e pela data inicial.
- Cada registro de entrada abre um período de exercício.
- A saída correspondente encerra o período.
- Saídas consecutivas sem nova entrada não devem gerar novos mandatos.
- Devem ser considerados os registros pertinentes à 57ª legislatura.
- A ausência de `dataFim` indica que não existe encerramento conhecido dentro da cobertura dos dados.
- A associação com as despesas é realizada por comparação temporal.

---

### 3.2. Filiacao_Partidaria

**Descrição:** Representa o histórico de filiações partidárias dos deputados.

**Entidade proprietária:** `Deputado`

**Chave primária composta:** (`idDeputado`, `dataInicio`)

**Chaves estrangeiras:** `idDeputado` e `idPartido`

| Atributo | Descrição | Tipo de Dado | Restrições | Observações |
| --- | --- | --- | --- | --- |
| `idDeputado` | Identificador do deputado proprietário | INTEGER | Parte da PK, FK, NOT NULL | Referencia `Deputado(idDeputado)` |
| `dataInicio` | Data e hora inicial da filiação | TIMESTAMP | Parte da PK, NOT NULL | Discriminador da entidade fraca |
| `dataFim` | Data e hora final da filiação | TIMESTAMP | NULL; quando preenchida, posterior à data inicial | Obtida a partir do início da próxima filiação |
| `siglaPartidoEpoca` | Sigla histórica do partido | TEXT | NULL | Preserva a identificação partidária no período |
| `idPartido` | Identificador do partido relacionado | INTEGER | FK, NOT NULL | Referencia `Partido(idPartido)` |

**Observações:**

- Os dados são obtidos de `deputadosHistorico.json`.
- A chave completa depende do identificador do deputado e da data inicial.
- Cada alteração de partido gera um novo período de filiação.
- O atributo `dataFim` é derivado do início da próxima filiação do mesmo deputado.
- Para facilitar as consultas, o valor derivado poderá ser calculado durante a carga e armazenado na tabela.
- A ausência de `dataFim` indica que não existe mudança posterior conhecida.
- Registros duplicados referentes à mesma alteração devem ser consolidados.
- Não devem ser criadas filiações com partidos fictícios.
- Os intervalos são considerados no formato `[dataInicio, dataFim)`, evitando sobreposição na data de mudança partidária.
- A sigla histórica deve ser preservada mesmo quando o partido apresentar mudança de sigla.

---

## 4. Entidades Associativas

### 4.1. Presenca_Evento

**Descrição:** Registra a associação entre os deputados e os eventos legislativos nos quais estiveram presentes.

**Chave primária composta:** (`idEvento`, `idDeputado`)

**Chaves estrangeiras:** `idEvento` e `idDeputado`

| Atributo | Descrição | Tipo de Dado | Restrições | Observações |
| --- | --- | --- | --- | --- |
| `idEvento` | Identificador do evento | INTEGER | Parte da PK, FK, NOT NULL | Referencia `Evento(idEvento)` |
| `idDeputado` | Identificador do deputado presente | INTEGER | Parte da PK, FK, NOT NULL | Referencia `Deputado(idDeputado)` |

**Observações:**

- Os dados são obtidos de `eventosPresencaDeputados-YYYY.json`.
- A existência do registro indica que o deputado possui presença registrada naquele evento.
- A combinação de evento e deputado não pode ser repetida.
- A ausência de um registro não comprova automaticamente a ausência do deputado, pois é necessário considerar a cobertura dos dados e sua elegibilidade para o evento.
- A tabela não possui atributos descritivos próprios necessários ao recorte.
- Os registros de presença em eventos não equivalem a registros de participação em votações nominais.

---

### 4.2. Membro_Orgao

**Descrição:** Representa o vínculo dos deputados com os órgãos legislativos, considerando o cargo ocupado e o período de participação.

**Chave primária composta:** (`idOrgao`, `idDeputado`, `cargo`, `dataInicio`)

**Chaves estrangeiras:** `idOrgao` e `idDeputado`

| Atributo | Descrição | Tipo de Dado | Restrições | Observações |
| --- | --- | --- | --- | --- |
| `idOrgao` | Identificador do órgão | INTEGER | Parte da PK, FK, NOT NULL | Referencia `Orgao(idOrgao)` |
| `idDeputado` | Identificador do deputado | INTEGER | Parte da PK, FK, NOT NULL | Referencia `Deputado(idDeputado)` |
| `cargo` | Cargo ocupado pelo deputado | TEXT | Parte da PK, NOT NULL | Exemplo: titular, suplente ou presidente |
| `dataInicio` | Data inicial da participação no órgão | DATE | Parte da PK, NOT NULL | Identifica o começo do vínculo |
| `dataFim` | Data final da participação no órgão | DATE | NULL; quando preenchida, igual ou posterior à data inicial | Ausência indica término não informado |

**Observações:**

- Os dados são obtidos de `orgaosDeputados-L57.json`.
- Um deputado pode ocupar mais de um cargo no mesmo órgão.
- A chave composta permite identificar diferentes cargos e períodos.
- O vínculo com uma comissão não comprova, isoladamente, a obrigatoriedade de participação em todas as reuniões.
- O grupo deverá estabelecer quais cargos serão considerados no cálculo de presença esperada.
- Para evitar contagens duplicadas, os indicadores devem considerar pares distintos de deputado e evento.
- Nas sessões do Plenário, devem ser considerados os deputados com mandato em exercício no período pertinente.

---

### 4.3. Evento_Orgao

**Descrição:** Representa a associação entre os eventos legislativos e os órgãos responsáveis por sua realização.

**Chave primária composta:** (`idEvento`, `idOrgao`)

**Chaves estrangeiras:** `idEvento` e `idOrgao`

| Atributo | Descrição | Tipo de Dado | Restrições | Observações |
| --- | --- | --- | --- | --- |
| `idEvento` | Identificador do evento | INTEGER | Parte da PK, FK, NOT NULL | Referencia `Evento(idEvento)` |
| `idOrgao` | Identificador do órgão promotor | INTEGER | Parte da PK, FK, NOT NULL | Referencia `Orgao(idOrgao)` |

**Observações:**

- Os dados são obtidos de `eventosOrgaos-YYYY.json`.
- Um evento pode ser promovido por mais de um órgão.
- A combinação de evento e órgão não pode ser repetida.
- A entidade `Evento` possui participação total nesse relacionamento.
- A entidade `Orgao` possui participação parcial nesse relacionamento.

**Cardinalidades:**

- `Evento`: (1,N).
- `Orgao`: (0,N).

A participação total de `Evento` deverá ser validada durante a importação, pois as chaves estrangeiras da tabela associativa não garantem, isoladamente, que todo evento possua pelo menos um órgão associado.

---

### 4.4. Autoria

**Descrição:** Representa a autoria das proposições legislativas por deputados, incluindo a ordem de assinatura e a identificação do proponente.

**Chave primária composta:** (`idProposicao`, `ordemAssinatura`)

**Chaves estrangeiras:** `idProposicao` e `idDeputado`

| Atributo | Descrição | Tipo de Dado | Restrições | Observações |
| --- | --- | --- | --- | --- |
| `idProposicao` | Identificador da proposição | INTEGER | Parte da PK, FK, NOT NULL | Referencia `Proposicao(idProposicao)` |
| `ordemAssinatura` | Ordem de assinatura do autor | INTEGER | Parte da PK, NOT NULL; CHECK maior que zero | Diferencia os registros de autoria |
| `idDeputado` | Identificador do deputado autor | INTEGER | FK, NOT NULL | Referencia `Deputado(idDeputado)` |
| `proponente` | Indica se o autor é proponente | BOOLEAN | NULL; verdadeiro ou falso quando informado | Obtido da normalização de `0` e `1` |

**Observações:**

- Os dados são obtidos de `proposicoesAutores-YYYY.json`.
- O atributo `idDeputado` não faz parte da chave primária adotada.
- Um mesmo deputado pode aparecer mais de uma vez como autor da mesma proposição, com diferentes ordens de assinatura.
- Apenas registros de autoria associados a deputados identificados são considerados nesta tabela.
- Autores institucionais permanecem nos dados brutos.
- Para calcular a quantidade de proposições por deputado, cada proposição deve ser contabilizada uma única vez, independentemente do número de assinaturas.

---

## 5. Dicionário dos Relacionamentos

Os relacionamentos representam as associações entre as entidades do modelo conceitual.

Os relacionamentos N:N são convertidos em tabelas associativas no modelo relacional.

### 5.1. Cardinalidades e participação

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

### 5.2. Cardinalidades mínimas e máximas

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

### 5.3. Descrição dos relacionamentos

| Relacionamento | Descrição | Restrições | Observações |
| --- | --- | --- | --- |
| `Realiza` | Deputado realiza despesas parlamentares | Uma despesa pode não possuir deputado identificado | A associação é obtida pelo CPF durante a carga |
| `Recebe` | Fornecedor recebe pagamentos registrados em despesas | Uma despesa pode não possuir fornecedor identificado | Associação por CPF/CNPJ normalizado |
| `Exerce` | Deputado exerce mandato em determinado período | Todo mandato pertence a exatamente um deputado | Relacionamento identificador |
| `Possui` | Deputado possui histórico de filiação partidária | Toda filiação pertence a exatamente um deputado | Relacionamento identificador |
| `Refere-se` | Filiação partidária está associada a determinado partido | Toda filiação válida possui exatamente um partido | Permite recuperar o partido histórico |
| `Presenca_Evento` | Associa deputados aos eventos em que estiveram presentes | Não permite duplicação do par evento/deputado | Utilizado na análise de assiduidade |
| `Membro_Orgao` | Associa deputados aos órgãos legislativos | Identificação considera órgão, deputado, cargo e data inicial | Permite diferentes vínculos históricos |
| `Evento_Orgao` | Associa eventos aos órgãos promotores | Todo evento deve possuir pelo menos um órgão | Um evento pode possuir múltiplos órgãos |
| `Autoria` | Associa deputados às proposições de sua autoria | Identificação considera proposição e ordem de assinatura | Um deputado pode possuir várias assinaturas na mesma proposição |

### 5.4. Relacionamentos temporais

As associações temporais são realizadas por meio de consultas, não sendo representadas por chaves estrangeiras diretas.

| Entidade A | Entidade B | Critério de associação | Finalidade |
| --- | --- | --- | --- |
| `Despesa` | `Mandato` | Período de exercício do mandato na data pertinente à despesa | Identificar o mandato correspondente |
| `Despesa` | `Teto_CEAP` | UF do mandato e vigência do teto aplicável | Calcular o percentual de utilização da cota |
| `Despesa` | `Periodo_Recesso` | Data de emissão dentro do intervalo de recesso | Identificar despesas emitidas durante o recesso |
| `Despesa` | `Filiacao_Partidaria` | Filiação partidária vigente na data da despesa | Identificar o partido do deputado na época |

**Observações:**

- `Teto_CEAP` e `Periodo_Recesso` são tabelas auxiliares.
- As associações dependem de intervalos de datas e não de referências fixas.
- O mês e o ano de competência não devem ser utilizados como substitutos automáticos de uma data de emissão desconhecida.
- A ausência de data suficiente deve resultar em uma classificação temporal indeterminada.

---

## 6. Atributos Derivados

Os atributos derivados são calculados por meio de consultas ao banco de dados.

Esses indicadores não precisam ser armazenados como atributos físicos das tabelas.

| Atributo | Descrição | Tipo de Dado | Restrições | Observações |
| --- | --- | --- | --- | --- |
| `totalGasto` | Total de gastos de um deputado em determinado período | NUMERIC | Calculado por soma | Soma de `Despesa.valorLiquido` |
| `percentualCotaUtilizada` | Percentual do teto CEAP consumido | NUMERIC | Teto aplicável maior que zero | `(totalGastoMensal / tetoMensalAplicavel) * 100` |
| `quantidadePresencas` | Quantidade de eventos distintos com presença registrada | BIGINT | Valor não negativo | Calculado utilizando `Presenca_Evento` |
| `quantidadeEventosElegiveis` | Quantidade de eventos considerados para presença esperada | BIGINT | Valor não negativo | Considera mandato, vínculos com órgãos e eventos realizados |
| `indicePresenca` | Percentual de presença do deputado | NUMERIC | Indefinido quando não houver eventos elegíveis | `(quantidadePresencas / quantidadeEventosElegiveis) * 100` |
| `emRecesso` | Indica se a despesa foi emitida durante recesso legislativo | BOOLEAN | Pode ser indeterminado | Comparação com `Periodo_Recesso` |
| `quantidadePLsConvertidos` | Quantidade de projetos de lei transformados em norma jurídica | BIGINT | Valor não negativo | Contagem distinta de proposições do tipo PL com `idSituacao = 1140` |
| `custoMedioPorPL` | Custo médio em cota parlamentar por projeto de lei convertido | NUMERIC | Indefinido quando não houver PL convertido | `totalGasto / quantidadePLsConvertidos` |

### 6.1. Regras para cálculo dos indicadores

- Os gastos devem ser calculados utilizando o valor líquido publicado pela fonte.
- O percentual de utilização da cota deve considerar o teto aplicável à UF e ao período analisado.
- A presença deve ser contabilizada por eventos distintos.
- Eventos cancelados não devem ser automaticamente incluídos entre os eventos elegíveis.
- A ausência de eventos elegíveis não deve resultar em índice de presença igual a zero.
- A ausência de projetos de lei convertidos não deve resultar em custo médio igual a zero.
- O custo médio deve considerar períodos compatíveis entre os gastos e as proposições analisadas.
- A existência de coautorias exige critérios de contagem para evitar duplicidades.
- O percentual superior a 90% da cota representa um critério analítico, não uma comprovação de irregularidade.
- O custo médio por projeto convertido representa uma razão descritiva, não o custo causal da produção de uma lei.

---

## 7. Restrições Gerais de Integridade

### 7.1. Integridade de entidade

Todas as tabelas devem possuir uma chave primária capaz de identificar unicamente seus registros.

Nenhum componente de chave primária poderá possuir valor nulo.

As chaves compostas devem garantir a unicidade da combinação dos atributos que as formam.

### 7.2. Integridade referencial

As chaves estrangeiras devem referenciar registros existentes nas tabelas relacionadas.

São permitidas referências nulas apenas nos relacionamentos cuja participação é opcional.

As referências obrigatórias das entidades fracas e associativas não devem possuir valores nulos.

Registros com referências inválidas devem ser tratados durante a preparação dos dados, mantendo informações sobre as rejeições.

### 7.3. Integridade de domínio

- CPF: exatamente 11 dígitos quando preenchido.
- CNPJ: exatamente 14 dígitos.
- UF: código de dois caracteres correspondente a uma unidade federativa válida.
- Mês: valores inteiros entre 1 e 12.
- Valores monetários: armazenados com precisão decimal.
- Teto CEAP: valor mensal maior que zero.
- Ordem de assinatura: valor inteiro positivo.
- Datas finais: devem respeitar as datas iniciais dos períodos correspondentes.

### 7.4. Integridade temporal

Os períodos de mandato e filiação partidária devem preservar a ordem cronológica dos registros.

A data final não deve ser anterior à data inicial.

As filiações partidárias de um mesmo deputado não devem apresentar sobreposição indevida.

A ausência de data final representa a ausência de encerramento conhecido, limitada à cobertura temporal dos dados.

### 7.5. Valores ausentes

Valores ausentes devem ser representados por `NULL`.

Dados desconhecidos não devem ser substituídos automaticamente por zero, texto vazio ou identificadores fictícios.

---

## 8. Preparação e Importação dos Dados

Os dados utilizados no projeto são provenientes de diferentes arquivos JSON disponibilizados pela Câmara dos Deputados e dos arquivos complementares preparados pelo grupo.

Considerando a recomendação do professor, a importação deverá utilizar uma etapa intermediária de preparação dos dados antes da inserção nas tabelas definitivas.

### 8.1. Tabelas de apoio

As tabelas de apoio, também denominadas tabelas de staging, serão utilizadas para:

- Receber os registros dos arquivos originais.
- Preservar os valores brutos.
- Identificar inconsistências.
- Normalizar documentos.
- Converter tipos de dados.
- Identificar registros duplicados.
- Validar referências entre entidades.
- Registrar ocorrências rejeitadas.

Essas tabelas não fazem parte das 15 entidades principais do modelo conceitual.

### 8.2. Processo de importação

1. Carregar os arquivos JSON nas tabelas de apoio.
2. Extrair os identificadores das URIs.
3. Normalizar CPF e CNPJ, preservando os zeros iniciais.
4. Converter datas, valores monetários e identificadores.
5. Consolidar registros duplicados conforme as chaves definidas.
6. Validar as referências entre as entidades.
7. Inserir os registros nas tabelas definitivas.
8. Registrar inconsistências e registros rejeitados.
9. Conferir a quantidade de registros importados.
10. Validar as restrições de integridade.

### 8.3. Ordem de importação proposta

| Ordem | Tabela | Justificativa |
| --- | --- | --- |
| 1 | `Deputado` | Entidade referenciada por diversas tabelas |
| 2 | `Partido` | Necessária para a filiação partidária |
| 3 | `Fornecedor` | Necessária para a associação com despesas |
| 4 | `Orgao` | Necessária para os vínculos legislativos |
| 5 | `Evento` | Necessária para os registros de presença |
| 6 | `Proposicao` | Necessária para os registros de autoria |
| 7 | `Teto_CEAP` | Tabela auxiliar independente |
| 8 | `Periodo_Recesso` | Tabela auxiliar independente |
| 9 | `Mandato` | Depende de Deputado |
| 10 | `Filiacao_Partidaria` | Depende de Deputado e Partido |
| 11 | `Despesa` | Possui referências opcionais a Deputado e Fornecedor |
| 12 | `Presenca_Evento` | Depende de Deputado e Evento |
| 13 | `Membro_Orgao` | Depende de Deputado e Orgao |
| 14 | `Evento_Orgao` | Depende de Evento e Orgao |
| 15 | `Autoria` | Depende de Proposicao e Deputado |

Os fornecedores devem ser extraídos dos dados de despesas presentes nas tabelas de apoio antes da importação definitiva das despesas.

Após a carga, deve ser verificado se todo fornecedor cadastrado possui pelo menos uma despesa associada e se todo evento possui pelo menos um órgão associado, conforme as participações totais definidas.

---

## 9. Aplicação do Modelo às Perguntas de Pesquisa

### 9.1. Gastos versus assiduidade

**Pergunta:** Existe correlação entre os parlamentares que consomem mais de 90% do teto da CEAP e baixos índices de presença em sessões e eventos legislativos?

**Tabelas utilizadas:**

- `Deputado`
- `Despesa`
- `Mandato`
- `Teto_CEAP`
- `Evento`
- `Presenca_Evento`
- `Membro_Orgao`
- `Orgao`
- `Evento_Orgao`

**Indicadores:**

- `totalGasto`
- `percentualCotaUtilizada`
- `quantidadePresencas`
- `quantidadeEventosElegiveis`
- `indicePresenca`

O modelo permite relacionar os gastos parlamentares com os limites da CEAP e os registros de presença, possibilitando investigar a relação entre utilização da cota e assiduidade.

---

### 9.2. Padrões de fornecedores

**Pergunta:** Quais CNPJs concentram pagamentos recorrentes de múltiplos parlamentares de diferentes partidos em períodos de recesso legislativo?

**Tabelas utilizadas:**

- `Fornecedor`
- `Despesa`
- `Deputado`
- `Filiacao_Partidaria`
- `Partido`
- `Periodo_Recesso`

**Atributos principais:**

- `cnpjCPF`
- `nomeFornecedor`
- `valorLiquido`
- `dataEmissao`
- `idDeputado`
- `idPartido`
- `siglaPartidoEpoca`

A análise permite identificar fornecedores que apresentam pagamentos recorrentes associados a diferentes deputados e partidos, considerando o período de emissão das despesas.

---

### 9.3. Custo por produção efetiva

**Pergunta:** Qual o custo médio em cota parlamentar por projeto de lei efetivamente transformado em norma jurídica?

**Tabelas utilizadas:**

- `Deputado`
- `Despesa`
- `Mandato`
- `Proposicao`
- `Autoria`

**Indicadores:**

- `totalGasto`
- `quantidadePLsConvertidos`
- `custoMedioPorPL`

A análise considera os gastos dos deputados e os projetos de lei de sua autoria que apresentam a situação de transformação em norma jurídica.

O custo médio é obtido pela divisão do total gasto pela quantidade de projetos de lei convertidos, considerando critérios temporais compatíveis.

---

## 10. Avaliação de Dependências Funcionais

Durante a conversão para o modelo relacional, devem ser avaliadas possíveis dependências transitivas entre atributos não identificadores.

| Tabela | Dependência funcional a verificar | Possível solução |
| --- | --- | --- |
| `Proposicao` | `idSituacao → descricaoSituacao` | Criar a tabela `Situacao_Proposicao` |
| `Despesa` | `numeroSubCota → descricao` | Criar a tabela `Subcota` |
| `Orgao` | `codTipoOrgao → tipoOrgao` | Criar a tabela `Tipo_Orgao` |

Caso essas dependências sejam confirmadas nos dados reais, as tabelas deverão ser reorganizadas para eliminar dependências transitivas e atender à terceira forma normal.

A criação das tabelas de referência deverá ser acompanhada da atualização do modelo relacional, do DER, do dicionário de dados e dos scripts SQL.

A versão atual mantém as 15 entidades originais enquanto essas dependências são verificadas.

---

## 11. Correções Realizadas após a 1ª VA

| Recomendação do professor | Correção ou decisão adotada |
| --- | --- |
| Verificar despesas sem deputado associado | Mantida a referência opcional, com justificativa baseada nos registros existentes |
| Verificar despesas sem fornecedor associado | Mantida a referência opcional devido à ausência de documentos em determinados registros |
| Corrigir a chave da entidade Evento | Definido `idEvento` como identificador correto |
| Verificar a ausência de dados sobre votações | A pergunta de pesquisa foi direcionada à presença em eventos legislativos |
| Avaliar Teto_CEAP e Periodo_Recesso | Mantidas como tabelas auxiliares, utilizadas em consultas temporais |
| Avaliar código e descrição da situação da proposição | Documentada a finalidade dos atributos e a necessidade de verificar a dependência funcional |
| Planejar a importação dos arquivos | Proposta a utilização de tabelas de apoio antes da carga definitiva |

### 11.1. Ajustes de consistência entre DER e dicionário

Além das recomendações do professor, foram identificados os seguintes ajustes necessários:

- Representar `siglaUF` e `vigenciaInicio` como componentes da chave composta de `Teto_CEAP`.
- Corrigir a identificação de `Evento` de `idOrgao` para `idEvento`.
- Representar as cardinalidades de `Evento_Orgao` como (1,N) para Evento e (0,N) para Orgao.
- Representar a cardinalidade de Fornecedor no relacionamento Recebe como (1,N), considerando que os fornecedores são extraídos das despesas.
- Identificar `dataInicio` como discriminador das entidades fracas `Mandato` e `Filiacao_Partidaria`.
- Garantir a consistência entre os identificadores das entidades associativas e suas chaves compostas no modelo relacional.

---

## 12. Resumo do Modelo

| Categoria | Quantidade | Entidades |
| --- | --- | --- |
| Entidades fortes | 9 | Deputado, Partido, Fornecedor, Despesa, Proposicao, Orgao, Evento, Teto_CEAP e Periodo_Recesso |
| Entidades fracas | 2 | Mandato e Filiacao_Partidaria |
| Entidades associativas | 4 | Presenca_Evento, Membro_Orgao, Evento_Orgao e Autoria |
| Total | 15 | Entidades do modelo atual |

---

## 13. Referências

- Dados Abertos da Câmara dos Deputados: https://dadosabertos.camara.leg.br/

- Repositório do Grupo 5: https://github.com/Prof-Hidelberg-Ensino/bsi-fbd26-2-projeto5-atividade-parlamentar

- Documentação da primeira avaliação: https://github.com/Prof-Hidelberg-Ensino/bsi-fbd26-2-projeto5-atividade-parlamentar/tree/5c05a9a3b9d680df688b06d1a7389360cfaa45fd/docs/1va/phase02

- Arquivos originais disponíveis em `data/raw/`.

- Arquivos complementares disponíveis em `data/complementar/`.

- ALBUQUERQUE, Hidelberg O. Projeto da Disciplina: Fundamentos de Banco de Dados — 2ª VA, Entregável 01. UFRPE/UAST, 12 nov. 2026.
