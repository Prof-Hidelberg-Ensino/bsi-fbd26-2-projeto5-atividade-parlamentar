**Auditoria da Cota Parlamentar (CEAP) x Produtividade Legislativa**

**1\. Introdução**

A utilização de dados públicos permite desenvolver análises capazes de relacionar diferentes aspectos da atuação parlamentar. Neste projeto, são utilizados dados abertos disponibilizados pela Câmara dos Deputados, abrangendo informações referentes à 57ª Legislatura, correspondente ao período de 2023 a 2026.

O subtema escolhido pelo grupo foi **Auditoria da Cota Parlamentar (CEAP) x Produtividade Legislativa**. A proposta é relacionar os recursos públicos utilizados pelos parlamentares, especialmente por meio das despesas da Cota para o Exercício da Atividade Parlamentar (CEAP), com informações relacionadas à sua atuação legislativa.

A ideia central não é considerar que um parlamentar que apresenta uma despesa elevada esteja necessariamente cometendo alguma irregularidade. O objetivo é utilizar os dados para identificar padrões, relações e situações que possam ser investigadas de maneira mais aprofundada.

**2\. Justificativa da escolha do tema**

A escolha do tema ocorreu devido à possibilidade de relacionar duas dimensões importantes da atividade parlamentar: **os recursos públicos utilizados e a atuação legislativa**.

As despesas da CEAP representam gastos realizados no exercício da atividade parlamentar e possuem informações como deputado responsável, partido, estado, fornecedor, tipo de despesa, valor bruto, valor líquido, glosas e período da despesa.

Ao mesmo tempo, os dados de proposições permitem identificar matérias legislativas, seus autores, temas, datas de apresentação e situação de tramitação.

Essa combinação permite construir uma análise que ultrapassa a simples consulta de quanto cada parlamentar gastou. É possível, por exemplo, relacionar as despesas de determinado deputado com sua participação na produção legislativa e observar possíveis padrões entre gastos e atuação.

A escolha também é relevante porque envolve **transparência e fiscalização da utilização de recursos públicos**. É importante destacar que uma eventual relação entre gasto e produtividade não significa, por si só, que exista irregularidade ou desperdício. A análise deve ser utilizada para identificar padrões e levantar evidências, e não para estabelecer conclusões causais sem investigação adicional.

**3\. Objetivo geral**

Desenvolver uma estrutura de dados capaz de integrar informações públicas da Câmara dos Deputados para possibilitar a análise da relação entre as despesas da Cota para o Exercício da Atividade Parlamentar (CEAP) e indicadores de produtividade ou atuação legislativa dos deputados.

**4\. Objetivos específicos**

- Obter dados públicos da Câmara dos Deputados referentes ao período de 2023 a 2026;
- Organizar os arquivos brutos disponibilizados pela Câmara;
- Identificar as principais entidades presentes nos dados;
- Identificar os relacionamentos existentes entre deputados, despesas, proposições e demais entidades;
- Avaliar problemas de qualidade e consistência presentes nos dados;
- Estruturar os dados para utilização em um banco de dados relacional;
- Permitir o cruzamento entre informações financeiras e legislativas;
- Criar uma base que possa posteriormente ser utilizada para consultas e análises sobre gastos e atuação parlamentar.

**5\. Dados utilizados**

Os dados utilizados são arquivos estáticos disponibilizados pelo Portal de Dados Abertos da Câmara dos Deputados. O levantamento inicial registra arquivos nos formatos CSV e JSON referentes à 57ª Legislatura, de 2023 a 2026.

Entre as principais entidades identificadas estão:

- Deputados;
- Despesas da Cota (CEAP);
- Proposições Legislativas;
- Autores das Proposições;
- Temas das Proposições;
- Órgãos da Câmara;
- Membros dos Órgãos;
- Frentes Parlamentares;
- Membros das Frentes;
- Eventos;
- Legislaturas;
- Mesas das Legislaturas;
- Grupos Parlamentares;
- Membros e histórico de grupos;
- Ocupações e profissões dos deputados.

Entre esses conjuntos, destacam-se os dados de despesas e proposições, pois são fundamentais para o objetivo do projeto.

A tabela de despesas da CEAP contém informações como identificador do deputado, partido, UF, categoria da despesa, fornecedor, CNPJ/CPF, valores bruto e líquido, glosa, período e documento comprobatório. Já os dados de proposições apresentam informações como identificação da matéria, tipo, número, ano, ementa, data de apresentação, situação da tramitação, órgão e relator.

**6\. Processo de obtenção dos dados**

Para realizar a obtenção dos arquivos, foi desenvolvido um script em Python destinado ao download em massa dos arquivos estáticos da Câmara dos Deputados.

Os parâmetros principais do script são configuráveis:

- Ano inicial: 2023;
- Ano final: 2026;
- Formato: JSON/CSV;

Os arquivos são separados automaticamente em diretórios correspondentes às categorias dos dados.

Também foi implementada uma verificação para evitar o download novamente de arquivos que já estejam presentes e possuam tamanho maior que zero. Dessa forma, o processo pode ser executado novamente sem necessariamente baixar todos os arquivos outra vez. O script também trata erros HTTP, incluindo o erro 404, permitindo que arquivos inexistentes para determinado ano sejam ignorados sem interromper completamente a execução.

**7\. Modelagem conceitual preliminar**

O levantamento realizado identificou o deputado como uma das entidades centrais do projeto.

O deputado pode estar relacionado a:

- despesas da CEAP;
- autoria de proposições;
- participação em órgãos;
- participação em frentes parlamentares;
- ocupações;
- profissões.

As proposições, por sua vez, possuem relações com autores e temas.

Os órgãos relacionam-se com seus membros e com eventos, enquanto as frentes parlamentares possuem seus respectivos membros. Esses relacionamentos são importantes porque permitem construir posteriormente consultas integradas entre diferentes conjuntos de dados.

**8\. Problemas identificados nos dados**

Durante a análise preliminar foram encontrados problemas que precisam ser considerados antes das análises definitivas.

**8.1. Ausência dos votos individuais**

Os arquivos utilizados possuem informações sobre proposições, autores e situação das matérias, mas não apresentam os votos individuais dos deputados.

Os registros de votações nominais pertencem a outro domínio de dados da Câmara, relacionado a votacoes e votacoesVotos.

Consequentemente, uma análise que dependa diretamente de votos individuais não pode ser realizada apenas com os arquivos atualmente levantados.

**8.2. Autoria institucional de proposições**

O campo idDeputadoAutor pode estar vazio quando a autoria pertence a uma instituição ou órgão, como uma comissão, a Mesa Diretora ou o Senado Federal.

Esse comportamento precisa ser considerado na modelagem para evitar problemas de integridade referencial.

**8.3. Informações históricas de partido e UF**

Os arquivos armazenam partido e UF como atributos textuais. Entretanto, a filiação partidária de um parlamentar pode mudar ao longo do mandato.

O levantamento alerta que utilizar apenas o partido presente no cadastro atual do deputado pode provocar atribuições incorretas quando forem analisadas despesas ou proposições históricas.

**8.4. Inconsistências temporais**

Também foram identificados problemas de consistência temporal em determinados registros, como situações em que datas não obedecem à ordem lógica esperada.

Esses registros podem interferir em consultas, estatísticas e regras de integridade do banco de dados.

**9\. Considerações finais**

A escolha do tema **Auditoria da Cota Parlamentar x Produtividade Legislativa** permite explorar uma aplicação prática de banco de dados voltada para transparência e análise de recursos públicos.

O levantamento inicial demonstrou que os dados da Câmara possuem diferentes entidades que podem ser relacionadas, principalmente deputados, despesas e proposições. Essa estrutura cria uma base adequada para futuras consultas que relacionem recursos utilizados e atuação legislativa.

Entretanto, o levantamento também demonstrou que dados públicos não estão necessariamente prontos para serem utilizados diretamente em uma análise relacional. Problemas como chaves nulas, autoria institucional, informações partidárias históricas e inconsistências temporais precisam ser tratados durante a modelagem e transformação.

Assim, a principal contribuição desta etapa do projeto é construir uma base organizada e documentada que permita realizar, posteriormente, análises mais aprofundadas sobre a utilização da CEAP e a atuação dos parlamentares.