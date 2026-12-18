from core.downloader import baixar_documentos
from core.downloader_certifica import (
    baixar_documentos_certifica,
    preencher_exigencias_certifica_auto,
)
from core.analyzer import AnalisadorRequerimentos, analisar_requerimento
from core.reporter import gerar_relatorio_pgd
from core.menu import exibir_menu
from core.log_print import log_info, log_erro, log_erro_critico, log_progresso
from core.const import OPCOES_MENU, SEPARADOR_LINHA, SEPARADOR_MENOR
from core.normas_status import iniciar_verificacao_semanal, finalizar_verificacao_semanal
from core.utils import carregar_log_downloads


def consolidar_analise_auto(analisador):
    """Analisa os concluídos e gera o relatório consolidado e a planilha."""
    status_downloads = carregar_log_downloads()
    concluidos = [
        numero for numero, status in status_downloads.items()
        if isinstance(status, dict) and status.get("status") == "completed"
    ]
    numeros_relatorio = {}
    for numero in concluidos:
        partes = numero.split("/")
        if len(partes) != 2 or not all(partes):
            log_erro(f"Número de requerimento inválido no status de download: {numero!r}")
            continue
        numeros_relatorio[numero] = f"{partes[1]}.{partes[0]}"

    # Desconsidera resultados cujo download deixou de estar concluído durante o ciclo.
    numeros_concluidos = set(numeros_relatorio.values())
    analisador.resultados_analise = [
        resultado for resultado in analisador.resultados_analise
        if resultado.get("numero_requerimento") in numeros_concluidos
    ]
    numeros_analisados = {
        resultado["numero_requerimento"] for resultado in analisador.resultados_analise
    }
    para_analisar = [
        (numero, numero_relatorio)
        for numero, numero_relatorio in numeros_relatorio.items()
        if numero_relatorio not in numeros_analisados
    ]
    for indice, (numero, numero_relatorio) in enumerate(para_analisar, start=1):
        log_progresso(
            f"▶️  Requerimento {indice}/{len(para_analisar)}: {numero}"
        )
        try:
            if not analisador.analisar_requerimento_auto(numero):
                log_erro(f"Não foi possível analisar o requerimento concluído {numero}.")
        except Exception as erro:
            log_erro(f"Erro ao analisar requerimento concluído {numero}: {erro}")

    analisador.finalizar_analise_auto()
    return list(numeros_relatorio)


def finalizar_ciclo_auto(page, requerimentos, analisador):
    """Gera a análise consolidada antes de cadastrar exigências no Certifica."""
    concluidos = consolidar_analise_auto(analisador)
    por_numero = {req["num_req"]: req for req in requerimentos}
    log_progresso(SEPARADOR_LINHA)
    log_progresso("Preenchimento de exigências (se houver):")
    log_progresso(SEPARADOR_LINHA)
    preencher_exigencias_certifica_auto(
        page,
        [por_numero.get(numero, {"num_req": numero}) for numero in concluidos],
        analisador.status_por_requerimento,
        analisador.resultados_analise,
    )

def obter_sistema_download():
    """Pergunta em qual sistema o download será realizado."""
    log_info("\nEm qual sistema?")
    log_info("SCH (S)")
    log_info("Certifica(C)")

    while True:
        try:
            opcao = input("\nDigite sua opção (S/C): ").strip().upper()

            if opcao == "S":
                log_info("Selecionado: SCH")
                return "S"
            elif opcao == "C":
                log_info("Selecionado: Certifica")
                return "C"
            else:
                log_info("Opção inválida. Digite S ou C.")

        except KeyboardInterrupt:
            log_info("\nOperação cancelada pelo usuário.")
            return None
        except Exception as e:
            log_erro(f"Erro inesperado na seleção de sistema: {str(e)}")
            log_info("Erro inesperado. Tente novamente.")

def obter_tipo_download():
    """
    Pergunta ao usuário o tipo de download a ser realizado.
    
    Returns:
        bool: True para retornos para estudo, False para requerimentos em análise
    """
    log_info("\n" + SEPARADOR_MENOR)
    log_info("TIPO DE DOWNLOAD")
    log_info(SEPARADOR_MENOR)
    log_info("\nEscolha o tipo de download:")
    log_info("1. Retornos para estudo")
    log_info("2. Requerimentos em análise")
    
    while True:
        try:
            opcao = input("\nDigite sua opção (1/2): ").strip()
            
            if opcao == "1":
                log_info("Selecionado: Retornos para estudo")
                return True
            elif opcao == "2":
                log_info("Selecionado: Requerimentos em análise")
                return False
            else:
                log_info("Opção inválida. Digite 1 ou 2.")
                
        except KeyboardInterrupt:
            log_info("\nOperação cancelada pelo usuário.")
            return None
        except Exception as e:
            log_erro(f"Erro inesperado na seleção de tipo: {str(e)}")
            log_info("Erro inesperado. Tente novamente.")

def obter_tipo_download_certifica():
    """
    Pergunta ao usuário o tipo de download no Certifica.

    Returns:
        str | None: "1" (retornos para estudo), "2" (em análise), "3" (todos) ou None se cancelado
    """
    opcoes = {
        "1": "Retornos para estudo",
        "2": "Requerimentos em análise",
        "3": "Todos",
    }
    log_info("\n" + SEPARADOR_MENOR)
    log_info("TIPO DE DOWNLOAD")
    log_info(SEPARADOR_MENOR)
    log_info("\nEscolha o tipo de download:")
    for chave, descricao in opcoes.items():
        log_info(f"{chave}. {descricao}")

    while True:
        try:
            opcao = input("\nDigite sua opção (1/2/3): ").strip()

            if opcao in opcoes:
                log_info(f"Selecionado: {opcoes[opcao]}")
                return opcao
            log_info("Opção inválida. Digite 1, 2 ou 3.")

        except KeyboardInterrupt:
            log_info("\nOperação cancelada pelo usuário.")
            return None
        except Exception as e:
            log_erro(f"Erro inesperado na seleção de tipo: {str(e)}")
            log_info("Erro inesperado. Tente novamente.")

def obter_escopo_download_certifica():
    """
    Pergunta se o download no Certifica é de todos os requerimentos ou de um específico.

    Returns:
        str | None: "T" (todos), "E" (requerimento específico) ou None se cancelado
    """
    opcoes = {"1": ("T", "Todos os requerimentos"), "2": ("E", "Um requerimento específico (somente anexos)")}
    log_info("\nO download é de:")
    for chave, (_, descricao) in opcoes.items():
        log_info(f"{chave}. {descricao}")

    while True:
        try:
            opcao = input("\nDigite sua opção (1/2): ").strip()

            if opcao in opcoes:
                log_info(f"Selecionado: {opcoes[opcao][1]}")
                return opcoes[opcao][0]
            log_info("Opção inválida. Digite 1 ou 2.")

        except KeyboardInterrupt:
            log_info("\nOperação cancelada pelo usuário.")
            return None
        except Exception as e:
            log_erro(f"Erro inesperado na seleção de escopo: {str(e)}")
            log_info("Erro inesperado. Tente novamente.")

def selecionar_requerimento_certifica(requerimentos):
    """
    Lista os requerimentos lidos no Certifica e pede ao usuário que escolha um.

    Returns:
        dict | None: requerimento escolhido ou None se cancelado/sem requerimentos
    """
    if not requerimentos:
        log_info("❌ Nenhum requerimento encontrado na lista.")
        return None

    log_info(f"\n📁 Requerimentos disponíveis ({len(requerimentos)}):")
    for i, requerimento in enumerate(requerimentos, 1):
        log_info(f"{i:2d}. {requerimento['num_req']}")
    log_info(f"{len(requerimentos)+1:2d}. Cancelar e voltar")

    while True:
        try:
            opcao = input(f"\nSelecione o requerimento (1-{len(requerimentos)+1}): ").strip()

            if opcao.lower() in ["c", "cancelar", "voltar", "0"]:
                return None
            if opcao.isdigit():
                indice = int(opcao) - 1
                if indice == len(requerimentos):
                    return None
                if 0 <= indice < len(requerimentos):
                    return requerimentos[indice]
            log_info(f"❌ Digite um número entre 1 e {len(requerimentos)+1}, ou 'c' para cancelar.")

        except KeyboardInterrupt:
            log_info("\n❌ Operação cancelada pelo usuário.")
            return None
        except Exception as e:
            log_erro(f"Erro inesperado na seleção de requerimento: {str(e)}")
            log_info("Erro inesperado. Tente novamente.")

def main():
    while True:
        try:
            opcao = exibir_menu()
            
            if opcao == OPCOES_MENU['download']:
                verificacao_normas = iniciar_verificacao_semanal()
                finalizar_verificacao_semanal(verificacao_normas)
                log_info("Iniciando download de documentos...")

                sistema_download = obter_sistema_download()

                if sistema_download is None:
                    continue

                if sistema_download == "C":
                    baixar_documentos_certifica(
                        obter_tipo_download_certifica,
                        obter_escopo_download_certifica,
                        selecionar_requerimento_certifica,
                    )
                    continue
                
                # Obter tipo de download do usuário
                retorno_para_estudo = obter_tipo_download()
                
                # Se usuário cancelou a seleção, volta ao menu principal
                if retorno_para_estudo is None:
                    continue
                
                baixar_documentos(retorno_para_estudo)
                print("\n" + SEPARADOR_MENOR)
                print("Pressione ENTER para voltar ao menu...")
                input()
                
            elif opcao == OPCOES_MENU['analise']:
                log_info("Iniciando análise de requerimentos...")
                analisar_requerimento()
                print("\n" + SEPARADOR_MENOR)
                print("Pressione ENTER para voltar ao menu...")
                input()

            elif opcao == OPCOES_MENU['auto']:
                log_progresso(SEPARADOR_LINHA)
                log_progresso("🤖  Iniciando modo Auto para requerimentos do Certifica...")
                log_progresso(SEPARADOR_LINHA)
                analisador = AnalisadorRequerimentos()

                baixar_documentos_certifica(
                    lambda: "3",
                    lambda: "T",
                    lambda _: None,
                    analisador.analisar_requerimento_auto,
                    aguardar_enter=False,
                    modo_auto=True,
                    ao_finalizar_ciclo=lambda page, requerimentos: finalizar_ciclo_auto(
                        page, requerimentos, analisador
                    ),
                )
                log_info("\n" + SEPARADOR_MENOR)
                log_info("Pressione ENTER para voltar ao menu...")
                input()

            elif opcao == OPCOES_MENU['pgd']:
                log_info("Iniciando relatório para PGD...")                
                gerar_relatorio_pgd() 
                print("\n" + SEPARADOR_MENOR)
                print("Pressione ENTER para voltar ao menu...")
                input()

            elif opcao == OPCOES_MENU['sair']:
                log_info("Encerrando aplicação...")
                print("Ate logo!")
                break
                
        except KeyboardInterrupt:
            log_erro("\nOperação cancelada pelo usuário.")
            print("Encerrando aplicação...")
            break
        except Exception as e:
            log_erro_critico(f"Erro crítico no main: {str(e)}")
            print("ERRO - Erro inesperado. Retornando ao menu...")
            print("Pressione ENTER para continuar...")
            input()

if __name__ == "__main__":
    main()