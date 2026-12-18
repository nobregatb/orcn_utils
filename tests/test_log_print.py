from contextlib import redirect_stdout
from io import StringIO

from core.log_print import log_erro, log_info, log_progresso, silenciar_logs_info


def test_silenciar_logs_info_preserva_progresso_e_erros():
    saida = StringIO()

    with redirect_stdout(saida):
        log_info("Antes do requerimento")
        with silenciar_logs_info():
            log_info("Detalhe interno")
            log_progresso("Requerimento 1/1")
            log_erro("Falha ao processar")
        log_info("Depois do requerimento")

    assert saida.getvalue().splitlines() == [
        "Antes do requerimento",
        "Requerimento 1/1",
        "[Erro] Falha ao processar",
        "Depois do requerimento",
    ]
