# Fase 01: Análise Preliminar, Modelo Conceitual e Qualidade de Dados

**Projeto:** Modelagem Relacional e Análise Integrada dos Dados Abertos da Câmara dos Deputados (2023–2026)
**Disciplina:** Fundamentos de Banco de Dados (FBD) - Dados amostrais escolhidos para a análise inicial. (Ultimo mandato)

> **Versão corrigida (2ª VA).** O original, sem alterações, está em [docs/1va/phase01/relatorio.md](../../1va/phase01/relatorio.md). Correções:
>
> * **Seção 5, Subtema 1, primeira pergunta:** "reuniões e votações" passou a "eventos (sessões do Plenário e reuniões dos órgãos)". Os votos individuais não estão na base (Problema 1, seção 4.1), então a pergunta mede a presença registrada em eventos, como já fazia o modelo da fase 2.

---

# 1. Fluxo do Trabalho

O desenvolvimento do projeto foi estruturado seguindo a as etapas:

* Divisão de tarefas: Distribuição inicial das atividades entre os membros da equipe.

* Coleta de dados: Levantamento das informações na base de dados abertos da Câmara dos Deputados (fornecida pelo professor), com o auxílio da inteligência artificial Google Gemini (https://share.gemini.google/Kz7CbdnzPRCG).

* Análise individual: Avaliação independente dos dados por cada integrante, com o objetivo de otimizar a identificação de erros e diversificar os insights.

* Alinhamento da equipe: Discussões realizadas via WhatsApp, devido às diferentes disponibilidades de horário, para definir o escopo da análise e chegar a um consenso.

* Consolidação: Elaboração da apresentação final contemplando a temática e os resultados obtidos.

# 2 Divisão de responsabilidades 

* Andrei & Guilherme - Scripts de Extração e Engenharia de Dados

* Guilherme - Diagnóstico de Integridade e Dicionário de Dados

* Murillo & Gabrielle - Redação do Relatório e Documentação

* João Victor - Elaboração do Pitch e Apresentação

# 3. Levantamento dos Dados e Dicionário Inicial

## 3.1. Análise dos Arquivos/Endpoints e Relações entre as Entidades

A base de dados é composta por arquivos estáticos extraídos nos formatos CSV e JSON a partir da API de Dados Abertos da Câmara dos Deputados (https://dadosabertos.camara.leg.br/swagger/api.html), abrangendo a 57ª Legislatura (2023 a 2026). 

> Os dados em CSV foram baixados apenas a título de comparação, mas para o projeto, serão adotados os dados em formato JSON, pela facilidade que apresentão na estrutura deles. 

As principais relações conceituais presentes no produto de dados estruturam-se da seguinte forma:

* **Deputado:** Ator central que gera **Despesas da Cota (CEAP)** e solicita ressarcimento, assina a autoria e relatoria de **Proposições**, ocupa cargos regimentais em **Órgãos** da Câmara, coordena ou adere a **Frentes Parlamentares** e possui um **Histórico Profissional** de ocupações prévias.
* **Proposição:** Matéria legislativa que recebe classificação por **Temas** pertinentes. Além da autoria individual do parlamentar, pode ter autoria institucional colegiada e tramitar sob a apreciação dos **Órgãos**.
* **Órgão (Comissões e Mesa Diretora):** Colegiado responsável por promover, convocar e realizar os **Eventos** institucionais (como reuniões e audiências públicas).
* **Partido:** Entidade conceitual (registrada fisicamente nos arquivos apenas como um atributo textual denormalizado) que atua no vínculo de filiação com o deputado e na alocação de **Despesas da Cota (CEAP)** para lideranças partidárias.
* **Legislatura:** Ciclo temporal (quadriênio) que circunscreve e formaliza o exercício dos mandatos, a vigência das frentes parlamentares e o período de apresentação das proposições.

---

## 3.2. Dicionário de Dados Inicial das Entidades

Abaixo está o detalhamento descritivo das entidades principais e de seus respectivos atributos presentes na base. 

> *Nota: Atributos cujos códigos regimentais internos ou pesos estatísticos não constam explicitamente na documentação pública aberta da Câmara estão formalmente apontados como não documentados.*

### 1. Entidade `Deputado` (`deputados.csv / .json`)
* `id` (*Inteiro*): Chave primária natural numérica que identifica univocamente o parlamentar em todo o portal da Câmara.
* `uri` (*Texto/URL*): Endereço do recurso individual do deputado na API REST.
* `nome` (*Texto*): Nome parlamentar usual registrado para votação e identificação pública.
* `nomeCivil` (*Texto*): Nome completo de registro civil de nascimento.
* `siglaSexo` (*Texto de 1 caractere*): Sexo biológico declarado (`M` para masculino, `F` para feminino).
* `cpf` (*Texto*): Cadastro de Pessoa Física do deputado (geralmente mantido vazio ou protegido por política de privacidade).
* `dataNascimento` (*Data AAAA-MM-DD*): Data oficial de nascimento.
* `dataFalecimento` (*Data AAAA-MM-DD*): Data de óbito (nulo para parlamentares vivos).
* `ufNascimento` (*Texto de 2 caracteres*): Sigla do estado brasileiro onde o parlamentar nasceu.
* `municipioNascimento` (*Texto*): Cidade de nascimento para análise geográfica de origem.
* `idLegislaturaInicial` / `idLegislaturaFinal` (*Inteiro*): Primeira e última legislatura em que o deputado exerceu mandato.

### 2. Entidade `Profissao_Deputado` (`deputadosProfissoes.csv / .json`)
* `id` (*Inteiro*): Identificador do deputado associado.
* `codTipoProfissao` (*Inteiro*): Código numérico da categoria profissional.
* `titulo` (*Texto*): Nome por extenso da profissão declarada (ex: Advogado, Médico, Professor).
* `dataHora` (*Texto/Data*): Registro temporal do cadastro profissional.

### 3. Entidade `Ocupacao_Deputado` (`deputadosOcupacoes.csv / .json`)
* `id` (*Inteiro*): Identificador do deputado associado.
* `titulo` (*Texto*): Cargo ou função ocupada pelo parlamentar antes ou durante a vida pública.
* `entidade` (*Texto*): Nome da instituição, empresa, órgão público ou sindicato onde exerceu a ocupação.
* `entidadeUF` / `entidadePais` (*Texto*): Localização geográfica da entidade empregadora.
* `anoInicio` / `anoFim` (*Inteiro*): Período temporal de exercício da atividade.

### 4. Entidade `Despesa_CEAP` (`Ano-YYYY.csv`)
* `ideDocumento` (*Inteiro*): Identificador único do documento fiscal dentro do sistema de prestação de contas.
* `nuDeputadoId` / `ideCadastro` (*Inteiro*): Identificador numérico do deputado beneficiário do ressarcimento.
* `txNomeParlamentar` (*Texto*): Nome parlamentar ou sigla da liderança partidária responsável pelo gasto.
* `sgPartido` (*Texto*): Sigla do partido político ao qual o parlamentar estava filiado na data da despesa.
* `sgUF` (*Texto*): Estado eleitoral de representação do deputado.
* `numSubCota` (*Inteiro*): Código da subcota orçamentária regimental (ex: 1 = Escritório; 3 = Combustível; 5 = Divulgação; 9 = Passagens; 120 = Consultorias).
* `txtDescricao` (*Texto*): Descrição textual da categoria de despesa.
* `numEspecificacaoSubCota` / `txtDescricaoEspecificacao` (*Inteiro / Texto*): Subdivisão interna de detalhamento da despesa quando aplicável.
* `txtFornecedor` (*Texto*): Razão Social ou Nome Fantasia da empresa/prestador contratado.
* `txtCNPJCPF` (*Texto*): CNPJ ou CPF do fornecedor recebedor do pagamento.
* `txtNumero` (*Texto*): Número da nota fiscal, recibo ou bilhete de embarque.
* `indTipoDocumento` (*Inteiro*): Indicador do tipo de comprovante (*Significado interno de cada código 0, 1, 4 não detalhado na documentação pública; refere-se à tipologia de notas/recibos fiscais*).
* `datEmissao` (*Data e Hora ISO-8601*): Momento de emissão da nota fiscal pelo fornecedor.
* `vlrDocumento` (*Decimal*): Valor nominal bruto constante no comprovante fiscal.
* `vlrGlosa` (*Decimal*): Parcela do valor indeferida pela auditoria interna e não ressarcida ao parlamentar.
* `vlrLiquido` (*Decimal*): Valor financeiro real transferido pela Câmara para ressarcir a despesa.
* `numMes` / `numAno` (*Inteiro*): Mês e ano de competência financeira do gasto.
* `numParcela` (*Inteiro*): Identificador da parcela no caso de pagamentos fracionados.
* `numLote` / `numRessarcimento` (*Inteiro*): Códigos internos de controle contábil da tesouraria da Câmara.
* `vlrRestituicao` / `datPagamentoRestituicao` (*Decimal / Data*): Registro de devolução voluntária de verbas à Câmara.
* `urlDocumento` (*Texto/URL*): Endereço web para consulta visual da nota fiscal digitalizada.

### 5. Entidade `Proposicao` (`proposicoes-YYYY.csv`)
* `id` (*Inteiro*): Identificador único da proposição legislativa.
* `uri` (*Texto/URL*): Endereço permanente da matéria na API.
* `siglaTipo` (*Texto*): Sigla regimental da matéria (ex: `PL`, `PEC`, `PLP`, `MPV`, `PDL`, `RIC`).
* `descricaoTipo` (*Texto*): Descrição por extenso (ex: Projeto de Lei, Proposta de Emenda à Constituição).
* `numero` (*Inteiro*): Número sequencial oficial da proposição dentro do ano.
* `ano` (*Inteiro*): Ano em que a proposição foi protocolada.
* `ementa` (*Texto Longo*): Resumo oficial do teor da proposta legislativa.
* `ementaDetalhada` (*Texto Longo*): Descrição minuciosa dos objetivos técnicos do projeto (frequentemente vazio).
* `keywords` (*Texto Longo*): Termos de indexação temática separados por vírgula.
* `dataApresentacao` (*Data e Hora ISO-8601*): Momento exato em que a matéria foi protocolada na Mesa Diretora.
* `ultimoStatus_descricaoSituacao` (*Texto*): Situação regimental consolidada (ex: Tramitando, Arquivada, Transformada em Norma Jurídica).
* `ultimoStatus_uriRelator` (*Texto/URL*): Link do parlamentar designado como relator do parecer mais recente.
* `ultimoStatus_siglaOrgao` / `ultimoStatus_uriOrgao` (*Texto*): Órgão onde a matéria se encontra em análise.
* `ultimoStatus_sequencia` (*Inteiro*): Sequencial de tramitação (*Controle interno da cronologia regimental da Câmara*).
* `ultimoStatus_idTipoTramitacao` / `ultimoStatus_idSituacao` (*Inteiro*): Códigos numéricos de catalogação interna de procedimentos legislativos.

### 6. Entidade `Autoria_Proposicao` (`proposicoesAutores-YYYY.csv`)
* `idProposicao` (*Inteiro*): Identificador da matéria legislativa associada.
* `idDeputadoAutor` (*Inteiro*): Identificador do parlamentar autor (nulo quando o autor for órgão colegiado ou poder externo).
* `uriAutor` (*Texto/URL*): Endereço do autor no portal.
* `tipoAutor` / `codTipoAutor` (*Texto / Inteiro*): Descrição se o autor é Deputado, Órgão do Poder Legislativo, Poder Executivo ou Iniciativa Popular.
* `nomeAutor` (*Texto*): Nome por extenso do parlamentar ou instituição proponente.
* `siglaPartidoAutor` / `siglaUFAutor` (*Texto*): Partido e estado do deputado no instante em que assinou o projeto.
* `ordemAssinatura` (*Inteiro*): Posição ordinal da assinatura no documento formal.
* `proponente` (*Inteiro 0 ou 1*): Flag booleana indicando se é o autor principal (`1`) ou se apenas aderiu como coautor (`0`).

### 7. Entidade `Tema_Proposicao` (`proposicoesTemas-YYYY.csv`)
* `uriProposicao` (*Texto/URL*): Endereço da matéria legislativa classificada.
* `codTema` (*Inteiro*): Código numérico da área temática segundo taxonomia regimental.
* `tema` (*Texto*): Descrição por extenso da área temática (ex: *Saúde*, *Educação*, *Previdência e Assistência Social*).
* `relevancia` (*Inteiro*): Indicador numérico atribuído à classificação (*Métrica interna de ponderação temática da Câmara; na maioria das extrações consta preenchido como 0*).

### 8. Entidade `Orgao` (`orgaos.csv`)
* `idOrgao` / `uri` (*Inteiro / URL*): Identificador único e endereço permanente do colegiado.
* `sigla` (*Texto*): Sigla oficial do órgão (ex: `CCJC`, `CFT`, `MESA`).
* `nome` (*Texto*): Nome por extenso da comissão ou conselho deliberativo.
* `tipoOrgao` / `codTipoOrgao` (*Texto / Inteiro*): Classificação institucional (Comissão Permanente, Comissão Especial, Mesa Diretora, CPI).
* `descricaoSituacao` (*Texto*): Estado operacional do colegiado (*Ativa*, *Extinta*).

### 9. Entidade `Membro_Orgao` (`orgaosDeputados-L57.csv`)
* `uriOrgao` (*Texto/URL*): Referência ao órgão colegiado.
* `uriDeputado` (*Texto/URL*): Referência ao parlamentar designado.
* `cargo` (*Texto*): Função regimental desempenhada (*Presidente*, *1º Vice-Presidente*, *Titular*, *Suplente*).
* `dataInicio` (*Data AAAA-MM-DD*): Data em que o parlamentar assumiu a cadeira no colegiado.
* `dataFim` (*Data AAAA-MM-DD*): Data em que cessou a atuação (string vazia se o vínculo estiver em vigor).

### 10. Entidade `Frente_Parlamentar` (`frentes.csv`)
* `id` (*Inteiro*): Identificador único da frente suprapartidária.
* `titulo` (*Texto*): Denominação formal da causa apoiada.
* `idLegislatura` (*Inteiro*): Legislatura em que a frente foi instalada.
* `coordenador_id` (*Inteiro*): Identificador do parlamentar líder e coordenador geral.

### 11. Entidade `Membro_Frente` (`frentesDeputados.csv`)
* `id` (*Inteiro*): Identificador da frente parlamentar associada.
* `deputado_.id` (*Inteiro*): Identificador do parlamentar participante.
* `deputado_.titulo` (*Texto*): Função desempenhada na frente (*Coordenador*, *Membro*).
* `deputado_.codTitulo` (*Inteiro*): Código interno da função (*Regra de domínio não documentada abertamente; ex: 14 representa Coordenador*).
* `dataInicio` / `dataFim` (*Data*): Período formal de participação.

### 12. Entidade `Evento` (`eventos-YYYY.csv`)
* `id` (*Inteiro*): Identificador do evento deliberativo ou solene.
* `descricaoTipo` (*Texto*): Modalidade do evento (*Audiência Pública*, *Reunião Deliberativa*, *Sessão Extraordinária*).
* `dataHoraInicio` / `dataHoraFim` (*Data e Hora ISO-8601*): Horários programados para abertura e término da sessão.
* `situacao` (*Texto*): Condição de realização (*Encerrada*, *Cancelada*, *Convocada*).
* `localCamara.nome` (*Texto*): Plenário, anexo ou sala de reuniões onde ocorreu o evento.

---

# 4. Análise Preliminar

## 4.1. Problemas Encontrados na Estrutura dos Dados e Impacto em Pesquisas Futuras

Ao realizar uma avaliação da integridade referencial, completude e consistência das tabelas brutas, foram mapeados problemas estruturais que impactam diretamente futuras consultas analíticas e regras de negócii:

### Problema 1: Impossibilidade de Localizar os Votos dos Parlamentares Diretamente na Base
* **Descrição do Problema:** A base de dados disponível contém os projetos protocolados (`proposicoes-YYYY.csv`) e a situação final da matéria (`ultimoStatus_descricaoSituacao`), bem como seus relatores e autores. Entretanto, **o registro de votos individuais nominais (se o deputado votou Sim, Não, Abstenção ou Obstrução em plenário ou em comissões) inexiste por completo nesses arquivos**.
* **Causa Estrutural:** Na arquitetura de dados da Câmara, votações nominais pertencem a um domínio à parte (`votacoes` e `votacoesVotos`), que não foi incluído neste lote baixado. O problema está em como a Câmara fornece esses dados que é sob demanda, como cada votação pode ter mais de 500 votos e cada proposição pode ser votada mais de uma vez, os dados não ficam disponiveis para a consulta da mesma forma que os demais foram obtidos.
* **Impacto em Pesquisas Futuras:** Consultas analíticas que busquem cruzar *"Fidelidade partidária em votações"*, *"Deputados que votaram contra ou a favor de determinada pauta temática"* ou *"Correlação entre gastos da CEAP e votos em matérias de interesse governamental"* são tecnicamente impossíveis de responder sem a inclusão de bases externas de votações nominais.

### Problema 2: Chaves Nulas na Autoria de Proposições
* **Descrição do Problema:** Na tabela `proposicoesAutores-YYYY.csv`, o atributo `idDeputadoAutor` vem nulo ou vazio em muitas linhas. Nos arquivos JSON isso é refletido no atributo faltante em váiras proposições. Isso ocorre porque o autor da proposição não é necessariamente uma pessoa física cadastrada em `Deputado`, mas sim uma comissão colegiada, a Mesa Diretora, o Senado Federal ou o Poder Executivo.
* **Exemplo Concreto:** Na proposição de ID `2646110`, a autoria é atribuída ao `"Senado Federal"`, com `tipoAutor = 'Órgão do Poder Legislativo'`, deixando `idDeputadoAutor` inteiramente vazio.
* **Impacto em Pesquisas Futuras:** Se o banco de dados aplicar uma chave estrangeira simples (`FOREIGN KEY (idDeputadoAutor) REFERENCES Deputado(id)`), a inserção de matérias propostas por órgãos institucionais causará erro de integridade referencial. Além disso, consultas com `INNER JOIN` entre autoria e deputados descartarão silenciosamente propostas legislativas legítimas originadas por comissões ou pelo Senado.

### Problema 3: Anacronismo por Denormalização de Partido e UF
* **Descrição do Problema:** Os arquivos de despesas e proposições armazenam textualmente os atributos `sgPartido` e `sgUF`. No decorrer do mandato, parlamentares mudam frequentemente de agremiação política (janelas partidárias ou fusões de partidos, como PSL e DEM formando União Brasil; PTB e Patriota formando PRD).
* **Exemplo Concreto:** Um deputado que se desfiliou do Partido X e migrou para o Partido Y no meio de 2024 teve despesas executadas em 2023 sob a sigla X.
* **Impacto em Pesquisas Futuras:** Uma pesquisa que filtra despesas por partido transferirá retroativamente gastos antigos para a nova agremiação, falseando pesquisas de controle orçamentário partidário. A solução exige uma tabela temporal de filiações baseada em intervalos de datas.

### Problema 4: Inconsistências e impossibilidades lógicas
* **Descrição do Problema:** Alguns atributos possuem valores que decorrem de passagem de tempo atribuidos como um valor anterior.
* **Exemplo Concreto:** ![Exemplo de erro temporal](exemplo.png) No documento JSON: deputados.json Linhas: 98701 e 98702
* **Impacto em Pesquisas Futuras:** Inconsistências temporais, como datas de nascimento posteriores à de falecimento, invalidam cálculos e análises estatísticas, provocam erros em consultas condicionais e causam falhas de integridade ao tentar aplicar restrições em SGBDs relacionais.

---

## 4.2. Identificação Preliminar das Entidades

### A. Entidades Presentes nos Dados
A base de dados física compõe-se das seguintes tabelas/entidades existentes nativamente nos arquivos:

1. **`Deputados`:** Cadastro geral contendo os dados biográficos e parlamentares das pessoas físicas (identificação civil, nome parlamentar, gênero, nascimento, óbito, naturalidade e legislaturas de exercício).
2. **`Ocupações dos Deputados`:** Histórico de empregos, funções públicas e instituições preexistentes ou paralelas declaradas pelos parlamentares.
3. **`Profissões dos Deputados`:** Relação de títulos e categorias profissionais declaradas pelos deputados.
4. **`Despesas da Cota (CEAP)`:** Lançamentos contábeis individuais de comprovantes e notas fiscais ressarcidas pela cota parlamentar (fornecedores, valores brutos, glosas e valores líquidos).
5. **`Proposições Legislativas`:** Registro das matérias legislativas (projetos de lei, emendas e requerimentos), com tipo de matéria, número, ano, ementa, data de protocolo e situação da tramitação.
6. **`Autores das Proposições`:** Estrutura física que registra a autoria, coautoria e proponente principal de cada proposição.
7. **`Temas das Proposições`:** Estrutura física que registra os códigos e denominações das áreas temáticas atribuídas às proposições.
8. **`Órgãos da Câmara`:** Cadastro das comissões permanentes, especiais, comissões de inquérito e Mesa Diretora.
9. **`Membros dos Órgãos`:** Relação física de parlamentares que ocupam cadeiras em cada órgão colegiado, com indicação de cargo e período de vigência.
10. **`Frentes Parlamentares`:** Cadastro oficial e denominação das frentes temáticas formalizadas.
11. **`Membros das Frentes`:** Relação física de adesão dos parlamentares signatários e suas funções dentro de cada frente.
12. **`Eventos da Câmara`:** Agenda oficial de audiências públicas, reuniões deliberativas e sessões da Casa.
13. **`Legislaturas`:** Delimitação dos períodos quadrienais regimentais dos mandatos parlamentares.
14. **`Mesas das Legislaturas`:** Composição histórica dos membros da Mesa Diretora por legislatura.
15. **`Grupos Parlamentares`:** Cadastro de grupos bilaterais de cooperação interparlamentar.
16. **`Membros de Grupos Parlamentares`:** Parlamentares participantes de cada grupo internacional.
17. **`Histórico de Grupos Parlamentares`:** Registro cronológico de alterações operacionais dos grupos.


### B. Relações Entre os Arquivos Físicos
Conforme os dados brutos se encontram estruturados, as ligações ocorrem da seguinte forma:
* **`Deputados` conecta-se a:** `Despesas` (via identificador do deputado), `Autores das Proposições` (via ID do deputado autor), `Membros dos Órgãos` (via URI do deputado), `Membros das Frentes` (via ID do deputado signatário) e `Ocupações/Profissões` (via ID do parlamentar).
* **`Proposições` conecta-se a:** `Autores das Proposições` (via ID da proposição) e `Temas das Proposições` (via URI/ID da proposição).
* **`Órgãos` conecta-se a:** `Membros dos Órgãos` (via URI do órgão) e `Eventos` (via órgão promotor).
* **`Frentes Parlamentares` conecta-se a:** `Membros das Frentes` (via ID da frente).
* **`Grupos Parlamentares` conecta-se a:** `Membros de Grupos` e `Histórico de Grupos` (via ID do grupo).
* **`Legislaturas` conecta-se a:** `Deputados`, `Frentes` e `Mesas das Legislaturas` (via identificador da legislatura).

---
# 5. Análise e Viabilidade de Cada Subtema

### Subtema 1: Auditoria da Cota Parlamentar vs. Produção dos Deputados (ESCOLHIDO)
* **Objetivo:** Comparar os gastos do dinheiro público (reembolsos da Cota Parlamentar - CEAP) com a presença dos deputados e os projetos de lei que eles criaram.
* **Tabelas Utilizadas:** `Deputado`, `Despesa_CEAP`, `Proposicao`, `Autoria_Proposicao` e `Evento`.
* **Perguntas Principais:**
  * *Gastos vs. Presença:* Deputados que gastam quase toda a cota são os que menos frequentam os eventos (sessões do Plenário e reuniões dos órgãos)?
  * *Empresas Suspeitas:* Quais empresas recebem pagamentos de vários deputados diferentes, principalmente durante os recessos?
  * *Custo por Projeto:* Quanto dinheiro da cota é gasto, em média, para aprovar uma lei?
* **Análise dos Dados e Desafios:** 
  * A base possui informações detalhadas de notas fiscais, empresas, CNPJs e valores pagos (`vlrLiquido`, `vlrGlosa`).
  * *Desafio 1:* Resolver casos em que o autor do projeto não é um deputado (projetos vindos do Senado ou do Executivo).
  * *Desafio 2:* Organizar o histórico de deputados que mudaram de partido durante o mandato.

---

### Subtema 2: Fidelidade Partidária e Votações (DESCARTADO)
* **Objetivo:** Medir a divisão dentro dos partidos e identificar deputados que votaram contra a orientação da sua bancada.
* **Tabelas Necessárias:** `Deputado`, `Partido`, `Votacao` e `Voto_Parlamentar`.
* **Problemas Técnicos Encontrados:**
  * *Falta de Dados:* Os arquivos baixados não trazem os votos individuais dos deputados (`votacoesVotos`).
  * *Coleta Difícil:* Para pegar esses votos, seria preciso fazer centenas de buscas extras na API da Câmara.
  * *Inviável no Prazo:* Buscar esses dados na hora deixaria o sistema lento e não daria tempo de entregar o projeto.

---

### Subtema 3: Tempo de Projetos nas Comissões (DESCARTADO)
* **Objetivo:** Medir quanto tempo os projetos ficam parados nas comissões e quantos são arquivados.
* **Tabelas Utilizadas:** `Proposicao`, `Orgao` (Comissões) e `Membro_Orgao`.
* **Motivo do Descarte:**
  * *Pouco Impacto Social:* Apesar de os dados estarem disponíveis, o tema analisa apenas a burocracia interna da Câmara.
  * *Sem Dados Financeiros:* Não permite cruzar o trabalho do deputado com os custos que ele gera para a sociedade.

---