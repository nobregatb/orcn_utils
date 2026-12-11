╔══════════════════════════════════════════════════════════════════════════════╗
║                 README - LOGS DE EXIGÊNCIAS POSSÍVEIS ORCN                   ║
╚══════════════════════════════════════════════════════════════════════════════╝

Este diretório contém a documentação completa de TODAS as exigências possíveis
que podem aparecer no relatório de análise do sistema ORCN (Automação de
Download/Análise de Documentos do SCH da ANATEL).

═══════════════════════════════════════════════════════════════════════════════
📁 ARQUIVOS INCLUSOS
═══════════════════════════════════════════════════════════════════════════════

1. 📄 LOG_EXIGENCIAS_COMPLETO.txt (40 KB)
   ├─ Descrição: Log completo com TODAS as exigências possíveis
   ├─ Conteúdo: 20 seções com 70+ exigências documentadas
   ├─ Estrutura: Hierárquica com subitens
   ├─ Inclusos: Todos os normativos, validações e critérios
   ├─ Melhor para: Leitura completa e entendimento profundo
   └─ Como usar:
       • Abra com um editor de texto (Notepad++, VSCode, etc)
       • Use Ctrl+F para buscar palavras-chave
       • Leia as seções na ordem ou por tema

2. 📄 INDICE_RAPIDO_EXIGENCIAS.txt (30 KB)
   ├─ Descrição: Índice de fácil acesso às exigências
   ├─ Conteúdo: Organizações alfabética e por categorias
   ├─ Estrutura: Índices cruzados para navegação rápida
   ├─ Inclusos: Busca por palavra-chave, tipo de documento, criticidade
   ├─ Melhor para: Localização rápida de exigências específicas
   └─ Como usar:
       • Vá para a seção "ACESSO RÁPIDO POR PALAVRAS-CHAVE"
       • Procure por seu termo de interesse
       • Localize o número da seção e consulte o LOG_EXIGENCIAS_COMPLETO.txt

3. 📄 SUMARIO_EXECUTIVO.txt (19 KB)
   ├─ Descrição: Sumário visual com estatísticas e recomendações
   ├─ Conteúdo: Visão geral, dicas e fluxos de análise
   ├─ Estrutura: Seções curtas e diretas
   ├─ Inclusos: Recomendações de uso, fluxos típicos
   ├─ Melhor para: Compreensão rápida e planejamento
   └─ Como usar:
       • Comece por aqui se for sua primeira leitura
       • Use para entender a estrutura geral
       • Consulte as recomendações de uso

4. 📄 gerar_log_exigencias.py (19 KB)
   ├─ Descrição: Script Python que gera o LOG_EXIGENCIAS_COMPLETO.txt
   ├─ Função: Automatiza a geração do log completo
   ├─ Entrada: Especificações do instrucoes/geral.md
   ├─ Saída: LOG_EXIGENCIAS_COMPLETO.txt
   └─ Como usar:
       python gerar_log_exigencias.py

5. 📄 gerar_indice_rapido.py (20 KB)
   ├─ Descrição: Script Python que gera o INDICE_RAPIDO_EXIGENCIAS.txt
   ├─ Função: Automatiza a geração do índice rápido
   ├─ Entrada: Especificações do instrucoes/geral.md
   ├─ Saída: INDICE_RAPIDO_EXIGENCIAS.txt
   └─ Como usar:
       python gerar_indice_rapido.py

═══════════════════════════════════════════════════════════════════════════════
🎯 GUIA DE INÍCIO RÁPIDO
═══════════════════════════════════════════════════════════════════════════════

PASSO 1: Escolha seu Documento de Partida
   └─ Iniciante: Comece com SUMARIO_EXECUTIVO.txt
   └─ Técnico: Vá direto para LOG_EXIGENCIAS_COMPLETO.txt
   └─ Busca Rápida: Use INDICE_RAPIDO_EXIGENCIAS.txt

PASSO 2: Localize o Tema de Interesse
   └─ Use Ctrl+F para buscar por palavra-chave
   └─ Consulte o índice de seções
   └─ Navegue por categoria de criticidade

PASSO 3: Leia a Exigência
   └─ Entenda o contexto
   └─ Consulte os normativos aplicáveis
   └─ Veja exemplos e critérios de validação

PASSO 4: Implemente/Valide
   └─ Use a informação para análise ou implementação
   └─ Consulte os arquivos JSON de configuração (utils/)
   └─ Teste conforme normativos

═══════════════════════════════════════════════════════════════════════════════
📋 ESTRUTURA DAS 20 SEÇÕES
═══════════════════════════════════════════════════════════════════════════════

SEÇÃO 1: Informações de Identificação do Requerimento
         Dados básicos como número, homologação, OCD, tipo de produto

SEÇÃO 2: Dados do Certificado (CCT)
         Número, datas, dados de empresa, conformidade técnica

SEÇÃO 3: Validação de Modelos
         Nomes comerciais, busca no CCT, validação de nomenclatura

SEÇÃO 4: Validação de Características Técnicas
         Duplicação, faixas de frequência, tabelas, subprodutos

SEÇÃO 5: Equipamentos Identificados
         IDs, famílias, mapeamento, classificação

SEÇÃO 6: Análise de Normativos - RACT
         Tabela de normas, status de vigência, conformidade

SEÇÃO 7: Validação SAR (Taxa de Absorção Específica)
         Campos SAR, valores numéricos, Ato nº 17865

SEÇÃO 8: Validação EIRP (E.I.R.P.)
         Campos EIRP, valores numéricos, unidades

SEÇÃO 9: Validação IPv6
         Suporte declarado, Especificações Adicionais, exceções

SEÇÃO 10: Validação de Produto Não Acabado
          Classificação, Fotos Externas, Fotos Internas, Ato nº 4083

SEÇÃO 11: Validação de Vinculação e Reaproveitamento
          Palavras-chave, anexos, números alternativos, homologação

SEÇÃO 12: Validação de Restrições Regulatórias
          Equipamentos EQ093, Radiação Restrita, Especificações

SEÇÃO 13: Validação de Fotos e Documentação Visual
          Fotos Externas, Fotos Internas, datas, conformidade

SEÇÃO 14: Validação de E-mail do Fabricante
          Padrão de e-mail, domínios restritos, validação

SEÇÃO 15: Validação de Dados da Empresa
          CNPJ, CPF/CNPJ, Razão Social, contato, consistência

SEÇÃO 16: Validação de Documentação Técnica
          Manual, Relatório de Ensaio, ART, Contrato Social

SEÇÃO 17: Erros de Processamento
          PDFs que falharam ao abrir, impacto no status

SEÇÃO 18: Resumo de Exigências
          Status geral, total de exigências, categorias afetadas

SEÇÃO 19: Observações Técnicas
          Notas importantes, formatos aceitos, critérios especiais

SEÇÃO 20: Referências e Normativos
          Atos, Resoluções, Regulamentos, documentos de referência

═══════════════════════════════════════════════════════════════════════════════
🔍 COMO BUSCAR POR PALAVRA-CHAVE
═══════════════════════════════════════════════════════════════════════════════

Pressione Ctrl+F (Windows/Linux) ou Cmd+F (Mac) e digite:

CNPJ ................. Para validações de documento fiscal
DATAS ................ Para validações de datas
E-MAIL ............... Para validações de contato do fabricante
DUPLICADAS ........... Para linhas duplicadas em tabelas
FOTOS ................ Para validações de fotografias
HOMOLOGAÇÃO .......... Para reaproveitamento de números de homologação
IPv6 ................. Para compatibilidade de protocolos
MODELO ............... Para validações de nomenclatura de modelos
NORMA ................ Para validações de conformidade técnica
PRODUTO NÃO ACABADO .. Para validações de produtos não finalizados
RADIAÇÃO RESTRITA .... Para equipamentos EQ093
REAPROVEITAMENTO ..... Para alteração de números de homologação
SAR .................. Para taxa de absorção específica
VINCULAÇÃO ........... Para reuso de números de homologação

═══════════════════════════════════════════════════════════════════════════════
🎓 CLASSIFICAÇÃO POR CRITICIDADE
═══════════════════════════════════════════════════════════════════════════════

🔴 CRÍTICAS (20 exigências ~ 28%):
   Conformidade OBRIGATÓRIA - Deve ser resolvida para aprovação
   
   Exemplos:
   • Número do Certificado/Datas
   • Modelos do Produto
   • Dados de Fabricante e Solicitante
   • Validação SAR/EIRP
   • Fotos Conforme Ato nº 4083
   • Alteração de Homologação

🟠 ALTAS (25 exigências ~ 36%):
   Deve Ser Resolvida - Afeta a conformidade do requerimento
   
   Exemplos:
   • Duplicação de Características Técnicas
   • Conformidade com Normativos Revogados
   • E-mail do Fabricante Inválido
   • Especificações Adicionais Obrigatórias

🟡 MÉDIAS (25 exigências ~ 36%):
   Recomendado - Melhoria na qualidade do requerimento
   
   Exemplos:
   • Revisão de Fotos
   • Validação de Dados Secundários
   • Verificações de Compatibilidade

═══════════════════════════════════════════════════════════════════════════════
📚 NORMATIVOS APLICÁVEIS
═══════════════════════════════════════════════════════════════════════════════

🏛️ ATO nº 4083 (31 de julho de 2020)
   Item 6.6.3.2.I: Requisitos para Fotos Externas de Produtos Não Acabados
   
   Frase Obrigatória:
   "Por se tratar de produto não acabado, o produto sob homologação é
    integralmente identificado pelas fotos internas, cujo arquivo está
    anexado no campo respectivo"

🏛️ ATO nº 17865
   Validação de Taxa de Absorção Específica (SAR)
   
   Campos Validados:
   • SAR (W/kg) Cabeça
   • SAR (W/kg) Tronco
   • SAR (W/Kg) Membro

🏛️ REGULAMENTO EQUIPAMENTOS DE RADIOCOMUNICAÇÃO DE RADIAÇÃO RESTRITA
   Aplicável a Equipamentos EQ093
   
   Validação:
   "Observar, no fornecimento e no uso, as condições do Regulamento sobre
    Equipamentos de Radiocomunicação de Radiação Restrita"

═══════════════════════════════════════════════════════════════════════════════
⚙️ REGRAS DE VALIDAÇÃO
═══════════════════════════════════════════════════════════════════════════════

FORMATO DE DATAS:
├─ Aceita: dd/mm/aaaa e datas por extenso em português
├─ Exemplo: 31/12/2024 ou 31 de dezembro de 2024
└─ Prioridade: Conteúdo > Nome do Arquivo > Primeiro encontrado

VALIDAÇÃO DE CNPJ:
├─ Comparação: 14 dígitos
├─ Ignora: Pontuação (hífen, travessão, soft hyphen)
└─ Exemplo: 00.000.000/0000-00 ≈ 00000000000000

VALIDAÇÃO DE E-MAIL:
├─ Comparação: Case-insensitive, ignora espaços
├─ Padrão Mínimo: algo@algo.algo
├─ Domínios Restritos: anatel.gov.br, OCDs cadastrados
└─ Exemplo: usuario@empresa.com.br ✓ | user@anatel.gov.br ✗

DETECÇÃO DE DUPLICAÇÃO:
├─ Comparação: Todas as colunas
├─ Ignora: Espaços
└─ Exibição: (xN) para total de ocorrências

SELEÇÃO DE DOCUMENTO (CCT/RACT):
├─ Prioridade 1: Data mais recente no CONTEÚDO
├─ Prioridade 2: Data mais recente no NOME do arquivo
└─ Prioridade 3: Primeiro documento encontrado

BUSCA DE PALAVRAS-CHAVE:
├─ Palavras: reaproveitar, reaproveitando, reutilizar, reutilizando
├─ Tipo: Busca exata
└─ Aceita: Variações (ingles/português, maiúscula/minúscula conforme contexto)

VALIDAÇÃO IPv6:
├─ Exceções: "não suporta IPv6", "não implementa IPv6", "IPv6 não aplicável"
├─ Comparação: Case-insensitive, ignora acentos e espaços
└─ Validação: Especificações Adicionais do JSON do requerimento

═══════════════════════════════════════════════════════════════════════════════
📌 COMO USAR NA PRÁTICA
═══════════════════════════════════════════════════════════════════════════════

CENÁRIO 1: "Preciso saber todas as exigências para o CCT"
   Solução:
   1. Abra: LOG_EXIGENCIAS_COMPLETO.txt
   2. Vá para: SEÇÃO 2 (Dados do Certificado - CCT)
   3. Leia: Todas as possíveis exigências relacionadas ao CCT
   4. Consulte: SEÇÃO 4 (Características) e SEÇÃO 6 (Normativos)

CENÁRIO 2: "Encontrei um erro de E-mail, preciso da exigência"
   Solução:
   1. Abra: INDICE_RAPIDO_EXIGENCIAS.txt
   2. Busque: "E-MAIL" (Ctrl+F)
   3. Vá para: SEÇÃO 14 (Validação de E-mail do Fabricante)
   4. Consulte: Exigências específicas para validação de e-mail

CENÁRIO 3: "Preciso entender como funciona a validação SAR"
   Solução:
   1. Abra: LOG_EXIGENCIAS_COMPLETO.txt
   2. Vá para: SEÇÃO 7 (Validação SAR)
   3. Leia: Critérios de validação e campos obrigatórios
   4. Consulte: SEÇÃO 19 (Observações Técnicas) para regras específicas

CENÁRIO 4: "Qual é a exigência mais crítica?"
   Solução:
   1. Abra: SUMARIO_EXECUTIVO.txt
   2. Vá para: "EXIGÊNCIAS POR NÍVEL DE CRITICIDADE"
   3. Veja: Lista de exigências 🔴 CRÍTICAS
   4. Consulte: LOG_EXIGENCIAS_COMPLETO.txt para detalhes

CENÁRIO 5: "Preciso gerar um novo log com as exigências"
   Solução:
   1. No terminal, execute: python gerar_log_exigencias.py
   2. Novo arquivo: LOG_EXIGENCIAS_COMPLETO.txt
   3. Resultado: Log atualizado conforme instrucoes/geral.md

═══════════════════════════════════════════════════════════════════════════════
✅ RESUMO RÁPIDO
═══════════════════════════════════════════════════════════════════════════════

DOCUMENTOS GERADOS:
✓ 3 Arquivos de Texto com Logs (totalizando 88 KB)
✓ 2 Scripts Python para Regeneração
✓ 1 Arquivo README (Este arquivo)

TOTAL DE CONTEÚDO:
✓ 20 Seções Documentadas
✓ 70+ Exigências Possíveis
✓ 15 Categorias Principais
✓ 3 Normativos Aplicáveis
✓ 10+ Palavras-chave Rastreáveis

DISTRIBUIÇÃO POR CRITICIDADE:
✓ 🔴 Críticas: 20 (28%)
✓ 🟠 Altas: 25 (36%)
✓ 🟡 Médias: 25 (36%)

═══════════════════════════════════════════════════════════════════════════════
📞 SUPORTE
═══════════════════════════════════════════════════════════════════════════════

Dúvida sobre exigências específicas?
└─ Consulte: LOG_EXIGENCIAS_COMPLETO.txt (SEÇÃO X relevante)

Precisa localizar rapidamente?
└─ Use: INDICE_RAPIDO_EXIGENCIAS.txt (Busca por palavra-chave)

Quer entender a estrutura?
└─ Leia: SUMARIO_EXECUTIVO.txt (Visão geral)

Precisa regenerar os logs?
└─ Execute: python gerar_log_exigencias.py

═══════════════════════════════════════════════════════════════════════════════
FIM DO README
═══════════════════════════════════════════════════════════════════════════════

Documentação de Exigências do Sistema ORCN
Baseado em: instrucoes/geral.md
Data de Geração: 11/12/2026

Para mais informações, consulte os arquivos inclusos neste diretório.
