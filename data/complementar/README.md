# Dados Complementares

Dados exigidos pelo modelo ([docs/entidades.md](../../docs/entidades.md)) que não estão em `data/raw/`. Os deputados e eventos são os do `raw`; cada arquivo acrescenta uma informação que o `raw` não tem. Coletados em 26/10/2026.

| Arquivo | O que acrescenta ao `raw` | Fonte |
| --- | --- | --- |
| `Deputados/deputadosDetalhes.json` | CPF do deputado, que o liga às despesas da CEAP. `raw/Deputados/deputados.json` não tem CPF. | API `/deputados/{id}` |
| `Deputados/deputadosHistorico.json` | Entradas e saídas de exercício (com UF) e trocas de partido, com data. `raw/Deputados/deputados.json` não tem partido, UF nem datas de exercício. | API `/deputados/{id}/historico` |
| `Eventos/eventosPresencaDeputados-YYYY.json` | Quem esteve presente em cada evento. `raw/Eventos/eventos-YYYY.json` só tem o evento. | Arquivo anual da Câmara: [2023](https://dadosabertos.camara.leg.br/arquivos/eventosPresencaDeputados/json/eventosPresencaDeputados-2023.json), [2024](https://dadosabertos.camara.leg.br/arquivos/eventosPresencaDeputados/json/eventosPresencaDeputados-2024.json), [2025](https://dadosabertos.camara.leg.br/arquivos/eventosPresencaDeputados/json/eventosPresencaDeputados-2025.json), [2026](https://dadosabertos.camara.leg.br/arquivos/eventosPresencaDeputados/json/eventosPresencaDeputados-2026.json) |
| `Eventos/eventosOrgaos-YYYY.json` | Qual órgão promoveu cada evento. | Arquivo anual da Câmara: [2023](https://dadosabertos.camara.leg.br/arquivos/eventosOrgaos/json/eventosOrgaos-2023.json), [2024](https://dadosabertos.camara.leg.br/arquivos/eventosOrgaos/json/eventosOrgaos-2024.json), [2025](https://dadosabertos.camara.leg.br/arquivos/eventosOrgaos/json/eventosOrgaos-2025.json), [2026](https://dadosabertos.camara.leg.br/arquivos/eventosOrgaos/json/eventosOrgaos-2026.json) |
| `Referencia/tetoCEAP.json` | Teto mensal da CEAP por UF. | Anexo do Ato da Mesa 43/2009 |
| `Referencia/periodosRecesso.json` | Períodos de recesso legislativo. | Constituição Federal, art. 57 |

As consultas à API cobrem os 647 deputados da 57ª legislatura; cada registro traz o `idDeputado` consultado. Os arquivos de `Eventos/` usam os mesmos endereços que já estão em `ENDPOINTS`, em `scripts/main.py`.

`tetoCEAP.json`:
* Os valores de 2026 vêm da [Câmara](https://www2.camara.leg.br/comunicacao/assessoria-de-imprensa/guia-para-jornalistas/cota-parlamentar).
* Os de 2023 foram derivados pelo reajuste de 13,75%; o campo `origemValor` indica quais.
* A vigência de 2026 começa em 20/02/2026, data do ato do reajuste.
