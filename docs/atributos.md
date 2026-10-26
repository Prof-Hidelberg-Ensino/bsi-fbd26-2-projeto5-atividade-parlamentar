# Atributos do Modelo Conceitual

**Projeto:** Modelagem Relacional e Análise Integrada dos Dados Abertos da Câmara dos Deputados (2023–2026)  
**Subtema:** Auditoria da Cota Parlamentar (CEAP) vs. Produção dos Deputados  
**Responsabilidade:** definição e classificação dos atributos.  
**Base:** entidades e relacionamentos da branch `main`, conferidos em 26/10/2026, na versão `91821da`.

Este documento complementa [entidades.md](https://github.com/Prof-Hidelberg-Ensino/bsi-fbd26-2-projeto5-atividade-parlamentar/blob/91821da/docs/entidades.md) e [relacionamentos.md](https://github.com/Prof-Hidelberg-Ensino/bsi-fbd26-2-projeto5-atividade-parlamentar/blob/91821da/docs/relacionamentos.md). Mantém as 15 entidades e seus identificadores, selecionando os atributos necessários para analisar gastos, assiduidade, fornecedores e produção legislativa. Os nomes de origem foram conferidos nos JSONs de `data/raw/` e `data/complementar/`.

## 1. Convenções

* **Identificador:** atributo ou conjunto de atributos que distingue uma ocorrência. Nas entidades fracas, a identificação depende também do deputado proprietário.
* **Discriminador:** atributo que distingue ocorrências de uma entidade fraca dentro do mesmo proprietário.
* **Descritivo:** informação armazenada sobre a ocorrência.
* **Derivado:** informação calculada a partir de outros dados; não precisa ser armazenada no cadastro.
* **Referência:** identifica uma entidade relacionada. É apresentada para orientar o futuro modelo relacional; no DER conceitual de Chen, a ligação é representada pelo relacionamento, sem repetir a chave estrangeira como atributo comum.

Todos os atributos armazenados abaixo são **simples e monovalorados**. Um identificador formado por vários atributos é uma **chave composta**, o que não torna cada um deles um atributo composto. Datas e nomes são tratados como valores indivisíveis no recorte deste projeto.

Os domínios indicados são conceituais, sem fixar um SGBD. **Inteiro** representa identificadores e contagens; **texto** preserva códigos, siglas e documentos; **decimal monetário** representa valores em reais; **data** e **data/hora** preservam a precisão disponível na fonte. Campo vazio significa informação ausente, não zero.

## 2. Entidades fortes

### 2.1. Deputado

**Identificador:** `idDeputado`.

| Atributo | Domínio | Classificação | Origem e significado |
| --- | --- | --- | --- |
| `idDeputado` | Inteiro | Identificador | Número ao final de `uri`, em `deputados.json`; corresponde a `id` em `deputadosDetalhes.json`. |
| `nome` | Texto | Descritivo | `nome` em `deputados.json`: nome parlamentar usado para exibição. |
| `nomeCivil` | Texto | Descritivo | `nomeCivil` em `deputados.json`: nome civil do parlamentar. |
| `cpf` | Texto com 11 dígitos | Descritivo; identificador alternativo quando válido | `cpf` em `deputadosDetalhes.json`: permite ligar o deputado às despesas. Preservar zeros iniciais; pode estar ausente para deputados não cobertos pelo complemento. |

Partido e UF de representação não ficam como atributos atuais de `Deputado`: são recuperados, respectivamente, de `Filiacao_Partidaria` e `Mandato`, conforme a data analisada. O CPF só pode receber uma restrição de unicidade após a validação dos valores preenchidos.

### 2.2. Partido

**Identificador:** `idPartido`.

| Atributo | Domínio | Classificação | Origem e significado |
| --- | --- | --- | --- |
| `idPartido` | Inteiro | Identificador | Número ao final de `uriPartido`, em `deputadosHistorico.json`. |
| `siglaPartido` | Texto | Descritivo | `siglaPartido` no histórico: sigla de exibição do partido. Não substitui o identificador. |

A fonte utilizada não fornece o nome completo do partido; por isso, esse atributo não é exigido neste recorte. A sigla histórica observada em cada período também é preservada na filiação, evitando atribuir uma sigla atual a todas as despesas antigas. URI vazia não deve gerar um ID inventado a partir da sigla.

### 2.3. Fornecedor

**Identificador:** `cnpjCPF`.

| Atributo | Domínio | Classificação | Origem e significado |
| --- | --- | --- | --- |
| `cnpjCPF` | Texto com 11 ou 14 dígitos | Identificador | `cnpjCPF` em `Ano-YYYY.json`, após remover máscara e espaços. |
| `nomeFornecedor` | Texto | Descritivo | `fornecedor` nas despesas: nome ou razão social informada. |

O documento, e não o nome, reúne as ocorrências de um fornecedor. Variações de grafia do nome devem ser conciliadas na carga, preservando o valor original no dado bruto. Despesas sem documento válido ficam sem fornecedor associado; não se cria um fornecedor com documento vazio. Na pergunta sobre empresas, considerar apenas documentos de 14 dígitos que passem pela validação de CNPJ.

### 2.4. Despesa

**Identificador:** `idDespesa`, gerado na carga. Cada ocorrência representa um lançamento da base de despesas, não necessariamente uma nota fiscal exclusiva.

| Atributo | Domínio | Classificação | Origem e significado |
| --- | --- | --- | --- |
| `idDespesa` | Inteiro | Identificador substituto | Gerado para distinguir os lançamentos; não existe no JSON original. |
| `idDocumento` | Inteiro | Descritivo | `idDocumento`: código do comprovante na fonte. Pode ser nulo ou repetido; não identifica sozinho a despesa. |
| `numeroDocumento` | Texto | Descritivo | `numero`: número da nota, recibo ou comprovante. Pode estar ausente. |
| `tipoDocumento` | Texto | Descritivo | `tipoDocumento`: código de tipo do comprovante, preservado conforme a fonte. |
| `dataEmissao` | Data/hora | Descritivo | `dataEmissao`: emissão do comprovante. Pode estar ausente. |
| `mes` | Inteiro de 1 a 12 | Descritivo | `mes`: mês de competência informado, sem deduzi-lo da emissão. |
| `ano` | Inteiro | Descritivo | `ano`: ano de competência informado. |
| `numeroSubCota` | Inteiro | Descritivo | `numeroSubCota`: código da categoria de gasto. |
| `descricao` | Texto | Descritivo | `descricao`: descrição da categoria de gasto. |
| `valorDocumento` | Decimal monetário | Descritivo | `valorDocumento`: valor bruto informado. |
| `valorGlosa` | Decimal monetário | Descritivo | `valorGlosa`: valor glosado informado. |
| `valorLiquido` | Decimal monetário | Descritivo | `valorLiquido`: valor líquido informado, usado nas agregações de gastos. |
| `parcela` | Inteiro | Descritivo | `parcela`: indicação da parcela conforme a fonte. |
| `urlDocumento` | Texto/URL | Descritivo | `urlDocumento`: endereço para consulta do comprovante, quando disponível. |

**Referências no futuro modelo relacional:** `idDeputado` → `Deputado`, obtido pela correspondência do CPF; `cnpjCPF` → `Fornecedor`, após normalização. Ambas admitem ausência, conforme as participações parciais de `relacionamentos.md`. `numeroDeputadoID`, presente na despesa, não deve ser confundido com o ID da API.

`valorLiquido` é armazenado como publicado, não recalculado automaticamente como `valorDocumento - valorGlosa`. Diferenças e valores negativos devem ser investigados, sem apagar lançamentos ou transformá-los em zero. A chave substituta precisa ser estável em recargas, com rastreabilidade para o arquivo e a linha de origem na etapa de carga.

### 2.5. Proposicao

**Identificador:** `idProposicao`.

| Atributo | Domínio | Classificação | Origem e significado |
| --- | --- | --- | --- |
| `idProposicao` | Inteiro | Identificador | `id` em `proposicoes-YYYY.json`. |
| `siglaTipo` | Texto | Descritivo | `siglaTipo`: permite selecionar `PL`, conforme o recorte do grupo. |
| `numero` | Inteiro | Descritivo | `numero`: numeração da proposição informada na fonte. |
| `ano` | Inteiro | Descritivo | `ano`: ano da identificação da proposição; não substitui `dataApresentacao`. |
| `ementa` | Texto | Descritivo | `ementa`: resumo do conteúdo da proposição. |
| `dataApresentacao` | Data/hora | Descritivo | `dataApresentacao`: momento de apresentação informado. |
| `idSituacao` | Inteiro | Descritivo | `ultimoStatus.idSituacao`, convertido de texto numérico; pode estar ausente. |
| `descricaoSituacao` | Texto | Descritivo | `ultimoStatus.descricaoSituacao`: descrição da situação mais recente disponível. |
| `dataUltimoStatus` | Data/hora | Descritivo | `ultimoStatus.data`: data do registro de situação disponível. |

O filtro adotado pelo grupo para produção efetiva é `siglaTipo = 'PL'` e `idSituacao = 1140`. O arquivo contém uma fotografia do último status, não todo o histórico. `dataUltimoStatus` não deve ser renomeada para “data de aprovação” ou “data da lei”: essas equivalências não estão demonstradas pela base. Para afirmar que a transformação ocorreu em um intervalo específico, será necessário confirmar a data desse fato na tramitação.

### 2.6. Orgao

**Identificador:** `idOrgao`.

| Atributo | Domínio | Classificação | Origem e significado |
| --- | --- | --- | --- |
| `idOrgao` | Inteiro | Identificador | Número ao final de `uri`, em `orgaos.json`. |
| `sigla` | Texto | Descritivo | `sigla`: abreviação do órgão, como `PLEN`. |
| `nome` | Texto | Descritivo | `nome`: nome do órgão. |
| `codTipoOrgao` | Inteiro | Descritivo | `codTipoOrgao`: código do tipo institucional. |
| `tipoOrgao` | Texto | Descritivo | `tipoOrgao`: descrição do tipo institucional. |

O órgão permite distinguir os eventos do Plenário daqueles das comissões. As vinculações dos deputados e os órgãos promotores dos eventos são representados por `Membro_Orgao` e `Evento_Orgao`.

### 2.7. Evento

**Identificador:** `idEvento`.

| Atributo | Domínio | Classificação | Origem e significado |
| --- | --- | --- | --- |
| `idEvento` | Inteiro | Identificador | `id` em `eventos-YYYY.json`. |
| `descricao` | Texto | Descritivo | `descricao`: assunto ou descrição do evento. |
| `descricaoTipo` | Texto | Descritivo | `descricaoTipo`: modalidade, como sessão deliberativa ou reunião. |
| `situacao` | Texto | Descritivo | `situacao`: condição informada, como encerrado ou cancelado. |
| `dataHoraInicio` | Data/hora | Descritivo | `dataHoraInicio`: início informado pela fonte. |
| `dataHoraFim` | Data/hora | Descritivo | `dataHoraFim`: término informado; pode estar ausente. |

Para calcular assiduidade, selecionar os eventos realizados e pertinentes ao recorte. Eventos cancelados ou apenas previstos não devem entrar automaticamente no denominador. A situação deve ser normalizada considerando as variantes presentes nos arquivos, sem depender de uma única grafia.

### 2.8. Teto_CEAP

**Identificador composto:** (`siglaUF`, `vigenciaInicio`).

| Atributo | Domínio | Classificação | Origem e significado |
| --- | --- | --- | --- |
| `siglaUF` | Texto com 2 caracteres | Parte do identificador | `siglaUF` em `tetoCEAP.json`: UF à qual se aplica o teto. |
| `vigenciaInicio` | Data | Parte do identificador | `vigenciaInicio`: início da vigência registrada. |
| `valorMensal` | Decimal monetário positivo | Descritivo | `valorMensal`: teto mensal da UF no período. |
| `origemValor` | Texto | Descritivo | `origemValor`: distingue valor publicado de valor derivado pelo grupo. |

O JSON não contém `vigenciaFim`. O fim de cada vigência pode ser **derivado** do início da próxima para a mesma UF, usando o intervalo `[vigenciaInicio, proximaVigenciaInicio)`. A última vigência vale até o limite de cobertura da análise. Não extrapolar valores para datas anteriores à primeira vigência disponível.

O [README dos dados complementares](https://github.com/Prof-Hidelberg-Ensino/bsi-fbd26-2-projeto5-atividade-parlamentar/blob/91821da/data/complementar/README.md) informa que parte dos valores foi derivada por reajuste. `origemValor` preserva essa distinção; este documento não certifica os valores derivados como tetos oficiais. Meses com mudança de vigência exigem uma regra de cálculo do teto mensal antes de calcular o percentual utilizado.

### 2.9. Periodo_Recesso

**Identificador:** `dataInicio`.

| Atributo | Domínio | Classificação | Origem e significado |
| --- | --- | --- | --- |
| `dataInicio` | Data | Identificador | `dataInicio` em `periodosRecesso.json`: primeiro dia do intervalo cadastrado. |
| `dataFim` | Data | Descritivo | `dataFim`: último dia do intervalo cadastrado. |
| `ano` | Inteiro | Descritivo | `ano`: ano de referência do registro na fonte; o intervalo pode terminar no ano seguinte. |

Usar as datas efetivamente cadastradas, com limites inclusivos, e validar `dataFim >= dataInicio`. Esses registros representam o calendário adotado pelo grupo; não comprovam, por si, a ausência de atividades extraordinárias em cada data.

## 3. Entidades fracas

### 3.1. Mandato

**Proprietária:** `Deputado`. **Identificador completo:** (`idDeputado`, `dataInicio`). No recorte do grupo, cada ocorrência representa um período contínuo em exercício.

| Atributo | Domínio | Classificação | Origem e significado |
| --- | --- | --- | --- |
| `dataInicio` | Data/hora | Discriminador | `dataHora` do registro de entrada em `deputadosHistorico.json`. |
| `dataFim` | Data/hora | Descritivo | `dataHora` da saída correspondente; ausente enquanto não houver encerramento conhecido. |
| `siglaUF` | Texto com 2 caracteres | Descritivo | `siglaUf` do histórico, normalizada para o nome usado no modelo. |

`idDeputado` é herdado do relacionamento identificador com `Deputado`. Preservar a hora disponível, em vez de truncar a chave para o dia. Aplicar a regra de entradas e saídas de `entidades.md`, filtrando a legislatura 57: o complemento também contém registros de outras legislaturas. Saídas repetidas sem nova entrada não criam novos períodos.

### 3.2. Filiacao_Partidaria

**Proprietária:** `Deputado`. **Identificador completo:** (`idDeputado`, `dataInicio`).

| Atributo | Domínio | Classificação | Origem e significado |
| --- | --- | --- | --- |
| `dataInicio` | Data/hora | Discriminador | `dataHora` do partido no início da legislatura ou da alteração de partido, em `deputadosHistorico.json`. |
| `dataFim` | Data/hora | Derivado | Início da filiação seguinte do mesmo deputado; ausente se não houver mudança posterior conhecida. |
| `siglaPartidoEpoca` | Texto | Descritivo | `siglaPartido` do registro histórico que inicia o período. Preserva a sigla observada na época. |

**Referências:** `idDeputado`, herdado do proprietário, e `idPartido`, obtido de `uriPartido`, para o relacionamento obrigatório com `Partido`.

Filtrar a legislatura 57, eliminar registros duplicados do mesmo fato e usar intervalos `[dataInicio, dataFim)`, evitando duas filiações simultâneas na fronteira de uma troca. Conflitos no mesmo instante precisam ser resolvidos pela fonte, não pela escolha arbitrária de uma linha. Ausência de partido identificável é uma pendência de carga, não uma filiação válida com partido inventado.

## 4. Entidades associativas

### 4.1. Presenca_Evento

**Identificador composto:** (`idEvento`, `idDeputado`).

| Componente | Domínio | Papel e origem |
| --- | --- | --- |
| `idEvento` | Inteiro | Identifica o evento participante da associação; `idEvento` em `eventosPresencaDeputados-YYYY.json`. |
| `idDeputado` | Inteiro | Identifica o deputado participante da associação; `idDeputado` no mesmo arquivo. |

Não possui atributo descritivo próprio necessário ao recorte. A existência do par registra a presença. `dataHoraInicio` na fonte é o início do evento, já pertencente a `Evento`; não é o horário individual de chegada do deputado. Não criar `presente = falso` a partir da falta de uma linha sem antes verificar a cobertura dos dados e se o deputado era elegível para aquele evento.

### 4.2. Membro_Orgao

**Identificador composto:** (`idOrgao`, `idDeputado`, `cargo`, `dataInicio`).

| Atributo/componente | Domínio | Papel e origem |
| --- | --- | --- |
| `idOrgao` | Inteiro | Referência identificadora; número ao final de `uriOrgao`, em `orgaosDeputados-L57.json`. |
| `idDeputado` | Inteiro | Referência identificadora; número ao final de `uriDeputado`. |
| `cargo` | Texto | Atributo próprio e parte do identificador; `cargo`, como titular, suplente ou presidente. |
| `dataInicio` | Data | Atributo próprio e parte do identificador; `dataInicio` da participação. |
| `dataFim` | Data | Atributo próprio; `dataFim`, ausente quando o término não estiver informado. |

O mesmo deputado pode ocupar mais de um cargo. Para contar eventos elegíveis, usar o conjunto de pares deputado–evento, evitando contar o evento várias vezes por cargo ou por órgão promotor. O grupo ainda precisa fixar quais cargos entram no critério de presença esperada; vínculo com a comissão não comprova convocação individual para toda reunião. Para o Plenário, seguir o critério de mandato em exercício definido nos relacionamentos.

### 4.3. Evento_Orgao

**Identificador composto:** (`idEvento`, `idOrgao`).

| Componente | Domínio | Papel e origem |
| --- | --- | --- |
| `idEvento` | Inteiro | Referência identificadora para `Evento`; `idEvento` em `eventosOrgaos-YYYY.json`. |
| `idOrgao` | Inteiro | Referência identificadora para `Orgao`; `idOrgao` no mesmo arquivo. |

Não possui atributo descritivo próprio necessário ao recorte. A sigla do órgão, repetida na fonte, fica em `Orgao`. Um evento pode possuir mais de um órgão promotor.

### 4.4. Autoria

**Identificador composto:** (`idProposicao`, `ordemAssinatura`), conforme `entidades.md`.

| Atributo/componente | Domínio | Papel e origem |
| --- | --- | --- |
| `idProposicao` | Inteiro | Referência identificadora para `Proposicao`; `idProposicao` em `proposicoesAutores-YYYY.json`. |
| `ordemAssinatura` | Inteiro positivo | Atributo próprio e parte do identificador; `ordemAssinatura`, convertido de texto numérico. |
| `idDeputado` | Inteiro | Referência obrigatória para `Deputado`; `idDeputadoAutor` na fonte. Não faz parte da chave adotada pelo grupo. |
| `proponente` | Booleano | Atributo próprio; `proponente`, normalizado de `0`/`1`, indica o proponente. |

Somente autorias de deputados identificados entram nessa associação. Nomes e referências de autores institucionais permanecem no dado bruto. Repetições do deputado em ordens de assinatura diferentes não são removidas por uma suposta chave (`idProposicao`, `idDeputado`); porém, na contagem de projetos por deputado, cada proposição deve contar uma única vez.

## 5. Atributos derivados para a análise

Os indicadores abaixo são resultados de consultas, não novas entidades nem atributos armazenados no cadastro de `Deputado`.

| Indicador | Unidade de análise | Definição |
| --- | --- | --- |
| `totalGasto` | Deputado e período | Soma de `Despesa.valorLiquido` das despesas vinculadas ao deputado no recorte. |
| `percentualCotaUtilizada` | Deputado e mês/ano | `100 × totalGastoMensal / tetoMensalAplicavel`, após definir a regra de vigência do teto e a UF do mandato. |
| `quantidadePresencas` | Deputado e período | Número de eventos distintos com registro em `Presenca_Evento`, dentro do conjunto elegível. |
| `quantidadeEventosElegiveis` | Deputado e período | Número de eventos distintos realizados e pertinentes ao mandato/vínculo do deputado, segundo o critério de cargos adotado. |
| `indicePresenca` | Deputado e período | `100 × quantidadePresencas / quantidadeEventosElegiveis`. Sem eventos elegíveis, o índice é indefinido, não zero. |
| `emRecesso` | Despesa | Verdadeiro se a data de emissão pertencer a um intervalo de `Periodo_Recesso`; desconhecido quando não houver data suficiente. |
| `quantidadePLsConvertidos` | Deputado e recorte definido | Contagem distinta de PLs de sua autoria com `idSituacao = 1140` no snapshot analisado. |
| `custoMedioPorPL` | Deputado e recorte definido | `totalGasto / quantidadePLsConvertidos`, com numerador e denominador compatíveis com o critério temporal escolhido. Sem PL convertido, o valor é indefinido. |

O percentual acima de 90% é um critério analítico do projeto; não comprova irregularidade. O custo médio é uma razão descritiva, não o custo causal de produzir uma lei. Em resultados para toda a Câmara, coautorias exigem uma regra de atribuição para não multiplicar a mesma proposição pelo número de autores.

## 6. Regras comuns para o DER e o dicionário

1. **Ausências:** admitir dados descritivos ausentes quando a fonte não os fornecer. Identificadores não podem ser vazios. Um dado desconhecido não deve receber um valor fictício para satisfazer uma restrição.
2. **Documentos:** CPF/CNPJ são textos; remover máscaras sem perder zeros iniciais. Valores malformados exigem validação, sem preenchimento automático de dígitos.
3. **Datas:** preservar a precisão da fonte. `dataFim` ausente significa ausência de término conhecido, limitada pela data de coleta, e não vigência comprovada para qualquer data futura. Para membros de órgãos, confirmar a convenção do último dia antes de implementar a consulta temporal.
4. **Ligações temporais:** despesa com mandato, filiação, teto e recesso é resolvida por data, como definido em `relacionamentos.md`. Não acrescentar chaves estrangeiras para essas ligações por intervalo. Mês/ano de competência não substitui um dia de emissão desconhecido.
5. **Duplicidades:** consolidar páginas e anos respeitando os identificadores definidos. Uma repetição de `idDocumento` não prova despesa duplicada. Na carga, registrar rejeições e referências ausentes para que a cobertura da análise possa ser avaliada.
6. **Recorte:** não incluir votações nominais, profissões, frentes ou redes sociais; essas informações não são necessárias às três perguntas atuais. Voto registrado e presença em evento são medidas diferentes.
7. **Representação conceitual:** sublinhar identificadores; usar a notação de discriminador nas entidades fracas e de atributo derivado nos indicadores que forem representados. Nas associações, desenhar os atributos próprios junto ao relacionamento/entidade associativa conforme a notação escolhida pelo grupo. Não é necessário criar um atributo multivalorado “lista de eventos” ou “lista de partidos” em `Deputado`, pois essas ocorrências já são modeladas por relacionamentos.

## 7. Fontes utilizadas

* [Entidades do modelo, versão consultada](https://github.com/Prof-Hidelberg-Ensino/bsi-fbd26-2-projeto5-atividade-parlamentar/blob/91821da/docs/entidades.md).
* [Relacionamentos do modelo, versão consultada](https://github.com/Prof-Hidelberg-Ensino/bsi-fbd26-2-projeto5-atividade-parlamentar/blob/91821da/docs/relacionamentos.md).
* [Dados complementares e referências de coleta](https://github.com/Prof-Hidelberg-Ensino/bsi-fbd26-2-projeto5-atividade-parlamentar/blob/91821da/data/complementar/README.md): detalhes e histórico dos deputados, presenças, órgãos dos eventos, teto e recesso.
* JSONs de `data/raw/Deputados/`, `data/raw/Despesas/`, `data/raw/Proposicoes/`, `data/raw/Orgaos/` e `data/raw/Eventos/`, conferidos na cópia local do projeto.

As classificações e os domínios deste documento são decisões de modelagem propostas para o recorte. A escolha de tamanhos de campos, tipos SQL e restrições físicas fica para o dicionário e a implementação relacional.
