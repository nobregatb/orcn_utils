import json
import tempfile
import unittest
from datetime import date, timedelta
from pathlib import Path
from unittest.mock import MagicMock, patch

from openpyxl import Workbook, load_workbook

from core.analyzer import AnalisadorRequerimentos
from core.downloader_certifica import (
    abrir_lista_certifica,
    baixar_documentos_certifica,
    ler_requerimentos_do_tipo,
)
from core.menu import exibir_menu
from core.utils import atualizar_status_requerimentos_excel


class MenuAutoTest(unittest.TestCase):
    def test_menu_aceita_opcao_auto(self):
        with patch("core.menu.log_info"), patch("builtins.input", return_value="t"):
            self.assertEqual(exibir_menu(), "T")


class ExtrairSituacaoExigenciasTest(unittest.TestCase):
    def test_converte_lista_aninhada_e_caracteres_latex(self):
        secao = r"""
        \begin{itemize}
        \item Exigência:
        {\color{red}
        \begin{enumerate}
        \item Adequar citações \textit{normativas} no RACT \# 1.
        \begin{itemize}
        \item Registrar avaliação de conformidade.
        \end{itemize}
        \item Corrigir o modelo.
        \end{enumerate}
        }
        \end{itemize}
        """

        self.assertEqual(
            AnalisadorRequerimentos._extrair_situacao_secao_exigencias(secao),
            "Exigência:\n"
            "1. Adequar citações normativas no RACT # 1.\n"
            "  – Registrar avaliação de conformidade.\n"
            "2. Corrigir o modelo.",
        )

    def test_sem_exigencias_retorna_em_aprovacao(self):
        self.assertEqual(
            AnalisadorRequerimentos._extrair_situacao_secao_exigencias(
                r"\item Exigência: \textit{Nenhuma identificada.}"
            ),
            "Em aprovação",
        )

    def test_nao_insere_espaco_quando_texto_formatado_nao_tem_separador(self):
        self.assertEqual(
            AnalisadorRequerimentos._extrair_situacao_secao_exigencias(
                r"\begin{itemize}\item Exigência: "
                r"\begin{enumerate}\item A\textit{B}C"
                r"\end{enumerate}\end{itemize}"
            ),
            "Exigência:\n1. ABC",
        )


class AtualizarSituacaoPlanilhaTest(unittest.TestCase):
    def test_atualiza_somente_linhas_do_dia(self):
        with tempfile.TemporaryDirectory() as diretorio:
            caminho_excel = Path(diretorio) / "ORCN.xlsx"
            workbook = Workbook()
            planilha = workbook.active
            planilha.title = "Requerimentos-Análise"
            planilha.cell(row=1, column=2, value="Nº do Requerimento")
            planilha.cell(row=1, column=9, value="Data")
            planilha.cell(row=1, column=10, value="Situação")
            planilha.cell(row=2, column=2, value="26.12345")
            planilha.cell(row=2, column=9, value=date.today())
            planilha.cell(row=2, column=10, value=None)
            planilha.cell(row=3, column=2, value="26.12345")
            planilha.cell(row=3, column=9, value=date.today() - timedelta(days=1))
            planilha.cell(row=3, column=10, value="Situação antiga")
            planilha.cell(row=4, column=2, value="12345/26")
            planilha.cell(row=4, column=9, value=date.today())
            workbook.save(caminho_excel)
            workbook.close()

            with patch("core.utils.EXCEL_PATH", str(caminho_excel)):
                with patch("core.utils.EXCEL_SHEET_NAME", "Requerimentos-Análise"):
                    atualizar_status_requerimentos_excel(
                        {"26.12345": "Exigência:\n1. Corrigir o RACT."}
                    )

            workbook = load_workbook(caminho_excel)
            planilha = workbook["Requerimentos-Análise"]
            self.assertEqual(
                planilha.cell(row=2, column=10).value,
                "Exigência:\n1. Corrigir o RACT.",
            )
            self.assertEqual(
                planilha.cell(row=3, column=10).value,
                "Situação antiga",
            )
            self.assertEqual(
                planilha.cell(row=4, column=10).value,
                "Exigência:\n1. Corrigir o RACT.",
            )
            workbook.close()


class AnalisarRequerimentoAutoTest(unittest.TestCase):
    def test_inicializacao_nao_carrega_configuracao_de_regras_inexistente(self):
        with patch("core.analyzer.Path.mkdir"), patch(
            "core.analyzer.carregar_json_com_fallback", return_value={}
        ) as carregar:
            AnalisadorRequerimentos()

        caminhos = [chamada.args[0] for chamada in carregar.call_args_list]
        self.assertNotIn("utils/regras.json", caminhos)
        self.assertIn("utils/requisitos.json", caminhos)

    def test_converte_numero_certifica_para_nome_de_pasta(self):
        analisador = object.__new__(AnalisadorRequerimentos)
        analisador.tempo_inicio_analise = None
        analisador._erros_leitura_pdf = {}
        analisador.resultados_analise = []
        resultado = {"numero_requerimento": "26.00001"}

        with patch("core.analyzer.processar_requerimentos_excel") as processar_excel:
            with patch.object(
                analisador,
                "_analisar_requerimento_individual",
                return_value=resultado,
            ) as analisar:
                self.assertTrue(analisador.analisar_requerimento_auto("00001/26"))

        processar_excel.assert_called_once_with("26.00001")
        analisar.assert_called_once_with("26.00001")
        self.assertEqual(analisador.resultados_analise, [resultado])

    def test_relatorio_auto_ordena_requerimentos_como_analise_padrao(self):
        with tempfile.TemporaryDirectory() as diretorio:
            analisador = object.__new__(AnalisadorRequerimentos)
            analisador.pasta_resultados = Path(diretorio)
            analisador.tempo_inicio_analise = None
            analisador.tempo_fim_analise = None
            analisador._requerimento_atual = None
            analisador._erros_leitura_pdf = {}
            analisador.equipamentos = []
            analisador.familias_equipamentos = []
            analisador.requisitos = []
            analisador.normas = []
            analisador.ocds = []
            analisador.ultima_verificacao_vigencia = None
            analisador.resultados_analise = [
                {"numero_requerimento": numero, "documentos_analisados": []}
                for numero in ("26.00002", "25.99999", "26.00001")
            ]
            with patch("core.analyzer.carregar_log_downloads", return_value={}), patch(
                "core.analyzer.atualizar_status_requerimentos_excel"
            ), patch.object(
                analisador, "_compilar_latex_para_pdf", side_effect=lambda caminho: caminho
            ):
                analisador.finalizar_analise_auto()

            relatorio = next(Path(diretorio).glob("relatorio_analise_*.tex"))
            texto = relatorio.read_text(encoding="utf-8")
            secoes = [
                texto.index(r"\section{Requerimento " + numero)
                for numero in ("99999/25", "00001/26", "00002/26")
            ]
            self.assertEqual(secoes, sorted(secoes))
            caminho_json = next(Path(diretorio).glob("resultados_analise_*.json"))
            resultados = json.loads(caminho_json.read_text(encoding="utf-8"))
            self.assertEqual(
                [resultado["numero_requerimento"] for resultado in resultados],
                ["25.99999", "26.00001", "26.00002"],
            )


class BaixarCertificaComAnaliseTest(unittest.TestCase):
    def test_aguarda_substituicao_da_lista_antes_de_ler_contador(self):
        page = MagicMock()
        lista_anterior = page.query_selector.return_value

        abrir_lista_certifica(page, "2")

        page.wait_for_function.assert_called_once_with(
            "(elemento) => !elemento.isConnected",
            arg=lista_anterior,
            timeout=300000,
        )

    def test_le_as_duas_paginas_de_51_requerimentos(self):
        page = MagicMock()
        pagina_atual = MagicMock()
        proxima_pagina = MagicMock()
        page.query_selector.side_effect = [pagina_atual, proxima_pagina]
        primeira = [{"num_req": f"{numero:05d}/26"} for numero in range(50)]
        segunda = [{"num_req": "00050/26"}]

        with patch("core.downloader_certifica.abrir_lista_certifica"), patch(
            "core.downloader_certifica.obter_total_registros", return_value=51
        ), patch(
            "core.downloader_certifica.obter_requerimentos_certifica",
            side_effect=[primeira, segunda],
        ):
            resultado = ler_requerimentos_do_tipo(page, "2")

        self.assertEqual(resultado, primeira + segunda)
        proxima_pagina.click.assert_called_once()
        page.wait_for_function.assert_called_once_with(
            "(elemento) => !elemento.isConnected",
            arg=pagina_atual,
            timeout=300000,
        )

    def test_informa_erro_se_faltar_proxima_pagina(self):
        page = MagicMock()
        page.query_selector.side_effect = [MagicMock(), None]
        primeira = [{"num_req": f"{numero:05d}/26"} for numero in range(50)]

        with patch("core.downloader_certifica.abrir_lista_certifica"), patch(
            "core.downloader_certifica.obter_total_registros", return_value=51
        ), patch(
            "core.downloader_certifica.obter_requerimentos_certifica",
            return_value=primeira,
        ):
            with self.assertRaisesRegex(RuntimeError, "50 de 51"):
                ler_requerimentos_do_tipo(page, "2")

    def test_analisa_imediatamente_apenas_requerimentos_baixados(self):
        page = MagicMock()
        browser = MagicMock()
        browser.new_page.return_value = page
        browser.is_closed.return_value = False
        playwright = MagicMock()
        playwright.chromium.launch_persistent_context.return_value = browser
        gerenciador_playwright = MagicMock()
        gerenciador_playwright.__enter__.return_value = playwright
        eventos = []
        requerimentos = {
            "1": [{"num_req": "00001/26", "link": "url-1"}],
            "2": [{"num_req": "00002/26", "link": "url-2"}],
        }

        def processar_requerimento(_, req, somente_anexos):
            eventos.append(f"download:{req['num_req']}")
            return req["num_req"] == "00001/26"

        def analisar_requerimento(numero):
            eventos.append(f"analise:{numero}")

        with patch(
            "core.downloader_certifica.sync_playwright",
            return_value=gerenciador_playwright,
        ), patch("core.downloader_certifica.aguardar_login_certifica"), patch(
            "core.downloader_certifica.ler_requerimentos_do_tipo",
            side_effect=lambda _, tipo: requerimentos[tipo],
        ), patch(
            "core.downloader_certifica.obter_requerimentos_pendentes",
            side_effect=lambda numeros: numeros,
        ), patch(
            "core.downloader_certifica.processar_requerimento_certifica",
            side_effect=processar_requerimento,
        ):
            baixar_documentos_certifica(
                lambda: "3",
                lambda: "T",
                lambda _: None,
                analisar_requerimento,
                aguardar_enter=False,
            )

        self.assertEqual(
            eventos,
            [
                "download:00001/26",
                "analise:00001/26",
                "download:00002/26",
            ],
        )


if __name__ == "__main__":
    unittest.main()
