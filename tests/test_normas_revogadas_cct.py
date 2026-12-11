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
            "ato950": ("Ato nº 950", {TIPO_CCT.lower()})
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
        self.assertIn("Ato nº 950", secao)
    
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
        """Seção de exigências deve mencionar ambos os documentos quando aplicável."""
        normas_revogadas = {
            "ato950": ("Ato nº 950", {TIPO_RACT.lower(), TIPO_CCT.lower()})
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
        
        # A seção deve incluir o nome da norma E mencionar ambos
        self.assertIn("Ato nº 950", secao)
        self.assertIn("citada no RACT e no CCT", secao)


if __name__ == "__main__":
    unittest.main()
