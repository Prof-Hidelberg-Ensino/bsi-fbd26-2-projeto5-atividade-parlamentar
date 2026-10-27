# Dicionário Conceitual de Dados

| Atributo | Descrição | Tipo de Dado | Restrições | Observações |
|---|---|---|---|---|
| **Deputado.idDeputado** | Identificador do deputado | Inteiro | Não pode ser nulo; identificador | Número obtido da URI do deputado |
| Deputado.nome | Nome parlamentar | Texto | Pode ser nulo | Nome utilizado para exibição |
| Deputado.nomeCivil | Nome civil do parlamentar | Texto | Pode ser nulo | Nome civil informado na fonte |
| Deputado.cpf | CPF do deputado | Texto com 11 dígitos | Pode ser nulo | Pode ser identificador alternativo; preservar zeros iniciais |
| **Partido.idPartido** | Identificador do partido | Inteiro | Não pode ser nulo; identificador | Número obtido da URI do partido |
| Partido.siglaPartido | Sigla do partido | Texto | Pode ser nulo | Sigla observada no período histórico |
| **Fornecedor.cnpjCPF** | Documento de identificação do fornecedor | Texto com 11 ou 14 dígitos | Não pode ser nulo para identificação | CPF ou CNPJ sem máscara |
| Fornecedor.nomeFornecedor | Nome ou razão social do fornecedor | Texto | Pode ser nulo | Nome informado na despesa |
| **Despesa.idDespesa** | Identificador do lançamento da despesa | Inteiro | Não pode ser nulo; identificador | Gerado na carga |
| Despesa.idDocumento | Código do comprovante | Inteiro | Pode ser nulo | Pode ser repetido |
| Despesa.numeroDocumento | Número da nota ou comprovante | Texto | Pode ser nulo | Número informado pela fonte |
| Despesa.tipoDocumento | Tipo do comprovante | Texto | Pode ser nulo | Código preservado da fonte |
| Despesa.dataEmissao | Data de emissão do comprovante | Data/hora | Pode ser nulo | Data e hora informadas |
| Despesa.mes | Mês de competência | Inteiro | Valores de 1 a 12 | Não necessariamente corresponde ao mês da emissão |
| Despesa.ano | Ano de competência | Inteiro | Pode ser nulo | Ano informado pela fonte |
| Despesa.numeroSubCota | Código da categoria do gasto | Inteiro | Pode ser nulo | Código da subcota |
| Despesa.descricao | Descrição da categoria de gasto | Texto | Pode ser nulo | Descrição informada pela fonte |
| Despesa.valorDocumento | Valor bruto da despesa | Decimal monetário | Pode ser nulo | Valor informado na fonte |
| Despesa.valorGlosa | Valor glosado | Decimal monetário | Pode ser nulo | Valor informado pela fonte |
| Despesa.valorLiquido | Valor líquido da despesa | Decimal monetário | Pode ser nulo | Usado nas agregações de gastos |
| Despesa.parcela | Indicação da parcela | Inteiro | Pode ser nulo | Conforme informação da fonte |
| Despesa.urlDocumento | Endereço do comprovante | Texto/URL | Pode ser nulo | Disponível quando informado |
| **Proposicao.idProposicao** | Identificador da proposição | Inteiro | Não pode ser nulo; identificador | ID informado pela fonte |
| Proposicao.siglaTipo | Tipo da proposição | Texto | Pode ser nulo | Permite identificar PL |
| Proposicao.numero | Número da proposição | Inteiro | Pode ser nulo | Numeração informada |
| Proposicao.ano | Ano da proposição | Inteiro | Pode ser nulo | Ano de identificação |
| Proposicao.ementa | Resumo da proposição | Texto | Pode ser nulo | Conteúdo resumido |
| Proposicao.dataApresentacao | Data de apresentação | Data/hora | Pode ser nulo | Momento informado pela fonte |
| Proposicao.idSituacao | Identificador da situação | Inteiro | Pode ser nulo | Situação mais recente disponível |
| Proposicao.descricaoSituacao | Descrição da situação | Texto | Pode ser nulo | Descrição do status |
| Proposicao.dataUltimoStatus | Data do último status | Data/hora | Pode ser nulo | Data do registro de situação |
| **Orgao.idOrgao** | Identificador do órgão | Inteiro | Não pode ser nulo; identificador | Número obtido da URI |
| Orgao.sigla | Sigla do órgão | Texto | Pode ser nulo | Sigla do órgão |
| Orgao.nome | Nome do órgão | Texto | Pode ser nulo | Nome do órgão |
| Orgao.codTipoOrgao | Código do tipo de órgão | Inteiro | Pode ser nulo | Código institucional |
| Orgao.tipoOrgao | Tipo do órgão | Texto | Pode ser nulo | Descrição do tipo institucional |
| **Evento.idEvento** | Identificador do evento | Inteiro | Não pode ser nulo; identificador | ID informado pela fonte |
| Evento.descricao | Descrição do evento | Texto | Pode ser nulo | Assunto ou descrição do evento |
| Evento.descricaoTipo | Tipo do evento | Texto | Pode ser nulo | Modalidade do evento |
| Evento.situacao | Situação do evento | Texto | Pode ser nulo | Ex.: encerrado ou cancelado |
| Evento.dataHoraInicio | Início do evento | Data/hora | Pode ser nulo | Data e hora informadas |
| Evento.dataHoraFim | Término do evento | Data/hora | Pode ser nulo | Pode não estar disponível |
| **Teto_CEAP.siglaUF** | Unidade Federativa do teto | Texto com 2 caracteres | Não pode ser nulo; parte da chave | Parte do identificador composto |
| **Teto_CEAP.vigenciaInicio** | Início da vigência | Data | Não pode ser nulo; parte da chave | Parte do identificador composto |
| Teto_CEAP.valorMensal | Valor mensal do teto | Decimal monetário | Valor positivo | Teto mensal da UF |
| Teto_CEAP.origemValor | Origem do valor | Texto | Pode ser nulo | Diferencia valor publicado de valor derivado |
| **Periodo_Recesso.dataInicio** | Início do período de recesso | Data | Não pode ser nulo; identificador | Primeiro dia do intervalo |
| Periodo_Recesso.dataFim | Fim do período de recesso | Data | Pode ser nulo | Último dia do intervalo |
| Periodo_Recesso.ano | Ano de referência | Inteiro | Pode ser nulo | O intervalo pode terminar no ano seguinte |
| **Mandato.dataInicio** | Início do período de mandato | Data/hora | Não pode ser nulo; discriminador | Parte da identificação junto ao deputado |
| Mandato.dataFim | Fim do período de mandato | Data/hora | Pode ser nulo | Término desconhecido quando ausente |
| Mandato.siglaUF | UF de representação | Texto com 2 caracteres | Pode ser nulo | UF registrada no histórico |
| **Filiacao_Partidaria.dataInicio** | Início da filiação partidária | Data/hora | Não pode ser nulo; discriminador | Início da filiação ou alteração partidária |
| Filiacao_Partidaria.dataFim | Fim da filiação | Data/hora | Pode ser nulo; derivado | Início da filiação seguinte |
| Filiacao_Partidaria.siglaPartidoEpoca | Sigla do partido na época | Texto | Pode ser nulo | Preserva a sigla histórica |
| **Presenca_Evento.idEvento** | Identificador do evento | Inteiro | Não pode ser nulo; parte da chave composta | Referência para Evento |
| **Presenca_Evento.idDeputado** | Identificador do deputado | Inteiro | Não pode ser nulo; parte da chave composta | Referência para Deputado |
| **Membro_Orgao.idOrgao** | Identificador do órgão | Inteiro | Não pode ser nulo; parte da chave | Referência para Órgão |
| **Membro_Orgao.idDeputado** | Identificador do deputado | Inteiro | Não pode ser nulo; parte da chave | Referência para Deputado |
| **Membro_Orgao.cargo** | Cargo ocupado | Texto | Não pode ser nulo; parte da chave | Ex.: titular, suplente ou presidente |
| **Membro_Orgao.dataInicio** | Início da participação | Data | Não pode ser nulo; parte da chave | Data de início |
| Membro_Orgao.dataFim | Fim da participação | Data | Pode ser nulo | Término da participação |
| **Evento_Orgao.idEvento** | Identificador do evento | Inteiro | Não pode ser nulo; parte da chave | Referência para Evento |
| **Evento_Orgao.idOrgao** | Identificador do órgão | Inteiro | Não pode ser nulo; parte da chave | Referência para Órgão |
| **Autoria.idProposicao** | Identificador da proposição | Inteiro | Não pode ser nulo; parte da chave | Referência para Proposição |
| **Autoria.ordemAssinatura** | Ordem da assinatura | Inteiro positivo | Não pode ser nulo; parte da chave | Ordem da assinatura do autor |
| Autoria.idDeputado | Identificador do deputado autor | Inteiro | Não pode ser nulo | Referência para Deputado |
| Autoria.proponente | Indica se é proponente | Booleano | Pode ser nulo | Normalizado de 0/1 |
| **totalGasto** | Total gasto pelo deputado no período | Decimal monetário | Derivado | Soma dos valores líquidos das despesas |
| **percentualCotaUtilizada** | Percentual da cota utilizado | Decimal/Percentual | Derivado | Total gasto mensal dividido pelo teto aplicável |
| **quantidadePresencas** | Quantidade de presenças | Inteiro | Derivado | Número de eventos distintos com registro de presença |
| **quantidadeEventosElegiveis** | Quantidade de eventos elegíveis | Inteiro | Derivado | Eventos realizados e pertinentes ao deputado |
| **indicePresenca** | Índice percentual de presença | Decimal/Percentual | Derivado | Presenças ÷ eventos elegíveis × 100 |
| **emRecesso** | Indica se a despesa ocorreu durante o recesso | Booleano | Derivado | Verdadeiro quando a data pertence a um período de recesso |
| **quantidadePLsConvertidos** | Quantidade de PLs convertidos | Inteiro | Derivado | Contagem distinta de PLs de autoria com situação definida |
| **custoMedioPorPL** | Custo médio por PL convertido | Decimal monetário | Derivado | Total gasto dividido pela quantidade de PLs convertidos |
