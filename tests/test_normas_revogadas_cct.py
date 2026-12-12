"""
Teste para validar que normas revogadas são criadas APENAS se estiverem no CCT.
"""
import unittest
from core.analyzer import AnalisadorRequerimentos
from core.const import TIPO_RACT, TIPO_CCT


class NormasRevogadasTest(unittest.TestCase):
    """Testa a lógica de exigência de normas revogadas."""
    
    def setUp(self):
        """Configura o analisador para testes."""
        self.analisador = AnalisadorRequerimentos()
        
        # Mock para _obter_detalhes_norma
        self.analisador._obter_detalhes_norma = self._mock_obter_detalhes_norma
        
    def _mock_obter_detalhes_norma(self, norma_id):
        """Mock da função _obter_detalhes_norma."""
        normas = {
            "ato950": {"nome": "Ato nº 950", "status": "revogado"},
            "ato17087": {"nome": "Ato nº 17087", "status": "vigente"},
        }
        return normas.get(norma_id, {})
    
    def test_norma_revogada_apenas_no_ract_nao_gera_exigencia(self):
        """Norma revogada apenas no RACT NÃO deve gerar exigência."""
        normas_verificadas_por_tipo = {
            "RACT": {"ato950"},  # Apenas no RACT
            "CCT": set(),
        }
        
        normas_revogadas = self.analisador._coletar_normas_revogadas(
            normas_verificadas_por_tipo
        )
        
        # Deve retornar um dicionário com ato950, mas sem CCT
        self.assertIn("ato950", normas_revogadas)
        nome, tipos = normas_revogadas["ato950"]
        
        # Verificar que ato950 está apenas no RACT, não no CCT
        self.assertIn(TIPO_RACT.lower(), tipos)
        self.assertNotIn(TIPO_CCT.lower(), tipos)
    
    def test_norma_revogada_no_cct_gera_exigencia(self):
        """Norma revogada no CCT deve gerar exigência."""
        normas_verificadas_por_tipo = {
            "RACT": set(),
            "CCT": {"ato950"},  # Apenas no CCT
        }
        
        normas_revogadas = self.analisador._coletar_normas_revogadas(
            normas_verificadas_por_tipo
        )
        
        # Deve retornar um dicionário com ato950 no CCT
        self.assertIn("ato950", normas_revogadas)
        nome, tipos = normas_revogadas["ato950"]
        
        # Verificar que ato950 está no CCT
        self.assertIn(TIPO_CCT.lower(), tipos)
        self.assertNotIn(TIPO_RACT.lower(), tipos)
    
    def test_norma_revogada_em_ambos_menciona_ambos(self):
        """Norma revogada em ambos (RACT e CCT) deve mencionar ambos."""
        normas_verificadas_por_tipo = {
            "RACT": {"ato950"},
            "CCT": {"ato950"},
        }
        
        normas_revogadas = self.analisador._coletar_normas_revogadas(
            normas_verificadas_por_tipo
        )
        
        # Deve retornar um dicionário com ato950 em ambos
        self.assertIn("ato950", normas_revogadas)
        nome, tipos = normas_revogadas["ato950"]
        
        # Verificar que ato950 está em ambos
        self.assertEqual(len(tipos), 2)
        self.assertIn(TIPO_RACT.lower(), tipos)
        self.assertIn(TIPO_CCT.lower(), tipos)
    
    def test_secao_exigencias_inclui_norma_do_cct(self):
        """Seção de exigências deve incluir norma revogada do CCT."""
        normas_revogadas = {
            "ato950": (
                "Ato nº 950 foi revogado pelo Ato nº 17087",
                {TIPO_CCT.lower()},
            )
        }
        
        secao = AnalisadorRequerimentos._construir_secao_exigencias(
            dados_requerimento={},
            cct_contem_ipv6=False,
            cct_contem_produto_nao_acabado=False,
            cct_contem_palavra_vinculado=False,
            caracteristicas_nao_conformes=[],
            normas_revogadas=normas_revogadas,
            cct_desobriga_sar=True,
        )
        
        # A seção deve incluir o nome da norma
        self.assertIn("Ato nº 950, citado nesse documento", secao)
    
    def test_secao_exigencias_nao_inclui_norma_apenas_do_ract(self):
        """Seção de exigências NÃO deve incluir norma revogada apenas do RACT."""
        normas_revogadas = {
            "ato950": ("Ato nº 950", {TIPO_RACT.lower()})
        }
        
        secao = AnalisadorRequerimentos._construir_secao_exigencias(
            dados_requerimento={},
            cct_contem_ipv6=False,
            cct_contem_produto_nao_acabado=False,
            cct_contem_palavra_vinculado=False,
            caracteristicas_nao_conformes=[],
            normas_revogadas=normas_revogadas,
            cct_desobriga_sar=True,
        )
        
        # A seção NÃO deve incluir o nome da norma
        self.assertNotIn("Ato nº 950", secao)
    
    def test_secao_exigencias_menciona_ambos_documentos(self):
        """A redação deve ser a mesma mesmo quando a norma consta em ambos."""
        normas_revogadas = {
            "ato950": (
                "Ato nº 950 foi revogado pelo Ato nº 17087",
                {TIPO_RACT.lower(), TIPO_CCT.lower()},
            )
        }
        
        secao = AnalisadorRequerimentos._construir_secao_exigencias(
            dados_requerimento={},
            cct_contem_ipv6=False,
            cct_contem_produto_nao_acabado=False,
            cct_contem_palavra_vinculado=False,
            caracteristicas_nao_conformes=[],
            normas_revogadas=normas_revogadas,
            cct_desobriga_sar=True,
        )
        
        # A exigência identifica a citação no documento, sem listar RACT e CCT.
        self.assertIn("Ato nº 950, citado nesse documento", secao)
        self.assertNotIn("citada no RACT e no CCT", secao)

    def test_secao_exigencias_usa_redacao_generica_para_normas_revogadas(self):
        """As normas revogadas no CCT usam a redação correspondente ao seu gênero."""
        normas_revogadas = {
            "resolucao558": (
                "Resolução nº 558, de 20 de dezembro de 2010, foi revogada pela "
                "Resolução nº 757, de 08 de novembro de 2022",
                {TIPO_RACT.lower(), TIPO_CCT.lower()},
            ),
            "resolucao688": (
                "Resolução nº 688, de 07 de novembro de 2017, foi revogada pela "
                "Resolução nº 759, de 19 de janeiro de 2023",
                {TIPO_RACT.lower(), TIPO_CCT.lower()},
            ),
            "resolucao628": (
                "Resolução nº 628, de 6 de dezembro de 2013, foi revogada pela "
                "Resolução Anatel nº 772, de 16 de janeiro de 2025",
                {TIPO_RACT.lower(), TIPO_CCT.lower()},
            ),
            "ato950": (
                "Ato nº 950 foi revogado pelo Ato nº 17087",
                {TIPO_CCT.lower()},
            ),
            "resolucao242": (
                "A Resolução nº 242, citada nesse documento, foi revogada pela "
                "Resolução nº 715, de 23 de outubro de 2019.",
                {TIPO_CCT.lower()},
            ),
        }

        secao = AnalisadorRequerimentos._construir_secao_exigencias(
            dados_requerimento={},
            cct_contem_ipv6=False,
            cct_contem_produto_nao_acabado=False,
            cct_contem_palavra_vinculado=False,
            caracteristicas_nao_conformes=[],
            normas_revogadas=normas_revogadas,
            cct_desobriga_sar=True,
        )

        self.assertIn(
            "Resolução nº 558, de 20 de dezembro de 2010, citada nesse documento, "
            "foi revogada",
            secao,
        )
        self.assertIn(
            "Resolução nº 688, de 07 de novembro de 2017, citada nesse documento, "
            "foi revogada",
            secao,
        )
        self.assertIn(
            "Resolução nº 628, de 6 de dezembro de 2013, citada nesse documento, "
            "foi revogada",
            secao,
        )
        self.assertIn("Ato nº 950, citado nesse documento, foi revogado", secao)
        self.assertEqual(
            secao.count("A Resolução nº 242, citada nesse documento, foi revogada"),
            1,
        )
        self.assertNotIn("citada no RACT e no CCT", secao)


if __name__ == "__main__":
    unittest.main()
