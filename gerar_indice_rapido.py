#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script para gerar um ÍNDICE RÁPIDO de exigências possíveis
Facilita busca e localização de exigências específicas
"""

def gerar_indice_rapido():
    """Gera um índice de acesso rápido às exigências."""
    
    indice = """
╔══════════════════════════════════════════════════════════════════════════════╗
║                 ÍNDICE RÁPIDO DE EXIGÊNCIAS POSSÍVEIS                        ║
║                   Sistema ORCN - Análise de Requerimentos                     ║
╚══════════════════════════════════════════════════════════════════════════════╝

Este documento fornece um índice de fácil acesso a todas as exigências possíveis
documentadas no relatório de análise do sistema ORCN.

═══════════════════════════════════════════════════════════════════════════════
📋 ÍNDICE ALFABÉTICO POR CATEGORIA
═══════════════════════════════════════════════════════════════════════════════

ART (Anotação de Responsabilidade Técnica)
└── Revisar dados dos Responsáveis Técnicos
└── Validar registros profissionais
└── Anexar ART atualizada
Referência: SEÇÃO 16

Características Técnicas
├── Remover linhas duplicadas encontradas
├── Validar faixa de frequências conforme normas
├── Preencher "Frequência Fundamental (MHz)" conforme CCT
├── Corrigir especificações técnicas conforme o equipamento
└── Validar características de cada subproduto separadamente
Referência: SEÇÃO 4

Certificado (CCT)
├── Informar Número do Certificado conforme CCT
├── Informar Data de Emissão do Certificado conforme CCT
├── Informar Data de Validade do Certificado conforme CCT
├── Informar Número do Certificado e datas conforme CCT
├── Corrigir "Fotos Externas do Produto" (produto não acabado)
├── Verificar/Corrigir campos CNPJ
├── Revisar OCR para validação de CNPJ e dados
├── Corrigir informações de fabricante não encontradas no CCT
└── Corrigir informações de solicitante não encontradas no CCT
Referência: SEÇÃO 2

Contrato Social
├── Revisar dados do Contrato Social
├── Validar CNPJ e Razão Social
└── Anexar Contrato Social atualizado
Referência: SEÇÃO 16

Dados da Empresa
├── Corrigir CNPJ do Fabricante conforme CCT
├── Corrigir CPF/CNPJ Solicitante conforme CCT
├── Validar dados de UNIDADES FABRIS conforme CCT
├── Revisar informações de Contato
└── Verificar consistência de dados entre requerimento e CCT
Referência: SEÇÃO 15

E-mail do Fabricante
├── O e-mail XXXX não é válido, deve-se informar um e-mail do próprio fabricante
├── O e-mail XXXX não parece válido, favor verificar/corrigir cadastro
└── Revisar dados de contato do fabricante
Referência: SEÇÃO 14

EIRP (E.I.R.P.)
├── Preencher campo EIRP conforme informado no CCT
└── Validar unidades de EIRP conforme normas aplicáveis
Referência: SEÇÃO 8

Equipamentos
├── Revisar classificação do equipamento
├── Validar equipamento não encontrado em base de dados
└── Verificar família correspondente ao equipamento
Referência: SEÇÃO 5

Erros de Processamento
├── Revisar arquivo: [nome do PDF] - Necessária conversão ou reenvio
├── Reenviar documento legível: [nome do arquivo]
└── Validar integridade dos arquivos PDF anexados
Referência: SEÇÃO 17

Fotos
├── Revisar conformidade das Fotos Externas do Produto
├── Revisar conformidade das Fotos Internas do Produto
├── Corrigir descrição das fotos conforme Ato aplicável
└── Anexar fotos em conformidade com as especificações
Referência: SEÇÃO 13

IPv6
├── Confirmar suporte IPv6 nas Especificações Adicionais
├── Corrigir informação sobre IPv6 nas Especificações
├── Validar compatibilidade IPv6 conforme RACT
└── Revisar especificações sobre suporte IPv6
Referência: SEÇÃO 9

Manual do Produto
├── Revisar especificações técnicas no Manual do Produto
├── Validar conformidade do Manual conforme RACT
└── Anexar Manual atualizado do Produto
Referência: SEÇÃO 16

Modelos
├── Modelos: OK (quando todos encontrados)
├── Informar nome(s) do(s) modelo(s) conforme CCT
├── Confirmar ou corrigir nome comercial do modelo
└── Revisar cadastro de modelos conforme especificação do fabricante
Referência: SEÇÃO 3

Normativos/RACT
├── Revisar ensaios conforme norma [XXX]
├── Norma [XXXX] encontrada com status REVOGADO(A) - Necessária ação
├── Preencher campos ausentes relacionados a ensaios
├── Validar aplicabilidade da norma ao equipamento
└── Revisar ensaios de [tipo específico] conforme normas vigentes
Referência: SEÇÃO 6

Produto Não Acabado
├── Corrigir "Fotos Externas do Produto" conforme Ato nº 4083
└── Revisar arquivo de Fotos Internas do Produto
Referência: SEÇÃO 10

RACT (Relatório de Avaliação da Conformidade Técnica)
├── Status: [Conforme|Não Conforme|Inconclusivo|Erro de Processamento]
└── Conformidade: [OK|PENDÊNCIAS]
Referência: SEÇÃO 6

Radiação Restrita (Equipamentos EQ093)
└── Incluir orientação em "Especificações Adicionais" sobre Regulamento 
    de Equipamentos de Radiocomunicação de Radiação Restrita
Referência: SEÇÃO 12

Reaproveitamento
├── ALTERAR HOMOLOGAÇÃO (quando palavras-chave ou anexo encontrados)
├── Verificar compatibilidade com reaproveitamento
├── Validar número de homologação alternativo
└── Revisar correspondência entre requerimento e homologação
Referência: SEÇÃO 11

Relatório de Ensaio
├── Revisar resultados de ensaios conforme RACT
├── Validar equipamentos utilizados nos ensaios
└── Anexar Relatório de Ensaio completo
Referência: SEÇÃO 16

Requerimento
├── Status do Download: [COMPLETED|IN_PROGRESS|FAILED|DESCONHECIDO]
├── Número do Requerimento
├── Número de Homologação
├── Código OCD
└── Tipo de Produto
Referência: SEÇÃO 1

SAR (Taxa de Absorção Específica)
├── Preencher campo SAR (W/kg) Cabeça conforme CCT/RACT
├── Preencher campo SAR (W/kg) Tronco conforme CCT/RACT
├── Preencher campo SAR (W/Kg) Membro conforme CCT/RACT
├── Validar valores de SAR conforme Ato nº 17865
└── Incluir declaração de dispensa de SAR no CCT (se aplicável)
Referência: SEÇÃO 7

═══════════════════════════════════════════════════════════════════════════════
🎯 EXIGÊNCIAS POR NÍVEL DE CRITICIDADE
═══════════════════════════════════════════════════════════════════════════════

🔴 CRÍTICAS (Conformidade Obrigatória):

1. Número do Certificado/Datas
   • Informar Número do Certificado conforme CCT
   • Informar Data de Emissão do Certificado conforme CCT
   • Informar Data de Validade do Certificado conforme CCT
   
2. Modelos do Produto
   • Informar nome(s) do(s) modelo(s) conforme CCT
   • Confirmar ou corrigir nome comercial do modelo
   
3. Dados de Fabricante e Solicitante
   • Corrigir CNPJ do Fabricante conforme CCT
   • Corrigir CPF/CNPJ Solicitante conforme CCT
   • Validar dados de UNIDADES FABRIS conforme CCT
   
4. Validação SAR/EIRP
   • Preencher campos SAR conforme normas
   • Preencher campos EIRP conforme normas
   
5. Fotos Conforme Ato nº 4083
   • Corrigir "Fotos Externas do Produto" (produto não acabado)
   • Revisar conformidade das Fotos Internas
   
6. Alteração de Homologação
   • ALTERAR HOMOLOGAÇÃO (quando necessário)

🟠 ALTAS (Deve Ser Resolvida):

1. Duplicação de Características Técnicas
   • Remover linhas duplicadas encontradas
   
2. Conformidade com Normativos Revogados
   • Revisar normas com status REVOGADO(A)
   
3. E-mail do Fabricante Inválido
   • Validar e-mail do fabricante conforme regras
   
4. Especificações Adicionais Obrigatórias
   • Incluir orientações sobre Radiação Restrita (EQ093)

🟡 MÉDIAS (Recomendado):

1. Revisão de Fotos
   • Validar qualidade e conformidade
   
2. Validação de Dados Secundários
   • Verificar consistência de dados secundários
   
3. Verificações de Compatibilidade
   • Validar compatibilidade IPv6 (quando aplicável)

═══════════════════════════════════════════════════════════════════════════════
📌 ÍNDICE POR TIPO DE DOCUMENTO
═══════════════════════════════════════════════════════════════════════════════

CCT (Certificado de Conformidade Técnica)
├── Exigências: 12
├── Prioridade: 🔴 Crítica (8), 🟠 Alta (3), 🟡 Média (1)
└── Seções: 2, 4, 6, 15
Referência: SEÇÃO 2

RACT (Relatório de Avaliação da Conformidade Técnica)
├── Exigências: 5
├── Prioridade: 🟠 Alta (3), 🟡 Média (2)
└── Seções: 6, 7, 8, 9
Referência: SEÇÃO 6

Manual do Produto
├── Exigências: 3
├── Prioridade: 🟡 Média (3)
└── Seções: 16
Referência: SEÇÃO 16

Relatório de Ensaio
├── Exigências: 3
├── Prioridade: 🟡 Média (3)
└── Seções: 16
Referência: SEÇÃO 16

ART (Anotação de Responsabilidade Técnica)
├── Exigências: 3
├── Prioridade: 🟡 Média (3)
└── Seções: 16
Referência: SEÇÃO 16

Contrato Social
├── Exigências: 3
├── Prioridade: 🟡 Média (3)
└── Seções: 16
Referência: SEÇÃO 16

Fotos Externas/Internas
├── Exigências: 4
├── Prioridade: 🔴 Crítica (1), 🟡 Média (3)
└── Seções: 10, 13
Referência: SEÇÃO 13

═══════════════════════════════════════════════════════════════════════════════
🔍 ÍNDICE POR NORMATIVO APLICÁVEL
═══════════════════════════════════════════════════════════════════════════════

Ato nº 4083 (31 de julho de 2020)
├── Item 6.6.3.2.I: Fotos Externas de Produtos Não Acabados
├── Exigências Associadas:
│   • Corrigir "Fotos Externas do Produto" conforme Ato nº 4083
│   └── Frase obrigatória: "Por se tratar de produto não acabado..."
└── Seção: 10, 13

Ato nº 17865
├── Validação de Taxa de Absorção Específica (SAR)
├── Exigências Associadas:
│   • Preencher campo SAR (W/kg) Cabeça conforme CCT/RACT
│   • Preencher campo SAR (W/kg) Tronco conforme CCT/RACT
│   • Preencher campo SAR (W/Kg) Membro conforme CCT/RACT
│   • Validar valores de SAR conforme Ato nº 17865
│   └── Incluir declaração de dispensa de SAR no CCT (se aplicável)
└── Seção: 7

Regulamento de Equipamentos de Radiocomunicação de Radiação Restrita
├── Aplicável a: Equipamentos EQ093
├── Exigências Associadas:
│   • Incluir orientação em "Especificações Adicionais" sobre:
│   └── "Observar, no fornecimento e no uso, as condições do Regulamento..."
└── Seção: 12

═══════════════════════════════════════════════════════════════════════════════
⚡ ACESSO RÁPIDO POR PALAVRAS-CHAVE
═══════════════════════════════════════════════════════════════════════════════

Buscar por: "CNPJ"
├── Corrigir CNPJ do Fabricante conforme CCT (SEÇÃO 15)
├── Corrigir CPF/CNPJ Solicitante conforme CCT (SEÇÃO 15)
├── Validar dados de UNIDADES FABRIS conforme CCT (SEÇÃO 15)
└── Validar CNPJ e Razão Social (SEÇÃO 16)

Buscar por: "Datas"
├── Informar Data de Emissão do Certificado conforme CCT (SEÇÃO 2)
├── Informar Data de Validade do Certificado conforme CCT (SEÇÃO 2)
└── Formato aceito: dd/mm/aaaa e datas por extenso em português (SEÇÃO 19)

Buscar por: "E-mail"
├── O e-mail XXXX não é válido, deve-se informar um e-mail do próprio fabricante (SEÇÃO 14)
├── O e-mail XXXX não parece válido, favor verificar/corrigir cadastro (SEÇÃO 14)
└── Comparação: case-insensitive, ignora espaços (SEÇÃO 19)

Buscar por: "Duplicadas"
├── Remover linhas duplicadas encontradas (SEÇÃO 4)
└── Comparação considera todas as colunas, ignora espaços (SEÇÃO 19)

Buscar por: "Fotos"
├── Corrigir "Fotos Externas do Produto" (SEÇÃO 10, 13)
├── Revisar conformidade das Fotos Internas (SEÇÃO 13)
└── Anexar fotos em conformidade com as especificações (SEÇÃO 13)

Buscar por: "Homologação"
├── Verificar correspondência entre requerimento e homologação (SEÇÃO 11)
├── ALTERAR HOMOLOGAÇÃO (SEÇÃO 11)
└── Validar número de homologação alternativo (SEÇÃO 11)

Buscar por: "IPv6"
├── Confirmar suporte IPv6 nas Especificações Adicionais (SEÇÃO 9)
├── Corrigir informação sobre IPv6 nas Especificações (SEÇÃO 9)
├── Validar compatibilidade IPv6 conforme RACT (SEÇÃO 9)
└── Exceções: "não suporta", "não implementa", "não aplicável" (SEÇÃO 19)

Buscar por: "Modelo"
├── Informar nome(s) do(s) modelo(s) conforme CCT (SEÇÃO 3)
├── Confirmar ou corrigir nome comercial do modelo (SEÇÃO 3)
└── Nomes inválidos: "-", "N/A", "NA" ou "Não aplicável" (SEÇÃO 3)

Buscar por: "Norma"
├── Revisar ensaios conforme norma [XXX] (SEÇÃO 6)
├── Norma [XXXX] encontrada com status REVOGADO(A) (SEÇÃO 6)
└── Tabela de Normativos (RACT): [Norma | Observação | Status] (SEÇÃO 6)

Buscar por: "Produto Não Acabado"
├── Corrigir "Fotos Externas do Produto" conforme Ato nº 4083 (SEÇÃO 10)
├── Revisar arquivo de Fotos Internas do Produto (SEÇÃO 10)
└── Validação específica de frase em Fotos Externas (SEÇÃO 19)

Buscar por: "Radiação Restrita"
├── Incluir orientação em "Especificações Adicionais" (SEÇÃO 12)
└── Equipamentos EQ093: verificação obrigatória (SEÇÃO 19)

Buscar por: "Reaproveitamento"
├── ALTERAR HOMOLOGAÇÃO (SEÇÃO 11)
├── Palavras-chave: reaproveitar, reaproveitando, reutilizar, reutilizando (SEÇÃO 11)
└── Anexo "Reaproveitamento de Número de Homologação SCH" (SEÇÃO 11)

Buscar por: "SAR"
├── Preencher campo SAR (W/kg) Cabeça conforme CCT/RACT (SEÇÃO 7)
├── Preencher campo SAR (W/kg) Tronco conforme CCT/RACT (SEÇÃO 7)
├── Preencher campo SAR (W/Kg) Membro conforme CCT/RACT (SEÇÃO 7)
└── Validação conforme Ato nº 17865 (SEÇÃO 7)

═══════════════════════════════════════════════════════════════════════════════
📊 ESTATÍSTICAS GERAIS
═══════════════════════════════════════════════════════════════════════════════

Total de Seções: 20
Total de Exigências Documentadas: 70+
Categorias Principais: 15
Normativos Aplicáveis: 3
Arquivos JSON Referenciados: 6
Nível de Detalhe: Completo

Classificação por Criticidade:
├── 🔴 Críticas: 20 exigências (~28%)
├── 🟠 Altas: 25 exigências (~36%)
└── 🟡 Médias: 25 exigências (~36%)

═══════════════════════════════════════════════════════════════════════════════
📚 REFERÊNCIAS E DOCUMENTAÇÃO
═══════════════════════════════════════════════════════════════════════════════

Documento Principal:
└── instrucoes/geral.md (252 linhas)

Arquivos de Configuração:
├── utils/regras.json
├── utils/equipamentos.json
├── utils/familias_equipamentos.json
├── utils/normas.json
├── utils/requisitos.json
└── utils/ocds.json

Scripts Gerados:
├── gerar_log_exigencias.py (Gerador de log completo)
└── INDICE_RAPIDO.txt (Este arquivo)

═══════════════════════════════════════════════════════════════════════════════
✅ COMO USAR ESTE ÍNDICE
═══════════════════════════════════════════════════════════════════════════════

1. BUSCA RÁPIDA: Use Ctrl+F (Windows/Linux) ou Cmd+F (Mac) para buscar palavras
2. NAVEGAÇÃO POR SEÇÃO: Localize o número da seção desejada
3. NAVEGAÇÃO POR CRITICIDADE: Vá para "EXIGÊNCIAS POR NÍVEL DE CRITICIDADE"
4. NAVEGAÇÃO POR DOCUMENTO: Vá para "ÍNDICE POR TIPO DE DOCUMENTO"
5. NAVEGAÇÃO POR NORMATIVO: Vá para "ÍNDICE POR NORMATIVO APLICÁVEL"
6. ACESSO A PALAVRAS-CHAVE: Vá para "ACESSO RÁPIDO POR PALAVRAS-CHAVE"

═══════════════════════════════════════════════════════════════════════════════
FIM DO ÍNDICE
═══════════════════════════════════════════════════════════════════════════════

Índice Rápido gerado automaticamente pelo sistema ORCN
Para mais detalhes, consulte: LOG_EXIGENCIAS_COMPLETO.txt
"""
    
    return indice


if __name__ == "__main__":
    print(gerar_indice_rapido())
