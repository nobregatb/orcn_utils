import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from core.analyzer import AnalisadorRequerimentos, _cct_exige_declaracao_ipv6


class NormativosObrigatoriosNaoCitadosRactTest(unittest.TestCase):
    def setUp(self):
        self.analisador = AnalisadorRequerimentos.__new__(AnalisadorRequerimentos)
        self.analisador.normas = [
            {
                "id": "norma_vigente",
                "nome": "Norma vigente",
                "descricao": "Descrição vigente",
                "status": "vigente",
            },
            {
                "id": "norma_revogada",
                "nome": "Norma revogada",
                "descricao": "Descrição revogada",
                "status": "revogada",
            },
            {
                "id": "norma_acessoria",
                "nome": "Norma acessória",
                "descricao": "Descrição acessória",
                "status": "acessorio",
            },
            {
                "id": "ato17865",
                "nome": "Ato nº 17865",
                "descricao": "Requisitos SAR",
                "status": "vigente",
            },
            {
                "id": "ato1120",
                "nome": "Ato nº 1120",
                "descricao": "Requisitos EMC",
                "status": "vigente",
            },
            {
                "id": "ato17087",
                "nome": "Ato nº 17087",
                "descricao": "Requisitos de Segurança Elétrica",
                "status": "vigente",
            },
            {
                "id": "ato7971",
                "nome": "Ato nº 7971",
                "descricao": "Requisitos IPv6",
                "status": "vigente",
            },
        ]

    def test_compara_somente_com_ract_e_ignora_normas_nao_vigentes(self):
        normas_aplicaveis = {
            "norma_vigente": [],
            "norma_revogada": [],
            "norma_acessoria": [],
        }
        with patch.object(
            self.analisador,
            "_coletar_normas_aplicaveis_requerimento",
            return_value=normas_aplicaveis,
        ):
            normas = self.analisador._coletar_normas_obrigatorias_nao_citadas_ract(
                {},
                {"RACT": set(), "CCT": {"norma_vigente"}},
            )

        self.assertEqual(
            normas,
            [{"nome": "Norma vigente", "descricao": "Descrição vigente"}],
        )

    def test_norma_citada_no_ract_nao_gera_exigencia(self):
        with patch.object(
            self.analisador,
            "_coletar_normas_aplicaveis_requerimento",
            return_value={"norma_vigente": []},
        ):
            normas = self.analisador._coletar_normas_obrigatorias_nao_citadas_ract(
                {},
                {"RACT": {"norma_vigente"}, "CCT": set()},
            )

        self.assertEqual(normas, [])

    def test_produto_nao_acabado_nao_exige_atos_1120_e_17087(self):
        normas_aplicaveis = {
            "ato1120": [],
            "ato17087": [],
            "norma_vigente": [],
        }
        with patch.object(
            self.analisador,
            "_coletar_normas_aplicaveis_requerimento",
            return_value=normas_aplicaveis,
        ):
            normas_produto_acabado = (
                self.analisador._coletar_normas_obrigatorias_nao_citadas_ract(
                    {}, {"RACT": set()}
                )
            )
            normas_produto_nao_acabado = (
                self.analisador._coletar_normas_obrigatorias_nao_citadas_ract(
                    {},
                    {"RACT": set()},
                    cct_contem_produto_nao_acabado=True,
                )
            )

        self.assertEqual(
            {norma["nome"] for norma in normas_produto_acabado},
            {"Ato nº 1120", "Ato nº 17087", "Norma vigente"},
        )
        self.assertEqual(
            normas_produto_nao_acabado,
            [{"nome": "Norma vigente", "descricao": "Descrição vigente"}],
        )

    def test_exclusao_de_obrigatoriedade_e_aplicada_a_todos_os_documentos(self):
        self.analisador.requisitos = []
        self.analisador.equipamentos = []
        req_dados = {
            "documentos_analisados": [
                {
                    "tipo": "RACT",
                    "dados_extraidos": {
                        "palavras_encontradas_com_normas": {
                            "aplicavel": {
                                "contador": 1,
                                "normas": ["norma_vigente"],
                                "efeito": "aplica",
                            },
                        },
                    },
                },
                {
                    "tipo": "CCT",
                    "dados_extraidos": {
                        "palavras_encontradas_com_normas": {
                            "exclusao": {
                                "contador": 1,
                                "normas": ["norma_vigente"],
                                "efeito": "desobriga",
                            },
                        },
                    },
                },
            ],
        }

        normas = self.analisador._coletar_normas_obrigatorias_nao_citadas_ract(
            req_dados,
            {"RACT": set(), "CCT": set()},
        )

        self.assertEqual(normas, [])

    def test_ipv6_nao_aplicavel_no_cct_nao_gera_exigencia_transversal(self):
        self.analisador.requisitos = []
        self.analisador.equipamentos = []
        req_dados = {
            "documentos_analisados": [
                {
                    "tipo": "cct",
                    "dados_extraidos": {
                        "ipv6_exige_declaracao": False,
                        "palavras_encontradas_com_normas": {
                            "ipv6": {
                                "contador": 1,
                                "normas": ["ato7971"],
                                "efeito": "aplica",
                            },
                        },
                    },
                },
            ],
        }

        normas = self.analisador._coletar_normas_obrigatorias_nao_citadas_ract(
            req_dados,
            {"RACT": set()},
        )

        self.assertEqual(normas, [])

    def test_ipv6_sem_excecao_no_cct_gera_exigencia_transversal(self):
        self.analisador.requisitos = []
        self.analisador.equipamentos = []
        req_dados = {
            "documentos_analisados": [
                {
                    "tipo": "cct",
                    "dados_extraidos": {
                        "ipv6_exige_declaracao": True,
                        "palavras_encontradas_com_normas": {
                            "ipv6": {
                                "contador": 1,
                                "normas": ["ato7971"],
                                "efeito": "aplica",
                            },
                        },
                    },
                },
            ],
        }

        normas = self.analisador._coletar_normas_obrigatorias_nao_citadas_ract(
            req_dados,
            {"RACT": set()},
            cct_contem_ipv6=True,
        )

        self.assertEqual(
            normas,
            [{"nome": "Ato nº 7971", "descricao": "Requisitos IPv6"}],
        )

    def test_ipv6_em_outro_documento_nao_gera_exigencia_sem_ipv6_no_cct(self):
        self.analisador.requisitos = []
        self.analisador.equipamentos = []
        req_dados = {
            "documentos_analisados": [
                {
                    "tipo": "manual",
                    "dados_extraidos": {
                        "palavras_encontradas_com_normas": {
                            "ipv6": {
                                "contador": 1,
                                "normas": ["ato7971"],
                                "efeito": "aplica",
                            },
                        },
                    },
                },
                {
                    "tipo": "cct",
                    "dados_extraidos": {"ipv6_exige_declaracao": False},
                },
            ],
        }

        normas = self.analisador._coletar_normas_obrigatorias_nao_citadas_ract(
            req_dados, {"RACT": set()}
        )

        self.assertEqual(normas, [])

    def test_ipv6_no_cct_verifica_ato_no_ract_mesmo_sem_palavra_consolidada(self):
        with patch.object(
            self.analisador,
            "_coletar_normas_aplicaveis_requerimento",
            return_value={},
        ):
            ausente = self.analisador._coletar_normas_obrigatorias_nao_citadas_ract(
                {}, {"RACT": set()}, cct_contem_ipv6=True
            )
            citado = self.analisador._coletar_normas_obrigatorias_nao_citadas_ract(
                {}, {"RACT": {"ato7971"}}, cct_contem_ipv6=True
            )

        self.assertEqual(
            ausente, [{"nome": "Ato nº 7971", "descricao": "Requisitos IPv6"}]
        )
        self.assertEqual(citado, [])

    def test_relatorio_condiciona_exigencia_ipv6_ao_cct_e_ao_ract(self):
        casos = [
            (None, False, False),
            ("Sem menção.", False, False),
            ("Não implementa IPv6.", False, False),
            ("Implementa IPv6.", False, True),
            ("Não suporta IPv6. Implementa IPv6.", False, True),
            ("Implementa IPv6.", True, False),
        ]
        self.analisador.requisitos = []
        self.analisador.equipamentos = []
        self.analisador.familias_equipamentos = []
        self.analisador.ocds = []
        self.analisador.ultima_verificacao_vigencia = None
        self.analisador.tempo_inicio_analise = None
        self.analisador.tempo_fim_analise = None

        with TemporaryDirectory() as pasta:
            self.analisador.pasta_resultados = Path(pasta)
            for texto_cct, ato_no_ract, exigencia_esperada in casos:
                with self.subTest(texto_cct=texto_cct, ato_no_ract=ato_no_ract):
                    documentos = [{
                        "tipo": "ract",
                        "caminho": "ract.pdf",
                        "dados_extraidos": {
                            "normas_verificadas": ["ato7971"] if ato_no_ract else [],
                            "palavras_encontradas_com_normas": {
                                "ipv6": {
                                    "contador": 1,
                                    "normas": ["ato7971"],
                                    "efeito": "aplica",
                                },
                            },
                        },
                    }]
                    if texto_cct is not None:
                        documentos.append({
                            "tipo": "cct",
                            "caminho": "cct.pdf",
                            "dados_extraidos": {
                                "ipv6_exige_declaracao": _cct_exige_declaracao_ipv6(texto_cct),
                            },
                        })
                    self.analisador.resultados_analise = [{
                        "numero_requerimento": "26.09284",
                        "documentos_analisados": documentos,
                    }]
                    with patch("core.analyzer.carregar_log_downloads", return_value={}), patch.object(
                        self.analisador, "_pdf_tem_assinatura_digital", return_value=True
                    ):
                        caminho = self.analisador._gerar_relatorio_latex()

                    relatorio = Path(caminho).read_text(encoding="utf-8")
                    self.assertEqual(
                        r"\item Ato nº 7971 - Requisitos IPv6" in relatorio,
                        exigencia_esperada,
                    )

    def test_relatorio_nao_exige_atos_transversais_para_produto_nao_acabado(self):
        self.analisador.requisitos = []
        self.analisador.equipamentos = []
        self.analisador.familias_equipamentos = []
        self.analisador.ocds = []
        self.analisador.ultima_verificacao_vigencia = None
        self.analisador.tempo_inicio_analise = None
        self.analisador.tempo_fim_analise = None
        self.analisador.resultados_analise = [{
            "numero_requerimento": "26.09284",
            "dados_requerimento": {
                "produto": {
                    "Especificações Adicionais": (
                        "Que se trata de Produto não acabado cuja integração em "
                        "outros equipamentos pode requerer nova avaliação;"
                    ),
                },
            },
            "documentos_analisados": [
                {
                    "tipo": "ract",
                    "caminho": "ract.pdf",
                    "dados_extraidos": {"normas_verificadas": []},
                },
                {
                    "tipo": "cct",
                    "caminho": "cct.pdf",
                    "dados_extraidos": {
                        "palavras_encontradas": {"produto nao acabado": 1},
                        "palavras_encontradas_com_normas": {
                            "produto nao acabado": {
                                "contador": 1,
                                "normas": ["ato1120", "ato17087"],
                                "efeito": "aplica",
                            },
                        },
                    },
                },
                {
                    "tipo": "fotos_externas",
                    "dados_extraidos": {
                        "contem_frase_produto_nao_acabado_ato4083": True,
                    },
                },
            ],
        }]

        with TemporaryDirectory() as pasta:
            self.analisador.pasta_resultados = Path(pasta)
            with patch("core.analyzer.carregar_log_downloads", return_value={}), patch.object(
                self.analisador, "_pdf_tem_assinatura_digital", return_value=True
            ):
                caminho = self.analisador._gerar_relatorio_latex()

            relatorio = Path(caminho).read_text(encoding="utf-8")

        self.assertNotIn(
            "Registrar explicitamente no RACT a avaliação da conformidade",
            relatorio,
        )

    def test_exclusao_do_ato_ipv6_preserva_outras_normas(self):
        with patch.object(
            self.analisador,
            "_coletar_normas_aplicaveis_requerimento",
            return_value={"ato7971": [], "norma_vigente": []},
        ):
            normas = self.analisador._coletar_normas_obrigatorias_nao_citadas_ract(
                {}, {"RACT": set()}, cct_contem_ipv6=False
            )

        self.assertEqual(
            normas, [{"nome": "Norma vigente", "descricao": "Descrição vigente"}]
        )

    def test_ato_17865_e_excluido_quando_houver_medicao_ou_desobrigacao(self):
        with patch.object(
            self.analisador,
            "_coletar_normas_aplicaveis_requerimento",
            return_value={"ato17865": []},
        ):
            sem_excecao = self.analisador._coletar_normas_obrigatorias_nao_citadas_ract(
                {},
                {"RACT": set()},
            )
            com_medicao = self.analisador._coletar_normas_obrigatorias_nao_citadas_ract(
                {},
                {"RACT": set()},
                medicao_sar_identificada=True,
            )
            desobrigado_no_cct = self.analisador._coletar_normas_obrigatorias_nao_citadas_ract(
                {},
                {"RACT": set()},
                cct_desobriga_sar=True,
            )

        self.assertEqual(sem_excecao, [{"nome": "Ato nº 17865", "descricao": "Requisitos SAR"}])
        self.assertEqual(com_medicao, [])
        self.assertEqual(desobrigado_no_cct, [])

    def test_formata_exigencia_com_nome_e_descricao(self):
        secao = AnalisadorRequerimentos._construir_secao_exigencias(
            dados_requerimento={},
            cct_contem_ipv6=False,
            cct_contem_produto_nao_acabado=False,
            cct_contem_palavra_vinculado=False,
            caracteristicas_nao_conformes=[],
            cct_desobriga_sar=True,
            normas_obrigatorias_nao_citadas_ract=[
                {"nome": "Norma A", "descricao": "Descrição A"},
            ],
        )

        self.assertIn(
            "Registrar explicitamente no RACT a avaliação da conformidade, ou a não aplicabilidade,",
            secao,
        )
        self.assertIn("\\item Norma A - Descrição A", secao)

    def test_relatorio_omite_exigencia_de_adequacao_de_citacoes(self):
        prefixo_exigencia = (
            "Adequar as citações aos documentos normativos nesse documento"
        )
        secao_sem_outras_exigencias = (
            AnalisadorRequerimentos._construir_secao_exigencias(
                dados_requerimento={},
                cct_contem_ipv6=False,
                cct_contem_produto_nao_acabado=False,
                cct_contem_palavra_vinculado=False,
                caracteristicas_nao_conformes=[],
                cct_desobriga_sar=True,
                exigencias_validacao_normativos=[
                    f"{prefixo_exigencia}. Detalhes da validação."
                ],
            )
        )
        secao_com_outra_exigencia = (
            AnalisadorRequerimentos._construir_secao_exigencias(
                dados_requerimento={},
                cct_contem_ipv6=False,
                cct_contem_produto_nao_acabado=False,
                cct_contem_palavra_vinculado=False,
                caracteristicas_nao_conformes=[],
                cct_desobriga_sar=True,
                exigencias_validacao_normativos=[
                    f"{prefixo_exigencia}. Detalhes da validação.",
                    "Outra exigência de normativos.",
                ],
            )
        )

        self.assertNotIn(prefixo_exigencia, secao_sem_outras_exigencias)
        self.assertIn(r"\color{blue}", secao_sem_outras_exigencias)
        self.assertNotIn(prefixo_exigencia, secao_com_outra_exigencia)
        self.assertIn(
            "\\item Outra exigência de normativos.",
            secao_com_outra_exigencia,
        )


if __name__ == "__main__":
    unittest.main()