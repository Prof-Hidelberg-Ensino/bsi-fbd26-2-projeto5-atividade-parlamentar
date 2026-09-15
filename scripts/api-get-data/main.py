"""
Script de Extração em Massa (Bulk Download) - Câmara dos Deputados
Projeto: Fundamentos de Banco de Dados (UAST/UFRPE)
"""

import os
import requests

# =============================================================================
# CONFIGURAÇÕES GERAIS
# =============================================================================
ANO_INICIO = 2023
ANO_FIM = 2026
FORMATO = "csv"  # Opções comuns: csv, json, xml
PASTA_RAIZ = "dados_baixados"

# =============================================================================
# MAPEAMENTO DE URLS POR CATEGORIA
# =============================================================================
ENDPOINTS = {
    "Despesas": [
        "http://www.camara.leg.br/cotas/Ano-{ano}.{formato}{extensao}"
    ],
    "Proposicoes": [
        "http://dadosabertos.camara.leg.br/arquivos/proposicoes/{formato}/proposicoes-{ano}.{formato}",
        "http://dadosabertos.camara.leg.br/arquivos/proposicoesTemas/{formato}/proposicoesTemas-{ano}.{formato}",
        "http://dadosabertos.camara.leg.br/arquivos/proposicoesAutores/{formato}/proposicoesAutores-{ano}.{formato}"
    ],
    "Frentes_Parlamentares": [
        "http://dadosabertos.camara.leg.br/arquivos/frentes/{formato}/frentes.{formato}",
        "http://dadosabertos.camara.leg.br/arquivos/frentesDeputados/{formato}/frentesDeputados.{formato}"
    ],
    "Grupos": [
        "http://dadosabertos.camara.leg.br/arquivos/grupos/{formato}/grupos.{formato}",
        "http://dadosabertos.camara.leg.br/arquivos/gruposMembros/{formato}/gruposMembros.{formato}",
        "http://dadosabertos.camara.leg.br/arquivos/gruposHistorico/{formato}/gruposHistorico.{formato}"
    ],
    "Legislaturas": [
        "http://dadosabertos.camara.leg.br/arquivos/legislaturas/{formato}/legislaturas.{formato}",
        "http://dadosabertos.camara.leg.br/arquivos/legislaturasMesas/{formato}/legislaturasMesas.{formato}"
    ],
    "Orgaos": [
        "http://dadosabertos.camara.leg.br/arquivos/orgaos/{formato}/orgaos.{formato}",
        "http://dadosabertos.camara.leg.br/arquivos/orgaosDeputados/{formato}/orgaosDeputados-L56.{formato}",
        "http://dadosabertos.camara.leg.br/arquivos/orgaosDeputados/{formato}/orgaosDeputados-L57.{formato}"
    ],
    "Deputados": [
        "http://dadosabertos.camara.leg.br/arquivos/deputados/{formato}/deputados.{formato}",
        "http://dadosabertos.camara.leg.br/arquivos/deputadosOcupacoes/{formato}/deputadosOcupacoes.{formato}",
        "http://dadosabertos.camara.leg.br/arquivos/deputadosProfissoes/{formato}/deputadosProfissoes.{formato}"
    ],
    "Eventos": [
        "http://dadosabertos.camara.leg.br/arquivos/eventos/{formato}/eventos-{ano}.{formato}",
        "http://dadosabertos.camara.leg.br/arquivos/eventosPresencaDeputados/{formato}/eventosPresencaDeputados-{ano}.{formato}",
        "http://dadosabertos.camara.leg.br/arquivos/eventosOrgaos/{formato}/eventosOrgaos-{ano}.{formato}"
    ],
    "Votacoes": [
        "http://dadosabertos.camara.leg.br/arquivos/votacoes/{formato}/votacoes-{ano}.{formato}",
        "http://dadosabertos.camara.leg.br/arquivos/votacoesVotos/{formato}/votacoesVotos-{ano}.{formato}",
        "http://dadosabertos.camara.leg.br/arquivos/votacoesOrientacoes/{formato}/votacoesOrientacoes-{ano}.{formato}",
        "http://dadosabertos.camara.leg.br/arquivos/votacoesProposicoes/{formato}/votacoesProposicoes-{ano}.{formato}",
        "http://dadosabertos.camara.leg.br/arquivos/votacoesObjetos/{formato}/votacoesObjetos-{ano}.{formato}"
    ]
}

def baixar_arquivo(url, pasta_destino):
    nome_arquivo = url.split("/")[-1]
    caminho_completo = os.path.join(pasta_destino, nome_arquivo)

    if os.path.exists(caminho_completo) and os.path.getsize(caminho_completo) > 0:
        print(f"[PULADO] Já existente: {nome_arquivo}")
        return

    print(f"[BAIXANDO] Iniciando {nome_arquivo}...")
    try:
        resposta = requests.get(url, stream=True, timeout=30)
        resposta.raise_for_status()

        with open(caminho_completo, 'wb') as arquivo:
            for chunk in resposta.iter_content(chunk_size=8192):
                if chunk: 
                    arquivo.write(chunk)
                    
        print(f"[SUCESSO] Salvo em: {caminho_completo}")

    except requests.exceptions.HTTPError as e:
        if resposta.status_code == 404:
            print(f"[IGNORADO] Erro 404 - Arquivo não encontrado no servidor: {url}")
        else:
            print(f"[ERRO] Falha no HTTP para {url}: {e}")
    except Exception as e:
        print(f"[ERRO] Erro inesperado ao baixar {url}: {e}")


def main():
    print(f"=== INICIANDO EXTRATOR DE DADOS DA CÂMARA (Formato: {FORMATO}) ===")
    
    os.makedirs(PASTA_RAIZ, exist_ok=True)

    for categoria, urls in ENDPOINTS.items():
        pasta_categoria = os.path.join(PASTA_RAIZ, categoria)
        os.makedirs(pasta_categoria, exist_ok=True)
        
        print(f"\n--- Processando categoria: {categoria} ---")
        
        for template_url in urls:
            if "{ano}" in template_url:
                for ano in range(ANO_INICIO, ANO_FIM + 1):
                    extensao = ""
                    if categoria == "Despesas" and FORMATO in ["csv", "json", "xml"]:
                        extensao = ".zip"
                        
                    url_formatada = template_url.format(
                        ano=ano, 
                        formato=FORMATO, 
                        extensao=extensao
                    )
                    baixar_arquivo(url_formatada, pasta_categoria)
            else:
                url_formatada = template_url.format(formato=FORMATO)
                baixar_arquivo(url_formatada, pasta_categoria)

    print("\n=== PROCESSO FINALIZADO! ===")

if __name__ == "__main__":
    main()