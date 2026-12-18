import json
import tempfile
import unittest
from contextlib import redirect_stdout
from datetime import date, datetime, timedelta
from io import StringIO
from pathlib import Path
from unittest.mock import MagicMock, call, patch

from openpyxl import Workbook, load_workbook

from main import finalizar_ciclo_auto
from core.analyzer import AnalisadorRequerimentos
from core.downloader_certifica import (
    abrir_lista_certifica,
    baixar_documentos_certifica,
    _encontrar_opcao_documento_analisado,
    extrair_exigencias_especificacoes_auto,
    ler_requerimentos_do_tipo,
    preencher_exigencias_certifica_auto,
)
from core.menu import exibir_menu
from core.log_print import log_info
from core.utils import processar_requerimentos_excel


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
    def test_acrescenta_situacao_sem_alterar_linhas_existentes(self):
        with tempfile.TemporaryDirectory() as diretorio:
            caminho_excel = Path(diretorio) / "ORCN.xlsx"
            pasta_req = Path(diretorio) / "_26.12345"
            pasta_req.mkdir()
            (pasta_req / "26.12345.json").write_text(
                json.dumps({"requerimento": {"num_req": "26.12345"}}),
                encoding="utf-8",
            )
            workbook = Workbook()
            planilha = workbook.active
            planilha.title = "Requerimentos-Análise"
            planilha.append([f"Coluna {coluna}" for coluna in range(1, 12)])
            planilha.append(["Simplificada", "26.12345", None, None, None, None,
                            None, None, date.today(), "Situação antiga", "Observação"])
            planilha.append(["Simplificada", "26.12345", None, None, None, None,
                            None, None, date.today() - timedelta(days=1), None, None])
            outra = workbook.create_sheet("Outra")
            outra["A1"] = "Preservado"
            workbook.save(caminho_excel)
            workbook.close()

            with patch("core.utils.EXCEL_PATH", str(caminho_excel)), patch(
                "core.utils.EXCEL_SHEET_NAME", "Requerimentos-Análise"
            ), patch("core.utils.REQUERIMENTOS_PATH", str(diretorio)):
                processar_requerimentos_excel("26.12345")
                processar_requerimentos_excel(
                    "26.12345", situacao="Exigência:\n1. Corrigir o RACT."
                )
                processar_requerimentos_excel(
                    "26.12345", situacao="Exigência:\n1. Corrigir o RACT."
                )
                processar_requerimentos_excel("26.12345", situacao="Em aprovação")
                processar_requerimentos_excel(
                    "26.12345", situacao="Exigência:\n1. Corrigir o RACT."
                )

            workbook = load_workbook(caminho_excel)
            planilha = workbook["Requerimentos-Análise"]
            self.assertEqual(planilha.max_row, 6)
            self.assertEqual(planilha.cell(row=2, column=10).value, "Situação antiga")
            self.assertEqual(planilha.cell(row=2, column=11).value, "Observação")
            self.assertIsNone(planilha.cell(row=3, column=10).value)
            self.assertEqual(planilha.cell(row=4, column=2).value, "26.12345")
            self.assertEqual(planilha.cell(row=4, column=10).value,
                             "Exigência:\n1. Corrigir o RACT.")
            self.assertEqual(planilha.cell(row=5, column=10).value, "Em aprovação")
            self.assertEqual(planilha.cell(row=6, column=10).value,
                             "Exigência:\n1. Corrigir o RACT.")
            self.assertEqual(workbook["Outra"]["A1"].value, "Preservado")
            workbook.close()


class AnalisarRequerimentoAutoTest(unittest.TestCase):
    def test_finalizacao_inclui_todos_os_concluidos_sem_reanalisar_os_do_ciclo(self):
        analisador = MagicMock()
        analisador.resultados_analise = [
            {"numero_requerimento": "26.00001"},
            {"numero_requerimento": "26.00004"},
        ]
        analisador.status_por_requerimento = {}
        status = {
            "00001/26": {"status": "completed"},
            "00002/26": {"status": "completed"},
            "00003/26": {"status": "completed"},
            "00004/26": {"status": "failed"},
        }
        requerimentos = [
            {"num_req": "00001/26", "link": "url-1"},
            {"num_req": "00002/26", "link": "url-2"},
            {"num_req": "00004/26", "link": "url-4"},
        ]
        pagina = MagicMock()
        saida = StringIO()

        with redirect_stdout(saida), patch(
            "main.carregar_log_downloads", return_value=status
        ), patch("main.preencher_exigencias_certifica_auto") as preencher:
            finalizar_ciclo_auto(pagina, requerimentos, analisador)

        self.assertIn(
            "Preenchimento de exigências (se houver):",
            saida.getvalue(),
        )

        self.assertEqual(
            analisador.analisar_requerimento_auto.call_args_list,
            [call("00002/26"), call("00003/26")],
        )
        self.assertEqual(
            analisador.resultados_analise,
            [{"numero_requerimento": "26.00001"}],
        )
        analisador.finalizar_analise_auto.assert_called_once_with()
        preencher.assert_called_once_with(
            pagina,
            [
                {"num_req": "00001/26", "link": "url-1"},
                {"num_req": "00002/26", "link": "url-2"},
                {"num_req": "00003/26"},
            ],
            analisador.status_por_requerimento,
            analisador.resultados_analise,
        )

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

        processar_excel.assert_not_called()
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
                "core.analyzer.processar_requerimentos_excel"
            ) as processar_excel, patch.object(
                analisador, "_compilar_latex_para_pdf", side_effect=lambda caminho: caminho
            ):
                analisador.finalizar_analise_auto()

            self.assertEqual(
                processar_excel.call_args_list,
                [
                    call(numero, situacao=analisador.status_por_requerimento[numero])
                    for numero in ("25.99999", "26.00001", "26.00002")
                ],
            )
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


class ExigenciasCertificaAutoTest(unittest.TestCase):
    def test_busca_na_caixa_geral_quando_concluido_nao_esta_nas_listas(self):
        page = MagicMock()
        situacao = (
            "Exigência:\n1. Informar nome(s) do(s) modelo(s) conforme CCT."
        )
        with patch(
            "core.downloader_certifica.carregar_log_downloads",
            return_value={"00001/26": {"status": "completed"}},
        ), patch(
            "core.downloader_certifica._buscar_link_requerimento_caixa_geral",
            return_value="url-localizada",
        ) as buscar, patch(
            "core.downloader_certifica._abrir_aba_exigencias_certifica_auto",
            side_effect=RuntimeError("teste"),
        ) as abrir, patch("core.downloader_certifica.log_erro"):
            preencher_exigencias_certifica_auto(
                page, [{"num_req": "00001/26"}], {"26.00001": situacao}
            )

        buscar.assert_called_once_with(page, "00001/26")
        abrir.assert_called_once_with(page, "url-localizada", "00001/26")

    def test_cria_uma_descricao_por_subitem_repetindo_o_item_pai(self):
        situacao = (
            "Exigência:\n"
            "1. Incluir no campo Produto | Especificações Adicionais a informação:\n"
            "  – Primeiro subitem.\n"
            "  – Segundo subitem.\n"
            "2. Exigência de outro tipo."
        )

        descricoes, sem_regra = extrair_exigencias_especificacoes_auto(situacao)

        self.assertEqual(
            descricoes,
            [
                "Incluir no campo Produto | Especificações Adicionais a informação:\n"
                "– Primeiro subitem.",
                "Incluir no campo Produto | Especificações Adicionais a informação:\n"
                "– Segundo subitem.",
            ],
        )
        self.assertEqual(sem_regra, ["2. Exigência de outro tipo."])

    def test_sem_subitens_usa_o_texto_completo_do_item(self):
        situacao = (
            "Exigência:\n"
            "3. Incluir no campo Produto | Especificações Adicionais a informação:"
        )

        descricoes, sem_regra = extrair_exigencias_especificacoes_auto(situacao)

        self.assertEqual(
            descricoes,
            [
                "Incluir no campo Produto | Especificações Adicionais a informação:"
            ],
        )
        self.assertEqual(sem_regra, [])

    def test_divergencia_especificacoes_ignora_todos_os_subitens(self):
        situacao = (
            "Exigência:\n"
            "1. Preencher ESPECIFICAÇÕES conforme CCT - há divergência(s).\n"
            "  – Primeira divergência.\n"
            "  – Segunda divergência."
        )

        descricoes, sem_regra = extrair_exigencias_especificacoes_auto(situacao)

        self.assertEqual(
            descricoes,
            ["Preencher ESPECIFICAÇÕES conforme CCT - há divergência(s)."],
        )
        self.assertEqual(sem_regra, [])

    def test_confirmar_nome_comercial_usa_todo_o_texto_da_exigencia(self):
        situacao = (
            "Exigência:\n"
            '1. Confirmar o nome comercial do(s) modelo(s) como sendo "Modelo A" '
            "ou corrigir informação cadastrada no sistema.\n"
            "2. Confirmar o nome comercial do(s) modelo(s) como sendo:\n"
            "  – Modelo B\n"
            "  – Modelo C"
        )

        descricoes, sem_regra = extrair_exigencias_especificacoes_auto(situacao)

        self.assertEqual(
            descricoes,
            [
                'Confirmar o nome comercial do(s) modelo(s) como sendo "Modelo A" '
                "ou corrigir informação cadastrada no sistema.",
                "Confirmar o nome comercial do(s) modelo(s) como sendo:\n"
                "– Modelo B\n"
                "– Modelo C",
            ],
        )
        self.assertEqual(sem_regra, [])

    def test_informar_data_usa_todo_o_texto_da_exigencia(self):
        situacao = (
            "Exigência:\n"
            '1. Informar "Data de Emissão do CCT" conforme CCT.\n'
            '2. Informar "Data de Validade do Certificado" conforme CCT.\n'
            '3. Informar "Data de Emissão do CCT" conforme CCT:\n'
            "  – Data indicada no certificado.\n"
            "  – Conferir também a data de validade."
        )

        descricoes, sem_regra = extrair_exigencias_especificacoes_auto(situacao)

        self.assertEqual(
            descricoes,
            [
                'Informar "Data de Emissão do CCT" conforme CCT.',
                'Informar "Data de Validade do Certificado" conforme CCT.',
                'Informar "Data de Emissão do CCT" conforme CCT:\n'
                "– Data indicada no certificado.\n"
                "– Conferir também a data de validade.",
            ],
        )
        self.assertEqual(sem_regra, [])

    def test_numero_certificado_divergente_gera_exigencia_para_cct_e_ract(self):
        page = MagicMock()
        painel = MagicMock()
        aba_exigencias = MagicMock()
        botao_incluir = MagicMock()
        botao_salvar = MagicMock()
        linhas = MagicMock()
        descricao_exigencia = (
            "O Número do Certificado (CCT) informado no Certifica não "
            "corresponde ao número que consta no CCT anexo ao requerimento. "
            "Favor verificar e realizar os ajustes devidos."
        )
        rotulo_cct = "CCT - Certificado de Conformidade Técnica — Certificado_123.pdf"
        rotulo_ract = (
            "RACT - Relatório de Avaliação da Conformidade Técnica — Relatorio_RACT.pdf"
        )
        linha_cct = (
            f"Características Técnicas erradas {rotulo_cct} {descricao_exigencia}"
        )
        linha_ract = (
            f"Características Técnicas erradas {rotulo_ract} {descricao_exigencia}"
        )
        linhas.all_inner_texts.side_effect = [
            [],
            [linha_cct],
            [linha_cct, linha_ract],
        ]
        combos = MagicMock()
        combos.count.return_value = 2
        motivo = MagicMock()
        documento = MagicMock()
        combos.nth.side_effect = lambda indice: [motivo, documento][indice]
        documento.locator.return_value.all_text_contents.return_value = [
            "-- Selecione --",
            rotulo_cct,
            rotulo_ract,
        ]
        descricao = MagicMock()

        page.get_by_role.side_effect = lambda role, **kwargs: (
            aba_exigencias if role == "tab" else painel
        )

        def obter_controle_painel(role, **kwargs):
            if role == "button" and kwargs.get("name") == "Incluir":
                return botao_incluir
            if role == "button" and kwargs.get("name") == "Salvar":
                return botao_salvar
            if role == "combobox":
                return combos
            if role == "textbox":
                return descricao
            if role == "row":
                return linhas
            raise AssertionError(f"Controle inesperado: {role} {kwargs}")

        painel.get_by_role.side_effect = obter_controle_painel
        resultados_analise = [
            {
                "numero_requerimento": "26.00001",
                "documentos_analisados": [
                    {
                        "tipo": "cct",
                        "nome_arquivo": (
                            "[CCT - Certificado de Conformidade Técnica]"
                            "[2026.01.01 00h00m00s]"
                            "[Certificado_123 - Análise técnica].pdf"
                        ),
                    },
                    {
                        "tipo": "ract",
                        "nome_arquivo": (
                            "[RACT - Relatório de Avaliação da Conformidade Técnica]"
                            "[2026.01.01 00h00m00s]"
                            "[Relatorio_RACT - análise técnica].pdf"
                        ),
                    },
                ],
            }
        ]

        with patch(
            "core.downloader_certifica.carregar_log_downloads",
            return_value={"00001/26": {"status": "completed"}},
        ), patch("core.downloader_certifica.log_info"), patch(
            "core.downloader_certifica.log_erro"
        ) as log_erro:
            preencher_exigencias_certifica_auto(
                page,
                [{"num_req": "00001/26", "link": "url-1"}],
                {"26.00001": f"Exigência:\n1. {descricao_exigencia}"},
                resultados_analise,
            )

        log_erro.assert_not_called()
        self.assertEqual(botao_incluir.click.call_count, 2)
        self.assertEqual(botao_salvar.click.call_count, 2)
        self.assertEqual(
            motivo.select_option.call_args_list,
            [
                call(label="Características Técnicas erradas"),
                call(label="Características Técnicas erradas"),
            ],
        )
        self.assertEqual(
            documento.select_option.call_args_list,
            [
                call(label=rotulo_cct),
                call(label=rotulo_ract),
            ],
        )
        self.assertEqual(
            descricao.fill.call_args_list,
            [call(descricao_exigencia), call(descricao_exigencia)],
        )
        log_erro.assert_not_called()

    def test_numero_certificado_divergente_requer_cct_e_ract_analisados(self):
        page = MagicMock()
        descricao = (
            "O Número do Certificado (CCT) informado no Certifica não "
            "corresponde ao número que consta no CCT anexo ao requerimento. "
            "Favor verificar e realizar os ajustes devidos."
        )

        with patch(
            "core.downloader_certifica.carregar_log_downloads",
            return_value={"00001/26": {"status": "completed"}},
        ), patch("core.downloader_certifica.log_erro") as log_erro:
            preencher_exigencias_certifica_auto(
                page,
                [{"num_req": "00001/26", "link": "url-1"}],
                {"26.00001": f"Exigência:\n1. {descricao}"},
                [
                    {
                        "numero_requerimento": "26.00001",
                        "documentos_analisados": [
                            {
                                "tipo": "cct",
                                "nome_arquivo": "Certificado_123.pdf",
                            }
                        ],
                    }
                ],
            )

        page.goto.assert_not_called()
        log_erro.assert_called_once()
        self.assertIn("tanto o CCT quanto o RACT", log_erro.call_args.args[0])

    def test_reconhece_exigencia_de_cnpj_do_solicitante_apos_a_atual(self):
        situacao = (
            "Exigência:\n"
            '1. "CPF/CPNJ Solicitante" do Solicitante informado(s) no Certifica '
            "não consta(m) no CCT - favor verificar/corrigir, nos termos do item "
            "6.6.8.1. do Ato nº 4083, de 31 de julho de 2020.\n"
            '2. Informar o número do CPNJ do Solicitante no CCT com o formato '
            '"CNPJ: XX.XXX.XXX/XXXX-XX".'
        )

        descricoes, sem_regra = extrair_exigencias_especificacoes_auto(situacao)

        self.assertEqual(
            descricoes,
            [
                '"CPF/CPNJ Solicitante" do Solicitante informado(s) no Certifica '
                "não consta(m) no CCT - favor verificar/corrigir, nos termos do item "
                "6.6.8.1. do Ato nº 4083, de 31 de julho de 2020.",
                'Informar o número do CPNJ do Solicitante no CCT com o formato '
                '"CNPJ: XX.XXX.XXX/XXXX-XX".'
            ],
        )
        self.assertEqual(sem_regra, [])

    def test_inclui_as_duas_exigencias_de_cnpj_com_mesmo_motivo_e_documento(self):
        page = MagicMock()
        painel = MagicMock()
        aba_exigencias = MagicMock()
        botao_incluir = MagicMock()
        botao_salvar = MagicMock()
        linhas = MagicMock()
        exigencia_solicitante = (
            '"CPF/CPNJ Solicitante" do Solicitante informado(s) no Certifica '
            "não consta(m) no CCT - favor verificar/corrigir, nos termos do item "
            "6.6.8.1. do Ato nº 4083, de 31 de julho de 2020."
        )
        exigencia_cnpj = (
            'Informar o número do CPNJ do Solicitante no CCT com o formato '
            '"CNPJ: XX.XXX.XXX/XXXX-XX".'
        )
        linhas.all_inner_texts.side_effect = [
            [],
            [f"Características Técnicas erradas {exigencia_solicitante}"],
            [
                f"Características Técnicas erradas {exigencia_solicitante}",
                f"Características Técnicas erradas {exigencia_cnpj}",
            ],
        ]
        combos = MagicMock()
        combos.count.return_value = 0
        motivo = MagicMock()
        documento = MagicMock()
        combos.nth.side_effect = lambda indice: [motivo, documento][indice]
        botao_incluir.click.side_effect = lambda: setattr(
            combos.count, "return_value", 0
        )
        documento.wait_for.side_effect = lambda **_kwargs: setattr(
            combos.count, "return_value", 2
        )
        descricao = MagicMock()

        page.get_by_role.side_effect = lambda role, **kwargs: (
            aba_exigencias
            if role == "tab" and kwargs.get("name") == "Exigências"
            else painel
        )

        def obter_controle_painel(role, **kwargs):
            if role == "button" and kwargs.get("name") == "Incluir":
                return botao_incluir
            if role == "button" and kwargs.get("name") == "Salvar":
                return botao_salvar
            if role == "combobox":
                return combos
            if role == "textbox":
                return descricao
            if role == "row":
                return linhas
            raise AssertionError(f"Controle inesperado: {role} {kwargs}")

        painel.get_by_role.side_effect = obter_controle_painel
        situacao = (
            "Exigência:\n"
            f"1. {exigencia_solicitante}\n"
            f"2. {exigencia_cnpj}"
        )

        with patch(
            "core.downloader_certifica.carregar_log_downloads",
            return_value={"00001/26": {"status": "completed"}},
        ), patch("core.downloader_certifica.log_info"), patch(
            "core.downloader_certifica.log_erro"
        ) as log_erro:
            preencher_exigencias_certifica_auto(
                page,
                [{"num_req": "00001/26", "link": "url-1"}],
                {"26.00001": situacao},
            )

        self.assertEqual(
            motivo.select_option.call_args_list,
            [
                call(label="Características Técnicas erradas"),
                call(label="Características Técnicas erradas"),
            ],
        )
        self.assertEqual(
            documento.select_option.call_args_list,
            [
                call(label="-- Selecione --"),
                call(label="-- Selecione --"),
            ],
        )
        self.assertEqual(
            descricao.fill.call_args_list,
            [call(exigencia_solicitante), call(exigencia_cnpj)],
        )
        self.assertEqual(botao_salvar.click.call_count, 2)
        log_erro.assert_not_called()

    def test_reconhece_email_anatel_e_modelos_conforme_cct(self):
        situacao = (
            "Exigência:\n"
            "4. O e-mail certificacao@anatel.gov.br não é válido, deve-se informar "
            "um e-mail do próprio fabricante no respectivo cadastro no Certifica.\n"
            "5. Informar nome(s) do(s) modelo(s) conforme CCT. "
            "(Modelos não encontrados no CCT: ABC-1, ABC-2)"
        )

        descricoes, sem_regra = extrair_exigencias_especificacoes_auto(situacao)

        self.assertEqual(
            descricoes,
            [
                "O e-mail certificacao@anatel.gov.br não é válido, deve-se informar "
                "um e-mail do próprio fabricante no respectivo cadastro no Certifica.",
                "Informar nome(s) do(s) modelo(s) conforme CCT. "
                "(Modelos não encontrados no CCT: ABC-1, ABC-2)",
            ],
        )
        self.assertEqual(sem_regra, [])

    def test_expande_subitens_ract_e_ignora_ato_2436(self):
        situacao = (
            "Exigência:\n"
            "5. Registrar explicitamente no RACT a avaliação da conformidade, ou a\n"
            "não aplicabilidade, dos seguintes requisitos transversais vigentes\n"
            "aplicáveis:\n"
            "– Ato nº 2436, de 7 de março de 2023 - Requisitos mínimos mandatórios "
            "de segurança cibernética para avaliação da conformidade de equipamentos "
            "CPE (Customer Premises Equipment)\n"
            "– Ato nº 1234, de 1º de janeiro de 2024 - Outro requisito\n"
            "transversal."
        )

        descricoes, sem_regra = extrair_exigencias_especificacoes_auto(situacao)

        self.assertEqual(
            descricoes,
            [
                "Registrar explicitamente no RACT a avaliação da conformidade, ou a "
                "não aplicabilidade, dos seguintes requisitos transversais vigentes aplicáveis:\n"
                "– Ato nº 1234, de 1º de janeiro de 2024 - Outro requisito transversal."
            ],
        )
        self.assertEqual(sem_regra, [])

    def test_reconhece_exigencia_de_dispensa_de_ensaios_sar(self):
        situacao = (
            "Exigência:\n"
            "6. No caso de dispensa de ensaios de SAR - previstos no Ato nº 17865, "
            "de 30 de dezembro de 2023 - observar o Ato nº 4083, especificamente "
            "no item 6.6.8.3. Basta copiar e colar a opção de texto pertinente no CCT."
        )

        descricoes, sem_regra = extrair_exigencias_especificacoes_auto(situacao)

        self.assertEqual(
            descricoes,
            [
                "No caso de dispensa de ensaios de SAR - previstos no Ato nº 17865, "
                "de 30 de dezembro de 2023 - observar o Ato nº 4083, especificamente "
                "no item 6.6.8.3. Basta copiar e colar a opção de texto pertinente no CCT."
            ],
        )
        self.assertEqual(sem_regra, [])

    def test_associa_nome_local_ao_rotulo_original_do_ract(self):
        nome_local = (
            "[RACT - Relatório de Avaliação da Conformidade Técnica]"
            "[2026.01.01 00h00m00s][Relatorio_RACT - análise técnica].pdf"
        )

        self.assertEqual(
            _encontrar_opcao_documento_analisado(
                nome_local,
                ["-- Selecione --", "Relatorio_RACT.pdf", "Outro_RACT.pdf"],
                "ract",
            ),
            "Relatorio_RACT.pdf",
        )

    def test_associacao_ract_ambigua_falha_explicitamente(self):
        nome_local = (
            "[RACT - Relatório de Avaliação da Conformidade Técnica]"
            "[2026.01.01 00h00m00s][Relatorio_RACT - análise técnica].pdf"
        )

        with self.assertRaisesRegex(ValueError, "2 correspondências"):
            _encontrar_opcao_documento_analisado(
                nome_local,
                [
                    "Relatorio_RACT.pdf",
                    "Relatorio_RACT - análise técnica.pdf",
                ],
                "ract",
            )

    def test_associa_nome_local_ao_rotulo_original_do_cct(self):
        nome_local = (
            "[CCT - Certificado de Conformidade Técnica]"
            "[2026.01.01 00h00m00s][Certificado_123 - Análise técnica].pdf"
        )

        self.assertEqual(
            _encontrar_opcao_documento_analisado(
                nome_local,
                ["-- Selecione --", "Certificado_123.pdf"],
                "cct",
            ),
            "Certificado_123.pdf",
        )

    def test_associa_opcoes_com_tipo_e_nome_do_documento(self):
        casos = [
            ("CCT - Certificado de Conformidade Técnica", "Certificado - 123",
             "cct"),
            ("RACT - Relatório de Avaliação da Conformidade Técnica",
             "Relatorio_RACT", "ract"),
        ]
        for categoria, nome, tipo in casos:
            with self.subTest(tipo=tipo):
                rotulo = f"{categoria} — {nome}.pdf"
                self.assertEqual(
                    _encontrar_opcao_documento_analisado(
                        f"[{categoria}][2026.01.01 00h00m00s]"
                        f"[{nome} - descrição].pdf",
                        ["-- Selecione --", f"Outro documento — {nome}.pdf", rotulo],
                        tipo,
                    ),
                    rotulo,
                )

    def test_opcoes_identicas_do_mesmo_tipo_sao_ambiguas(self):
        categoria = "RACT - Relatório de Avaliação da Conformidade Técnica"
        rotulo = f"{categoria} — Relatorio.pdf"
        with self.assertRaisesRegex(ValueError, "2 correspondências"):
            _encontrar_opcao_documento_analisado(
                f"[{categoria}][2026.01.01 00h00m00s][Relatorio].pdf",
                [rotulo, rotulo],
                "ract",
            )

    def test_nao_associa_nome_igual_de_outro_tipo(self):
        categoria = "CCT - Certificado de Conformidade Técnica"
        with self.assertRaisesRegex(ValueError, "0 correspondências"):
            _encontrar_opcao_documento_analisado(
                f"[{categoria}][2026.01.01 00h00m00s][Documento].pdf",
                ["Outro documento — Documento.pdf"],
                "cct",
            )

    def test_ignora_exigencia_ract_sem_documento_analisado(self):
        page = MagicMock()
        situacao = (
            "Exigência:\n"
            "1. Registrar explicitamente no RACT a avaliação da conformidade, ou a "
            "não aplicabilidade, dos seguintes requisitos transversais vigentes aplicáveis:\n"
            "  – Ato nº 1234, de 1º de janeiro de 2024 - Outro requisito transversal."
        )

        with patch(
            "core.downloader_certifica.carregar_log_downloads",
            return_value={"00001/26": {"status": "completed"}},
        ), patch("core.downloader_certifica.log_erro") as log_erro:
            preencher_exigencias_certifica_auto(
                page,
                [{"num_req": "00001/26", "link": "url-1"}],
                {"26.00001": situacao},
                [
                    {
                        "numero_requerimento": "26.00001",
                        "documentos_analisados": [],
                    }
                ],
            )

        page.goto.assert_not_called()
        log_erro.assert_called_once()

    def test_nao_abre_requerimento_sem_status_completed(self):
        requerimentos = [{"num_req": "00001/26", "link": "url-1"}]
        situacoes = {
            "26.00001": (
                "Exigência:\n"
                "1. Incluir no campo Produto | Especificações Adicionais a informação:\n"
                "  – Subitem."
            )
        }

        for log_downloads in (
            {},
            {"00001/26": {"status": "failed"}},
            {"00001/26": {"status": "in_progress"}},
        ):
            with self.subTest(log_downloads=log_downloads):
                page = MagicMock()
                with patch(
                    "core.downloader_certifica.carregar_log_downloads",
                    return_value=log_downloads,
                ), patch("core.downloader_certifica.log_info"):
                    preencher_exigencias_certifica_auto(
                        page, requerimentos, situacoes
                    )

                page.goto.assert_not_called()

    def test_limite_da_descricao_impede_salvamento_truncado(self):
        titulo = "Incluir no campo Produto | Especificações Adicionais a informação:"
        tamanho_base = len(titulo) + 2 + len("– ")
        casos = [
            ("x" * (300 - tamanho_base), True),
            ("x" * (301 - tamanho_base), False),
            ("x" * (300 - tamanho_base - 1) + "😀", False),
        ]
        for texto, deve_salvar in casos:
            with self.subTest(deve_salvar=deve_salvar, fim=texto[-1]):
                painel = MagicMock()
                botao_incluir = MagicMock()
                botao_salvar = MagicMock()
                linhas = MagicMock()
                descricao = f"{titulo}\n– {texto}"
                linhas.all_inner_texts.side_effect = [
                    [], [" ".join(descricao.split())]
                ]
                combos = MagicMock()
                combos.count.return_value = 2
                painel.get_by_role.side_effect = lambda role, **kwargs: {
                    "row": linhas,
                    "combobox": combos,
                    "textbox": MagicMock(),
                    "button": botao_salvar,
                }[role]
                with patch(
                    "core.downloader_certifica.carregar_log_downloads",
                    return_value={"00001/26": {"status": "completed"}},
                ), patch(
                    "core.downloader_certifica._abrir_aba_exigencias_certifica_auto",
                    return_value=(painel, botao_incluir),
                ), patch("core.downloader_certifica.log_info"), patch(
                    "core.downloader_certifica.log_erro"
                ) as log_erro:
                    preencher_exigencias_certifica_auto(
                        MagicMock(),
                        [{"num_req": "00001/26", "link": "url-1"}],
                        {"26.00001": f"Exigência:\n1. {titulo}\n  – {texto}"},
                    )

                if deve_salvar:
                    botao_salvar.click.assert_called_once()
                    log_erro.assert_not_called()
                else:
                    botao_incluir.click.assert_not_called()
                    botao_salvar.click.assert_not_called()
                    log_erro.assert_called_once()
                    self.assertIn("300", log_erro.call_args.args[0])
                    self.assertIn("00001/26", log_erro.call_args.args[0])
                    self.assertIn("tratamento manual", log_erro.call_args.args[0])

    def test_ignora_racts_longos_e_continua_com_as_demais_exigencias(self):
        situacao = (
            "Exigência:\n"
            "1. Registrar explicitamente no RACT a avaliação da conformidade, ou a não "
            "aplicabilidade, dos seguintes requisitos transversais vigentes aplicáveis:\n"
            "  – Ato nº 17865, de 30 de dezembro de 2023 - Requisitos Técnicos quanto à "
            "exposição humana a campos elétricos, magnéticos e eletromagnéticos na faixa "
            "de radiofrequências entre 8,3 kHz e 300 GHz, na forma do Anexo a este Ato.\n"
            "  – Ato nº 16539, de 27 de novembro de 2023 - Requisitos Técnicos e "
            "Operacionais de Uso das faixas de frequências associadas aos serviços de "
            "interesse coletivo, prestados por sistemas terrestres.\n"
            "2. Informar nome(s) do(s) modelo(s) conforme CCT."
        )
        painel = MagicMock()
        botao_incluir = MagicMock()
        botao_salvar = MagicMock()
        linhas = MagicMock()
        linhas.all_inner_texts.side_effect = [
            [], ["Informar nome(s) do(s) modelo(s) conforme CCT."]
        ]
        combos = MagicMock()
        combos.count.return_value = 2
        campo_descricao = MagicMock()
        painel.get_by_role.side_effect = lambda role, **kwargs: {
            "row": linhas,
            "combobox": combos,
            "textbox": campo_descricao,
            "button": botao_salvar,
        }[role]
        with patch(
            "core.downloader_certifica.carregar_log_downloads",
            return_value={"00001/26": {"status": "completed"}},
        ), patch(
            "core.downloader_certifica._abrir_aba_exigencias_certifica_auto",
            return_value=(painel, botao_incluir),
        ), patch("core.downloader_certifica.log_info"), patch(
            "core.downloader_certifica.log_erro"
        ) as log_erro:
            preencher_exigencias_certifica_auto(
                MagicMock(),
                [{"num_req": "00001/26", "link": "url-1"}],
                {"26.00001": situacao},
                [{
                    "numero_requerimento": "26.00001",
                    "documentos_analisados": [
                        {"tipo": "ract", "nome_arquivo": "RACT.pdf"}
                    ],
                }],
            )

        self.assertEqual(log_erro.call_count, 2)
        botao_incluir.click.assert_called_once()
        botao_salvar.click.assert_called_once()
        campo_descricao.fill.assert_called_once_with(
            "Informar nome(s) do(s) modelo(s) conforme CCT."
        )

    def test_tenta_novamente_e_continua_apos_falha_de_uma_exigencia(self):
        page = MagicMock()
        painel = MagicMock()
        aba_exigencias = MagicMock()
        botao_incluir = MagicMock()
        botao_salvar = MagicMock()
        linhas = MagicMock()
        linhas.all_inner_texts.side_effect = [
            [],
            [],
            [],
            [
                "Características Técnicas erradas "
                "2. Informar nome(s) do(s) modelo(s) conforme CCT."
            ],
        ]
        botao_incluir.click.side_effect = [
            RuntimeError("falha temporária"),
            RuntimeError("falha persistente"),
            None,
        ]
        combos = MagicMock()
        combos.count.return_value = 2
        motivo = MagicMock()
        documento = MagicMock()
        combos.nth.side_effect = lambda indice: [motivo, documento][indice]
        descricao = MagicMock()

        page.get_by_role.side_effect = lambda role, **kwargs: (
            aba_exigencias if role == "tab" else painel
        )

        def obter_controle_painel(role, **kwargs):
            if role == "button" and kwargs.get("name") == "Incluir":
                return botao_incluir
            if role == "button" and kwargs.get("name") == "Salvar":
                return botao_salvar
            if role == "combobox":
                return combos
            if role == "textbox":
                return descricao
            if role == "row":
                return linhas
            raise AssertionError(f"Controle inesperado: {role} {kwargs}")

        painel.get_by_role.side_effect = obter_controle_painel
        situacao = (
            "Exigência:\n"
            "1. Incluir no campo Produto | Especificações Adicionais a informação:\n"
            "  – Subitem a cadastrar.\n"
            "2. Informar nome(s) do(s) modelo(s) conforme CCT."
        )

        with patch(
            "core.downloader_certifica.carregar_log_downloads",
            return_value={"00001/26": {"status": "completed"}},
        ), patch(
            "core.downloader_certifica.MAX_TENTATIVAS_EXIGENCIA_CERTIFICA",
            2,
        ), patch("core.downloader_certifica.log_info"), patch(
            "core.downloader_certifica.log_erro"
        ) as log_erro:
            preencher_exigencias_certifica_auto(
                page,
                [{"num_req": "00001/26", "link": "url-1"}],
                {"26.00001": situacao},
            )

        self.assertEqual(page.goto.call_count, 3)
        self.assertEqual(botao_incluir.click.call_count, 3)
        botao_salvar.click.assert_called_once()
        descricao.fill.assert_called_once_with(
            "Informar nome(s) do(s) modelo(s) conforme CCT."
        )
        log_erro.assert_called_once()
        self.assertIn(
            "Não foi possível cadastrar a exigência no Certifica após 2 tentativas",
            log_erro.call_args.args[0],
        )
        self.assertIn(
            "Incluir no campo Produto | Especificações Adicionais a informação:",
            log_erro.call_args.args[0],
        )

    def test_confere_se_exigencia_foi_salva_antes_de_tentar_novamente(self):
        page = MagicMock()
        painel = MagicMock()
        aba_exigencias = MagicMock()
        botao_incluir = MagicMock()
        botao_incluir.wait_for.side_effect = [
            None,
            RuntimeError("timeout após salvar"),
            None,
        ]
        botao_salvar = MagicMock()
        linhas = MagicMock()
        linhas.all_inner_texts.side_effect = [
            [],
            [
                "Características Técnicas erradas "
                "1. Informar nome(s) do(s) modelo(s) conforme CCT."
            ],
        ]
        combos = MagicMock()
        combos.count.return_value = 2
        motivo = MagicMock()
        documento = MagicMock()
        combos.nth.side_effect = lambda indice: [motivo, documento][indice]
        descricao = MagicMock()

        page.get_by_role.side_effect = lambda role, **kwargs: (
            aba_exigencias if role == "tab" else painel
        )

        def obter_controle_painel(role, **kwargs):
            if role == "button" and kwargs.get("name") == "Incluir":
                return botao_incluir
            if role == "button" and kwargs.get("name") == "Salvar":
                return botao_salvar
            if role == "combobox":
                return combos
            if role == "textbox":
                return descricao
            if role == "row":
                return linhas
            raise AssertionError(f"Controle inesperado: {role} {kwargs}")

        painel.get_by_role.side_effect = obter_controle_painel
        situacao = (
            "Exigência:\n"
            "1. Informar nome(s) do(s) modelo(s) conforme CCT."
        )

        with patch(
            "core.downloader_certifica.carregar_log_downloads",
            return_value={"00001/26": {"status": "completed"}},
        ), patch("core.downloader_certifica.log_info") as log_info, patch(
            "core.downloader_certifica.log_erro"
        ) as log_erro:
            preencher_exigencias_certifica_auto(
                page,
                [{"num_req": "00001/26", "link": "url-1"}],
                {"26.00001": situacao},
            )

        self.assertEqual(page.goto.call_count, 2)
        botao_incluir.click.assert_called_once()
        botao_salvar.click.assert_called_once()
        log_erro.assert_not_called()
        self.assertTrue(
            any(
                "já foi cadastrada no Certifica" in chamada.args[0]
                for chamada in log_info.call_args_list
            )
        )

    def test_preenche_campos_mapeados_salva_e_nao_envia_a_exigencia(self):
        page = MagicMock()
        painel = MagicMock()
        aba_exigencias = MagicMock()
        botao_incluir = MagicMock()
        botao_salvar = MagicMock()
        linhas = MagicMock()
        linhas.all_inner_texts.side_effect = [
            [],
            [
                "Pedido de informação INFORMATIVA "
                "1. Incluir no campo Produto | Especificações Adicionais a informação:\n"
                "– Subitem de teste."
            ],
            [
                "Pedido de informação INFORMATIVA "
                "1. Incluir no campo Produto | Especificações Adicionais a informação:\n"
                "– Subitem de teste.",
                "Características Técnicas erradas "
                "2. Registrar explicitamente no RACT a avaliação da conformidade, ou a "
                "não aplicabilidade, dos seguintes requisitos transversais vigentes aplicáveis:\n"
                "– Ato nº 1234, de 1º de janeiro de 2024 - Outro requisito transversal.",
            ],
            [
                "Pedido de informação INFORMATIVA "
                "1. Incluir no campo Produto | Especificações Adicionais a informação:\n"
                "– Subitem de teste.",
                "Características Técnicas erradas "
                "2. Registrar explicitamente no RACT a avaliação da conformidade, ou a "
                "não aplicabilidade, dos seguintes requisitos transversais vigentes aplicáveis:\n"
                "– Ato nº 1234, de 1º de janeiro de 2024 - Outro requisito transversal.",
                "Documento com informação inconsistente "
                "3. No caso de dispensa de ensaios de SAR - previstos no Ato nº 17865, "
                "de 30 de dezembro de 2023 - observar o Ato nº 4083, especificamente "
                "no item 6.6.8.3. Basta copiar e colar a opção de texto pertinente no CCT.",
            ],
            [
                "Pedido de informação INFORMATIVA "
                "1. Incluir no campo Produto | Especificações Adicionais a informação:\n"
                "– Subitem de teste.",
                "Características Técnicas erradas "
                "2. Registrar explicitamente no RACT a avaliação da conformidade, ou a "
                "não aplicabilidade, dos seguintes requisitos transversais vigentes aplicáveis:\n"
                "– Ato nº 1234, de 1º de janeiro de 2024 - Outro requisito transversal.",
                "Documento com informação inconsistente "
                "3. No caso de dispensa de ensaios de SAR - previstos no Ato nº 17865, "
                "de 30 de dezembro de 2023 - observar o Ato nº 4083, especificamente "
                "no item 6.6.8.3. Basta copiar e colar a opção de texto pertinente no CCT.",
                "Características Técnicas erradas "
                '4. Informar o número do CPNJ do Solicitante no CCT com o formato '
                '"CNPJ: XX.XXX.XXX/XXXX-XX".',
            ],
            [
                "Pedido de informação INFORMATIVA "
                "1. Incluir no campo Produto | Especificações Adicionais a informação:\n"
                "– Subitem de teste.",
                "Características Técnicas erradas "
                "2. Registrar explicitamente no RACT a avaliação da conformidade, ou a "
                "não aplicabilidade, dos seguintes requisitos transversais vigentes aplicáveis:\n"
                "– Ato nº 1234, de 1º de janeiro de 2024 - Outro requisito transversal.",
                "Documento com informação inconsistente "
                "3. No caso de dispensa de ensaios de SAR - previstos no Ato nº 17865, "
                "de 30 de dezembro de 2023 - observar o Ato nº 4083, especificamente "
                "no item 6.6.8.3. Basta copiar e colar a opção de texto pertinente no CCT.",
                "Características Técnicas erradas "
                '4. Informar o número do CPNJ do Solicitante no CCT com o formato '
                '"CNPJ: XX.XXX.XXX/XXXX-XX".',
                "Características Técnicas erradas "
                "5. Preencher ESPECIFICAÇÕES conforme CCT - há divergência(s).",
            ],
        ]
        combos = MagicMock()
        combos.count.return_value = 0
        motivo = MagicMock()
        documento = MagicMock()
        combos.nth.side_effect = lambda indice: [motivo, documento][indice]
        botao_incluir.click.side_effect = lambda: setattr(
            combos.count, "return_value", 0
        )

        def aguardar_documento_visivel(**_kwargs):
            combos.count.return_value = 2

        documento.wait_for.side_effect = aguardar_documento_visivel
        documento.locator.return_value.all_text_contents.return_value = [
            "-- Selecione --",
            "Relatorio_RACT.pdf",
            "Certificado_123.pdf",
        ]
        descricao = MagicMock()

        page.get_by_role.side_effect = lambda role, **kwargs: (
            aba_exigencias
            if role == "tab" and kwargs.get("name") == "Exigências"
            else painel
        )

        def obter_controle_painel(role, **_kwargs):
            if role == "button" and _kwargs.get("name") == "Incluir":
                return botao_incluir
            if role == "button" and _kwargs.get("name") == "Salvar":
                return botao_salvar
            if role == "combobox":
                return combos
            if role == "textbox":
                return descricao
            if role == "row":
                return linhas
            raise AssertionError(f"Controle inesperado: {role} {_kwargs}")

        painel.get_by_role.side_effect = obter_controle_painel
        situacao = (
            "Exigência:\n"
            "1. Incluir no campo Produto | Especificações Adicionais a informação:\n"
            "  – Subitem de teste.\n"
            "2. Registrar explicitamente no RACT a avaliação da conformidade, ou a "
            "não aplicabilidade, dos seguintes requisitos transversais vigentes aplicáveis:\n"
            "  – Ato nº 2436, de 7 de março de 2023 - Requisitos mínimos mandatórios "
            "de segurança cibernética para avaliação da conformidade de equipamentos "
            "CPE (Customer Premises Equipment)\n"
            "  – Ato nº 1234, de 1º de janeiro de 2024 - Outro requisito transversal."
            "\n"
            "3. No caso de dispensa de ensaios de SAR - previstos no Ato nº 17865, "
            "de 30 de dezembro de 2023 - observar o Ato nº 4083, especificamente "
            "no item 6.6.8.3. Basta copiar e colar a opção de texto pertinente no CCT.\n"
            '4. Informar o número do CPNJ do Solicitante no CCT com o formato '
            '"CNPJ: XX.XXX.XXX/XXXX-XX".\n'
            "5. Preencher ESPECIFICAÇÕES conforme CCT - há divergência(s).\n"
            "  – Primeira divergência.\n"
            "  – Segunda divergência."
        )
        resultados_analise = [
            {
                "numero_requerimento": "26.00001",
                "documentos_analisados": [
                    {
                        "tipo": "ract",
                        "nome_arquivo": (
                            "[RACT - Relatório de Avaliação da Conformidade Técnica]"
                            "[2026.01.01 00h00m00s][Relatorio_RACT - análise técnica].pdf"
                        ),
                    },
                    {
                        "tipo": "cct",
                        "nome_arquivo": (
                            "[CCT - Certificado de Conformidade Técnica]"
                            "[2026.01.01 00h00m00s][Certificado_123 - Análise técnica].pdf"
                        ),
                    },
                ],
            }
        ]

        with patch(
            "core.downloader_certifica.carregar_log_downloads",
            return_value={"00001/26": {"status": "completed"}},
        ), patch("core.downloader_certifica.log_info"):
            preencher_exigencias_certifica_auto(
                page,
                [{"num_req": "00001/26", "link": "url-1"}],
                {"26.00001": situacao},
                resultados_analise,
            )

        self.assertEqual(page.goto.call_args.args[0], "url-1")
        self.assertEqual(motivo.wait_for.call_count, 5)
        self.assertEqual(documento.wait_for.call_count, 5)
        self.assertEqual(
            motivo.select_option.call_args_list,
            [
                call(label="Características Técnicas erradas"),
                call(label="Características Técnicas erradas"),
                call(label="Documento com informação inconsistente"),
                call(label="Características Técnicas erradas"),
                call(label="Características Técnicas erradas"),
            ],
        )
        self.assertEqual(
            documento.select_option.call_args_list,
            [
                call(label="-- Selecione --"),
                call(label="Relatorio_RACT.pdf"),
                call(label="Certificado_123.pdf"),
                call(label="-- Selecione --"),
                call(label="-- Selecione --"),
            ],
        )
        self.assertEqual(
            descricao.fill.call_args_list,
            [
                call(
                    "Incluir no campo Produto | Especificações Adicionais a informação:\n"
                    "– Subitem de teste."
                ),
                call(
                    "Registrar explicitamente no RACT a avaliação da conformidade, ou a "
                    "não aplicabilidade, dos seguintes requisitos transversais vigentes aplicáveis:\n"
                    "– Ato nº 1234, de 1º de janeiro de 2024 - Outro requisito transversal."
                ),
                call(
                    "No caso de dispensa de ensaios de SAR - previstos no Ato nº 17865, "
                    "de 30 de dezembro de 2023 - observar o Ato nº 4083, especificamente "
                    "no item 6.6.8.3. Basta copiar e colar a opção de texto pertinente no CCT."
                ),
                call(
                    'Informar o número do CPNJ do Solicitante no CCT com o formato '
                    '"CNPJ: XX.XXX.XXX/XXXX-XX".'
                ),
                call("Preencher ESPECIFICAÇÕES conforme CCT - há divergência(s)."),
            ],
        )
        self.assertEqual(botao_salvar.click.call_count, 5)
        self.assertFalse(
            any(
                chamada.args[0] == "button"
                and chamada.kwargs.get("name") == "Enviar Exigência"
                for chamada in painel.get_by_role.call_args_list
            )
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
        browser.close.side_effect = lambda: eventos.append("close")
        requerimentos = {
            "1": [
                {"num_req": "00001/26", "link": "url-1"},
                {"num_req": "00003/26", "link": "url-3"},
            ],
            "2": [{"num_req": "00002/26", "link": "url-2"}],
        }

        def processar_requerimento(_, req, somente_anexos):
            eventos.append(f"download:{req['num_req']}")
            log_info(f"Detalhes internos de {req['num_req']}")
            return req["num_req"] == "00001/26"

        def analisar_requerimento(numero):
            eventos.append(f"analise:{numero}")

        def finalizar_ciclo(pagina, requerimentos_ciclo):
            self.assertIs(pagina, page)
            self.assertEqual(
                [req["num_req"] for req in requerimentos_ciclo],
                ["00001/26", "00003/26", "00002/26"],
            )
            eventos.append("finalizar")

        def ler_lista(_, tipo):
            log_info(f"Abrindo lista do tipo {tipo}...")
            return requerimentos[tipo]

        saida = StringIO()
        with redirect_stdout(saida), patch(
            "core.downloader_certifica.sync_playwright",
            return_value=gerenciador_playwright,
        ), patch("core.downloader_certifica.aguardar_login_certifica"), patch(
            "core.downloader_certifica.ler_requerimentos_do_tipo",
            side_effect=ler_lista,
        ), patch(
            "core.downloader_certifica.obter_requerimentos_pendentes",
            side_effect=lambda numeros: [n for n in numeros if n != "00003/26"],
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
                ao_finalizar_ciclo=finalizar_ciclo,
                modo_auto=True,
            )

        log_terminal = saida.getvalue()
        self.assertIn("⏳ 2 requerimento(s) serão processados", log_terminal)
        self.assertIn("▶️  Requerimento 1/2: 00001/26", log_terminal)
        self.assertIn("▶️  Requerimento 2/2: 00002/26", log_terminal)
        self.assertNotIn("Abrindo lista do tipo", log_terminal)
        self.assertNotIn("Total de requerimentos lidos", log_terminal)
        self.assertNotIn("Detalhes internos de", log_terminal)
        self.assertNotIn("DOWNLOAD CERTIFICA", log_terminal)

        self.assertEqual(
            eventos,
            [
                "download:00001/26",
                "analise:00001/26",
                "download:00002/26",
                "finalizar",
                "close",
            ],
        )


class FinalizarAnaliseAutoLogsTest(unittest.TestCase):
    def test_auto_mostra_resumo_de_arquivos_sem_etapas_intermediarias(self):
        analisador = AnalisadorRequerimentos.__new__(AnalisadorRequerimentos)
        analisador.resultados_analise = [
            {"numero_requerimento": "26.00001"},
        ]
        analisador.tempo_inicio_analise = datetime.now()
        analisador.pasta_resultados = Path("C:/relatorios")
        analisador.status_por_requerimento = {
            "26.00001": "Em aprovação",
        }
        caminho_json = "C:/relatorios/resultados.json"
        caminho_latex = "C:/relatorios/relatorio.tex"
        caminho_pdf = "C:/relatorios/relatorio.pdf"

        def salvar_json():
            log_info(f"Resultados JSON salvos: {caminho_json}")
            return caminho_json

        def gerar_latex():
            log_info(f"Relatório LaTeX gerado: {caminho_latex}")
            return caminho_latex

        def compilar_pdf(_):
            log_info(f"Compilando LaTeX: {caminho_latex}")
            log_info(f"PDF gerado com sucesso: {caminho_pdf}")
            log_info("Apagando arquivo temporário")
            return caminho_pdf

        saida = StringIO()
        with redirect_stdout(saida), patch.object(
            analisador, "_salvar_resultados_json", side_effect=salvar_json
        ), patch.object(
            analisador, "_gerar_relatorio_latex", side_effect=gerar_latex
        ), patch.object(
            analisador, "_compilar_latex_para_pdf", side_effect=compilar_pdf
        ), patch("core.analyzer.processar_requerimentos_excel") as processar_excel:
            analisador._finalizar_analise(atualizar_planilha=True)

        log_terminal = saida.getvalue()
        self.assertIn("✅ Análise concluída! Processados 1", log_terminal)
        self.assertIn(
            f"📁 Resultados salvos em: {analisador.pasta_resultados}",
            log_terminal,
        )
        self.assertIn("📊 JSON: resultados.json", log_terminal)
        self.assertIn("📄 LaTeX: relatorio.tex", log_terminal)
        self.assertIn("📋 PDF: relatorio.pdf", log_terminal)
        for mensagem_suprimida in (
            "💾 Salvando resultados JSON",
            "Resultados JSON salvos:",
            "📄 Gerando relatório LaTeX",
            "Relatório LaTeX gerado:",
            "🔄 Compilando relatório para PDF",
            "Compilando LaTeX:",
            "PDF gerado com sucesso:",
            "Apagando arquivo temporário",
            "🎉 Análise finalizada com sucesso",
        ):
            self.assertNotIn(mensagem_suprimida, log_terminal)
        processar_excel.assert_called_once_with(
            "26.00001", situacao="Em aprovação"
        )


if __name__ == "__main__":
    unittest.main()
