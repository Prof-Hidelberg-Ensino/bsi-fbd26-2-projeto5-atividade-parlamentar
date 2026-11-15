# Modelagem Relacional e Análise Integrada da Câmara dos Deputados

Vídeo da apresentação (Google Drive):
https://drive.google.com/file/d/1N4YRDecmMtoh6xSj_ZPO5cW-PMmeqTdB/view?usp=drive_link

Vídeo da fase 2 (YouTube): 
https://youtu.be/njVO2HobShY

Projeto acadêmico da disciplina **Fundamentos de Banco de Dados (FBD)**, da **UAST/UFRPE**, com foco nos dados abertos da Câmara dos Deputados no período de **2023 a 2026**.

## Objetivo

Estruturar uma base relacional para analisar a relação entre despesas da Cota para o Exercício da Atividade Parlamentar (CEAP) e a produção legislativa dos deputados. O subtema escolhido é **Auditoria da Cota Parlamentar vs. Produção dos Deputados**, com interesse em gastos, fornecedores, autoria de proposições e participação parlamentar.

## Estado atual

O repositório contém a coleta de dados brutos, um script de extração em massa e a documentação da **Fase 01: análise preliminar, modelo conceitual e qualidade de dados**. A implementação do banco relacional, a carga dos dados e as consultas analíticas ainda não estão presentes.

## Estrutura

```text
.
├── data/
│   ├── raw/           # Dados brutos em JSON, organizados por categoria
│   ├── complementar/  # Presenças, CPF e histórico dos deputados e tabelas de referência
├── docs/
│   ├── 1va/
│   │   ├── phase01/   # Relatório da primeira fase e apresentação em PDF
│   │   └── phase02/   # Modelo conceitual, DER, dicionário de dados e apresentação
│   └── 2va/           # Documentações e entregas da 2VA
├── scripts/
│   ├── main.py         # Extrator de arquivos da Câmara dos Deputados
│   ├── requirements.txt
│   ├── baixar_dados.bat # Execução no Windows
│   └── baixar_dados.sh  # Execução no Linux/macOS
└── README.md
```

As categorias já presentes em `data/raw/` são: deputados, despesas, proposições (incluindo autores e temas), órgãos, frentes parlamentares, grupos, legislaturas e eventos.

## Como executar a coleta

**Requisitos:** Python 3, `pip` e acesso à internet. A dependência Python é `requests>=2.28.0`.

Execute os comandos abaixo a partir da raiz deste repositório, entrando primeiro em `scripts`, pois os scripts auxiliares usam caminhos relativos.

### Windows (PowerShell)

```powershell
cd scripts
.\baixar_dados.bat
```

### Linux/macOS

```bash
cd scripts
bash baixar_dados.sh
```

Os scripts criam um ambiente virtual `venv`, instalam as dependências e executam o extrator.

### Execução manual

Com um ambiente Python ativo, a partir da raiz do repositório:

```bash
python -m pip install -r scripts/requirements.txt
python scripts/main.py
```

## Configuração do extrator

Edite as constantes no início de `scripts/main.py`:

| Constante | Valor atual | Finalidade |
| --- | --- | --- |
| `ANO_INICIO` | `2023` | Primeiro ano da coleta |
| `ANO_FIM` | `2026` | Último ano da coleta, inclusive |
| `FORMATO` | `"csv"` | Formato solicitado ao servidor |
| `PASTA_RAIZ` | `"dados_baixados"` | Diretório de saída, relativo à pasta de execução |

**O relatório adota JSON, mas o script está configurado para CSV.** Para coletar no formato adotado pelo projeto, altere `FORMATO` para `"json"` antes de executar.

Com os scripts auxiliares, os downloads ficam em `scripts/dados_baixados/`. Na execução manual acima, ficam em `dados_baixados/` na raiz. A coleta não alimenta automaticamente `data/raw/`.

O extrator organiza os arquivos por categoria, pula arquivos existentes com tamanho maior que zero e registra erros de download no terminal. Os arquivos de despesas são baixados em ZIP e precisam ser descompactados separadamente. Arquivos parciais também podem ser pulados; em caso de download interrompido, remova o arquivo incompleto antes de tentar novamente.

## Escopo e limitações dos dados

- O recorte analítico é 2023–2026; arquivos gerais de cadastro podem conter registros históricos fora desse período.
- Presenças em eventos e os dados que só existem na API (CPF e histórico dos deputados) estão em `data/complementar/`; ver o README da pasta. O extrator não coleta os dados da API.
- Os arquivos de despesas estão em `data/raw/Despesas/Ano-YYYY.json/Ano-YYYY.json` (uma pasta com o nome do arquivo, resultado da descompactação).
- A documentação identifica desafios de autoria institucional, histórico de filiação partidária e consistência de datas, que devem orientar o tratamento e a modelagem dos dados.
- Os resultados dependem da disponibilidade e do conteúdo dos arquivos fornecidos pela Câmara; executar o extrator não garante que todos os conjuntos tenham sido baixados com sucesso.

## Documentação

- [Relatório da Fase 01](docs/1va/phase01/relatorio.md): escopo, dicionário inicial, relações entre entidades, diagnóstico dos dados e escolha do subtema.
- [Apresentação em PDF](docs/1va/phase01/Modelagem-Relacional-e-Analise-Integrada-da-Camara-dos-Deputados-2023-2026.pdf).
- [Fase 02 (1VA)](docs/1va/phase02/): [Entidades](docs/1va/phase02/entidades.md), [Relacionamentos](docs/1va/phase02/relacionamentos.md), [Atributos](docs/1va/phase02/atributos.md) e [Dicionário de Dados](docs/1va/phase02/dicionario.md).
- [Dados complementares](data/complementar/README.md): origem de cada arquivo e ressalvas.

## Equipe

| Integrantes | Responsabilidades |
| --- | --- |
| Andrei e Guilherme | Scripts de extração e engenharia de dados |
| Guilherme | Diagnóstico de integridade e dicionário de dados |
| Murillo e Gabrielle | Relatório e documentação |
| João Victor | Pitch e apresentação |

## Fonte dos dados

Dados públicos da **Câmara dos Deputados**, coletados a partir dos arquivos disponibilizados pelo serviço de Dados Abertos. Os endereços utilizados na extração estão definidos em `ENDPOINTS`, em `scripts/main.py`.
