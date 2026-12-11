#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script para gerar um log completo com TODAS as exigências possíveis
do relatório de análise, conforme especificado em instrucoes/geral.md
"""

from datetime import datetime

def gerar_log_exigencias():
    """Gera um log no terminal com todas as exigências possíveis."""
    
    timestamp = datetime.now().strftime("%d/%m/%Y %H:%M:%S")
    
    log = f"""
{'='*100}
RELATÓRIO DE ANÁLISE - LOG COMPLETO DE EXIGÊNCIAS POSSÍVEIS
{'='*100}
Data/Hora da Geração: {timestamp}
Documento de Referência: instrucoes/geral.md

{'='*100}
SEÇÃO 1: INFORMAÇÕES DE IDENTIFICAÇÃO DO REQUERIMENTO
{'='*100}

[REQUERIMENTO]
├── Status do Download: [COMPLETED|IN_PROGRESS|FAILED|DESCONHECIDO] (colorido conforme status)
├── Número do Requerimento: AA.NNNNN
├── Número de Homologação: XXXXX-XX-XXXXX
├── Código OCD: OCD_XXXX
├── Tipo de Produto: [tipo do equipamento]
└── Data de Processamento: dd/mm/aaaa

{'='*100}
SEÇÃO 2: DADOS DO CERTIFICADO (CCT)
{'='*100}

[CERTIFICADO DE CONFORMIDADE TÉCNICA - CCT]
├── Status: [Conforme|Não Conforme|Inconclusivo|Erro de Processamento]
├── Documento Analisado: [CCT mais recente por data]
├── Número do Certificado: XXXXXXXXXXXXXXXX
├── Data de Emissão: dd/mm/aaaa
├── Data de Validade: dd/mm/aaaa
└── Conformidade Técnica: [OK|PENDÊNCIAS]

Possíveis Exigências (CCT):
├── 🔴 Informar Número do Certificado conforme CCT
├── 🔴 Informar Data de Emissão do Certificado conforme CCT
├── 🔴 Informar Data de Validade do Certificado conforme CCT
├── 🔴 Informar Número do Certificado e datas conforme CCT
├── 🔴 Corrigir "Fotos Externas do Produto" (produto não acabado) conforme Ato nº 4083
├── 🔴 Verificar/Corrigir campos CNPJ:
│   ├── CNPJ UNIDADES FABRIS do fabricante não encontrado
│   ├── CNPJ SOLICITANTE não encontrado
│   └── [listar cada campo não encontrado]
├── 🔴 Revisar OCR para validação de CNPJ e dados (conforme necessário)
├── 🔴 Corrigir informações de fabricante não encontradas no CCT
├── 🔴 Corrigir informações de solicitante não encontradas no CCT
├── 🔴 Verificar redação do campo SAR para conformidade
├── 🔴 Preencher campo EIRP conforme informado no CCT
└── 🔴 [campo específico não encontrado] conforme CCT

{'='*100}
SEÇÃO 3: VALIDAÇÃO DE MODELOS
{'='*100}

[MODELOS DO PRODUTO]
├── Status: [OK|PENDÊNCIAS]
├── Modelos Cadastrados: [lista dos modelos]
├── Modelos Encontrados no CCT: [lista dos encontrados]
└── Modelos Não Encontrados: [lista dos não encontrados]

Possíveis Exigências (Modelos):
├── 🔴 Modelos: OK (quando todos encontrados)
├── 🔴 Informar nome(s) do(s) modelo(s) conforme CCT
│   └── (Modelos não encontrados: [modelo1], [modelo2], ...)
├── 🔴 Confirmar ou corrigir nome comercial do modelo
│   └── (Nomes inválidos: "-", "N/A", "NA" ou "Não aplicável")
└── 🔴 Revisar cadastro de modelos conforme especificação do fabricante

{'='*100}
SEÇÃO 4: VALIDAÇÃO DE CARACTERÍSTICAS TÉCNICAS
{'='*100}

[CARACTERÍSTICAS TÉCNICAS]
├── Status: [Validação Concluída|Erros Detectados]
├── Produtos Identificados: [lista de produtos]
├── Tabelas Analisadas: [quantidade e fontes]
└── Linhas Duplicadas: [sim/não]

Possíveis Exigências (Características Técnicas):
├── 🔴 Remover linhas duplicadas encontradas:
│   ├── Linha: [descrição da linha] (xN ocorrências)
│   ├── Linha: [descrição da linha] (xN ocorrências)
│   └── Verificar todas as tabelas do CCT
├── 🔴 Validar faixa de frequências conforme normas aplicáveis
├── 🔴 Preencher "Frequência Fundamental (MHz)" conforme CCT
├── 🔴 Corrigir especificações técnicas conforme o equipamento
└── 🔴 Validar características de cada subproduto separadamente

{'='*100}
SEÇÃO 5: EQUIPAMENTOS IDENTIFICADOS
{'='*100}

[EQUIPAMENTOS]
├── Equipamentos Encontrados: [lista com IDs]
├── Famílias Identificadas: [lista com nomes de família]
├── Total de Equipamentos: [número]
└── Status: [Válidos|Necessária Revisão]

Equipamentos Detectados:
├── Equipamento 1: [nome] (ID: EQ[número])
│   └── Família: [família correspondente]
├── Equipamento 2: [nome] (ID: EQ[número])
│   └── Família: [família correspondente]
└── [demais equipamentos]

Possíveis Exigências (Equipamentos):
├── 🔴 Revisar classificação do equipamento
├── 🔴 Validar equipamento não encontrado em base de dados
└── 🔴 Verificar família correspondente ao equipamento

{'='*100}
SEÇÃO 6: ANÁLISE DE NORMATIVOS - RACT
{'='*100}

[RELATÓRIO DE AVALIAÇÃO DA CONFORMIDADE TÉCNICA - RACT]
├── Status: [Conforme|Não Conforme|Inconclusivo|Erro de Processamento]
├── Documento Analisado: [RACT mais recente por data]
└── Conformidade: [OK|PENDÊNCIAS]

Tabela de Normativos (RACT):
┌─────────────────────────────────────────────────────────────────────────┐
│ Norma                      │ Observação                   │ Status        │
├─────────────────────────────────────────────────────────────────────────┤
│ NBR xxxxx                  │ [descrição/nota]             │ ✅ RACT/CCT   │
│ ABNT NBR xx-x:xxxx         │ [descrição/nota]             │ ✅ RACT/~~CCT~~ │
│ Resolução xxxx             │ Norma REVOGADA               │ ⚠️  RACT/CCT   │
│ [normativo encontrado]     │ [observação específica]      │ [status]      │
└─────────────────────────────────────────────────────────────────────────┘

Possíveis Exigências (RACT/Normativos):
├── 🔴 Revisar ensaios conforme norma [XXX]:
│   ├── Verificar conformidade de ensaios
│   ├── Validar critérios de aceitação
│   └── Confirmar valores medidos
├── 🔴 Norma [XXXX] encontrada com status REVOGADO(A) - Necessária ação
├── 🔴 Preencher campos ausentes relacionados a ensaios
├── 🔴 Validar aplicabilidade da norma ao equipamento
└── 🔴 Revisar ensaios de [tipo específico] conforme normas vigentes

{'='*100}
SEÇÃO 7: VALIDAÇÃO SAR (TAXA DE ABSORÇÃO ESPECÍFICA)
{'='*100}

[VALIDAÇÃO SAR]
├── Presença de Medição SAR: [Sim|Não]
├── Campos Numéricos Encontrados: [lista de campos]
└── Obrigatoriedade do Ato nº 17865: [Sim|Não]

Possíveis Exigências (SAR):
├── 🔴 Preencher campo SAR (W/kg) Cabeça conforme CCT/RACT
├── 🔴 Preencher campo SAR (W/kg) Tronco conforme CCT/RACT
├── 🔴 Preencher campo SAR (W/Kg) Membro conforme CCT/RACT
├── 🔴 Validar valores de SAR conforme Ato nº 17865
└── 🔴 Incluir declaração de dispensa de SAR no CCT (se aplicável)

{'='*100}
SEÇÃO 8: VALIDAÇÃO EIRP (E.I.R.P.)
{'='*100}

[VALIDAÇÃO EIRP]
├── Presença de E.I.R.P. no CCT: [Sim|Não]
├── Campos EIRP no JSON: [lista de campos encontrados]
├── Campos com Valores Numéricos: [quantidade]
└── Necessidade de Preenchimento: [Sim|Não]

Possíveis Exigências (EIRP):
├── 🔴 Preencher campo [nome do campo EIRP] conforme CCT
├── 🔴 Preencher campo [nome do campo EIRP] conforme CCT
└── 🔴 Validar unidades de EIRP conforme normas aplicáveis

{'='*100}
SEÇÃO 9: VALIDAÇÃO IPv6
{'='*100}

[VALIDAÇÃO IPv6]
├── Presença de IPv6 no CCT: [Sim|Não|Não Aplicável]
├── Suporte Declarado: [Sim|Não|Declarado como Não Aplicável]
└── Verificação em Especificações: [Realizada|Não Necessária]

Possíveis Exigências (IPv6):
├── 🔴 Confirmar suporte IPv6 nas Especificações Adicionais
├── 🔴 Corrigir informação sobre IPv6 nas Especificações
├── 🔴 Validar compatibilidade IPv6 conforme RACT
└── 🔴 Revisar especificações sobre suporte IPv6

{'='*100}
SEÇÃO 10: VALIDAÇÃO DE PRODUTO NÃO ACABADO
{'='*100}

[VALIDAÇÃO PRODUTO NÃO ACABADO]
├── Classificação: [Produto Acabado|Produto Não Acabado]
├── Referência no CCT: [encontrada|não encontrada]
└── Conformidade: [OK|PENDÊNCIAS]

Possíveis Exigências (Produto Não Acabado):
├── 🔴 Corrigir "Fotos Externas do Produto" conforme Ato nº 4083, item 6.6.3.2.I
│   └── Necessária frase: "Por se tratar de produto não acabado, o produto sob 
│       homologação é integralmente identificado pelas fotos internas..."
└── 🔴 Revisar arquivo de Fotos Internas do Produto

{'='*100}
SEÇÃO 11: VALIDAÇÃO DE VINCULAÇÃO E REAPROVEITAMENTO
{'='*100}

[REAPROVEITAMENTO E VINCULAÇÃO]
├── Palavras-chave Encontradas: [reaproveitar|reaproveitando|reutilizar|reutilizando|não encontrado]
├── Anexo "Reaproveitamento de Número de Homologação SCH": [Sim|Não]
├── Necessidade de Alteração: [Sim|Não]
└── Status: [OK|REQUER AÇÃO]

Possíveis Exigências (Reaproveitamento):
├── 🔴 ⚠️  ALTERAR HOMOLOGAÇÃO (quando palavras-chave ou anexo encontrados)
├── 🔴 Verificar compatibilidade com reaproveitamento
├── 🔴 Validar número de homologação alternativo
└── 🔴 Revisar correspondência entre requerimento e homologação

{'='*100}
SEÇÃO 12: VALIDAÇÃO DE RESTRIÇÕES REGULATÓRIAS
{'='*100}

[RESTRIÇÕES REGULATÓRIAS]
├── Equipamento EQ093: [Sim|Não]
├── Orientação sobre Radiação Restrita: [Presente|Ausente]
└── Campo "Especificações Adicionais": [Revisado|Não Revisado]

Possíveis Exigências (Radiação Restrita):
├── 🔴 Incluir orientação em "Especificações Adicionais" sobre:
│   └── "Observar, no fornecimento e no uso, as condições do Regulamento sobre 
│       Equipamentos de Radiocomunicação de Radiação Restrita"
└── 🔴 Revisar conformidade com Regulamento de Radiação Restrita

{'='*100}
SEÇÃO 13: VALIDAÇÃO DE FOTOS E DOCUMENTAÇÃO VISUAL
{'='*100}

[FOTOS DO PRODUTO]
├── Fotos Externas: [presente|ausente|conforme|não conforme]
├── Fotos Internas: [presente|ausente|conforme|não conforme]
├── Data dos Arquivos: [data mais recente]
└── Status: [OK|PENDÊNCIAS]

Possíveis Exigências (Fotos):
├── 🔴 Revisar conformidade das Fotos Externas do Produto
├── 🔴 Revisar conformidade das Fotos Internas do Produto
├── 🔴 Corrigir descrição das fotos conforme Ato aplicável
└── 🔴 Anexar fotos em conformidade com as especificações

{'='*100}
SEÇÃO 14: VALIDAÇÃO DE E-MAIL DO FABRICANTE
{'='*100}

[E-MAIL DO FABRICANTE]
├── E-mail Registrado: [endereço@email.com]
├── Domínio: [@domínio.com.br]
├── Validação de Padrão: [Válido|Inválido]
└── Conformidade: [OK|PENDÊNCIAS]

Possíveis Exigências (E-mail):
├── 🔴 O e-mail XXXX não é válido, deve-se informar um e-mail do próprio fabricante
│   └── (E-mail pertence a anatel.gov.br ou OCD cadastrado)
├── 🔴 O e-mail XXXX não parece válido, favor verificar/corrigir cadastro
│   └── (Não atende padrão básico: algo@algo.algo)
└── 🔴 Revisar dados de contato do fabricante

{'='*100}
SEÇÃO 15: VALIDAÇÃO DE DADOS DA EMPRESA
{'='*100}

[DADOS DA EMPRESA]
├── Fabricante: [nome da empresa]
├── Solicitante: [nome da empresa/pessoa]
├── CNPJ Fabricante: [xx.xxx.xxx/xxxx-xx]
├── CPF/CNPJ Solicitante: [xxx.xxx.xxx-xx ou xx.xxx.xxx/xxxx-xx]
└── Conformidade: [OK|PENDÊNCIAS]

Possíveis Exigências (Dados da Empresa):
├── 🔴 Corrigir CNPJ do Fabricante conforme CCT
├── 🔴 Corrigir CPF/CNPJ Solicitante conforme CCT
├── 🔴 Validar dados de UNIDADES FABRIS conforme CCT
├── 🔴 Revisar informações de Contato
└── 🔴 Verificar consistência de dados entre requerimento e CCT

{'='*100}
SEÇÃO 16: VALIDAÇÃO DE DOCUMENTAÇÃO TÉCNICA
{'='*100}

[MANUAL DO PRODUTO]
├── Status: [Conforme|Não Conforme|Inconclusivo|Não Anexado]
├── Especificações Encontradas: [sim|não|parcial]
└── Conformidade Técnica: [OK|PENDÊNCIAS]

Possíveis Exigências (Manual):
├── 🔴 Revisar especificações técnicas no Manual do Produto
├── 🔴 Validar conformidade do Manual conforme RACT
└── 🔴 Anexar Manual atualizado do Produto

[RELATÓRIO DE ENSAIO]
├── Status: [Conforme|Não Conforme|Inconclusivo|Não Anexado]
├── Ensaios Validados: [sim|não|parcial]
└── Conformidade: [OK|PENDÊNCIAS]

Possíveis Exigências (Ensaios):
├── 🔴 Revisar resultados de ensaios conforme RACT
├── 🔴 Validar equipamentos utilizados nos ensaios
└── 🔴 Anexar Relatório de Ensaio completo

[ANOTAÇÃO DE RESPONSABILIDADE TÉCNICA - ART]
├── Status: [Conforme|Não Conforme|Inconclusivo|Não Anexado]
├── Responsáveis Técnicos: [identificados|não identificados]
└── Conformidade: [OK|PENDÊNCIAS]

Possíveis Exigências (ART):
├── 🔴 Revisar dados dos Responsáveis Técnicos
├── 🔴 Validar registros profissionais
└── 🔴 Anexar ART atualizada

[CONTRATO SOCIAL]
├── Status: [Conforme|Não Conforme|Inconclusivo|Não Anexado]
├── Dados da Empresa: [validados|não validados]
└── Conformidade: [OK|PENDÊNCIAS]

Possíveis Exigências (Contrato Social):
├── 🔴 Revisar dados do Contrato Social
├── 🔴 Validar CNPJ e Razão Social
└── 🔴 Anexar Contrato Social atualizado

{'='*100}
SEÇÃO 17: ERROS DE PROCESSAMENTO
{'='*100}

[DOCUMENTOS COM FALHA AO ABRIR]
├── PDFs que falharam ao abrir: [lista]
└── Impacto no Status: [failed acrescentado ao título do requerimento]

Documentos que Falharam:
├── ❌ [nome do PDF] - Erro: [descrição do erro]
├── ❌ [nome do PDF] - Erro: [descrição do erro]
└── [demais erros]

Possíveis Exigências (Erros):
├── 🔴 Revisar arquivo: [nome do PDF] - Necessária conversão ou reenvio
├── 🔴 Reenviar documento legível: [nome do arquivo]
└── 🔴 Validar integridade dos arquivos PDF anexados

{'='*100}
SEÇÃO 18: RESUMO DE EXIGÊNCIAS
{'='*100}

[RESUMO CONSOLIDADO]
├── Status Geral: [Conforme|Não Conforme|Inconclusivo|Com Erros]
├── Total de Exigências: [número]
├── Categorias Afetadas: [lista de categorias com pendências]
└── Prioridade Máxima: [listar exigências críticas]

Classificação de Prioridade:
├── 🔴 CRÍTICA (Conformidade Obrigatória):
│   ├── Número do Certificado/Datas
│   ├── Modelos do Produto
│   ├── Dados de Fabricante e Solicitante
│   ├── Validação SAR/EIRP
│   ├── Fotos Conforme Ato nº 4083
│   └── Alteração de Homologação
├── 🟠 ALTA (Deve Ser Resolvida):
│   ├── Duplicação de Características Técnicas
│   ├── Conformidade com Normativos Revogados
│   ├── E-mail do Fabricante Inválido
│   └── Especificações Adicionais Obrigatórias
└── 🟡 MÉDIA (Recomendado):
    ├── Revisão de Fotos
    ├── Validação de Dados Secundários
    └── Verificações de Compatibilidade

{'='*100}
SEÇÃO 19: OBSERVAÇÕES TÉCNICAS
{'='*100}

[NOTAS IMPORTANTES]

1. ACEITAÇÃO DE FORMATOS:
   ├── Datas: Aceita formato dd/mm/aaaa e datas por extenso em português
   ├── CNPJ: Comparação considera 14 dígitos ignorando pontuação
   ├── E-mail: Comparação case-insensitive, ignora espaços
   └── Faixas de Frequência: Validadas conforme tipo de equipamento

2. CRITÉRIOS DE SELEÇÃO DE DOCUMENTOS:
   ├── CCT/RACT: Prioridade à data mais recente no conteúdo
   ├── Desempate: Data do nome do arquivo
   ├── Terceiro Desempate: Primeiro documento encontrado
   └── OCR: Utilizado quando necessário

3. VALIDAÇÕES ESPECIAIS:
   ├── Palavras-chave: Busca exata (reaproveitar, reaproveitando, reutilizar, reutilizando)
   ├── Produtos Não Acabados: Validação específica de frase em Fotos Externas
   ├── Equipamentos EQ093: Verificação obrigatória de Radiação Restrita
   └── IPv6: Exceções para "não suporta", "não implementa", "não aplicável"

4. TRATAMENTO DE ERROS:
   ├── Falha ao Abrir: Registrada no início, adiciona "failed" ao título
   ├── Erros de Extração: Não alteram status de download
   ├── Erros de Validação: Incluídos nas exigências específicas
   └── Erros de OCR: Retentar com recursos melhorados

{'='*100}
SEÇÃO 20: REFERÊNCIAS E NORMATIVOS
{'='*100}

[NORMATIVOS APLICÁVEIS]

├── Ato nº 4083 (31 de julho de 2020)
│   └── Item 6.6.3.2.I: Requisitos para Fotos Externas de Produtos Não Acabados
├── Ato nº 17865
│   └── Validação de Taxa de Absorção Específica (SAR)
├── Resolução Anatel [número]
│   └── [descrição do normativo]
├── Regulamento sobre Equipamentos de Radiocomunicação de Radiação Restrita
│   └── Aplicável a equipamentos EQ093
└── [demais normativos aplicáveis]

[DOCUMENTOS DE REFERÊNCIA]

├── instrucoes/geral.md: Este documento (Especificações Completas)
├── utils/regras.json: Regras de Negócio
├── utils/equipamentos.json: Catálogo de Equipamentos
├── utils/familias_equipamentos.json: Famílias de Equipamentos
├── utils/normas.json: Especificações de Normas
├── utils/requisitos.json: Mapeamento Equipamento-Norma
└── utils/ocds.json: Códigos de Classificação OCD

{'='*100}
FIM DO RELATÓRIO
{'='*100}
Relatório gerado automaticamente pelo sistema ORCN - Análise de Requerimentos
Todas as exigências possíveis foram documentadas conforme especificações técnicas.

Data/Hora de Término: {timestamp}
{'='*100}
"""
    
    return log


if __name__ == "__main__":
    print(gerar_log_exigencias())
