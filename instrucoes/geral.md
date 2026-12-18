# ORCN - Automação de Download/Análise de codumentos do SCH
Este projeto automatiza o download de anexos de requerimentos do sistema SCH da ANATEL. Uma automação básica da análise também é esperada.

## Orientações gerais
- TODOS os import devem estar no cabeçalho dos arquivos .py. Nenhum import pode estar aninhado no meio do código.
- NUNCA faça commits de código.
- NUNCA crie arquivos .md ou .txt SEM autorização PRÉVIA.
- NUNCA deixe o código com PROBLEMAS, após a intervenção.
- A inclusão de uma funcionalidade não pode remover uma outra já existente. A não ser que seja explicitamente autorizado.
- O arquivo const.py NÃO pode possuir funções, apenas constantes.
- Funções de uso geral, utilitárias, devem estar no aquivo core/utils.py
- Ignore todos os arquivos .py começados com tbn_* .
- Todo o código modificado deve ter sua funcionalidade comentada.
- NÃO use print, apenas log_info.
- DRY - códigos comuns TEM QUE ser reutilizados.
- Códigos comuns, devem estar no arquivo utils.py - Se for o caso, organizado em classes.
- NUNCA deixe código não utilizado (invocado ou chamado por/em outros trechos do código) após uma modificação.
- Não crie qualquer documento MD sem autorização prévia. Todas as regras de negócio devem ser documentadas nesse arquivo.

## 🔧 Funcionalidades

As funcionalidades da aplicação são:

### Download de arquivos

- No modo Auto, para exigências iniciadas por **Preencher ESPECIFICAÇÕES conforme CCT - há divergência(s).**, inclui apenas o título completo como descrição e ignora todos os subitens. Usa **Características Técnicas erradas** como motivo e deixa **Documento Relacionado** sem seleção.
- No modo Auto, para exigências iniciadas por **Confirmar o nome comercial do(s) modelo(s) como sendo**, inclui todo o texto da exigência na descrição, com **Características Técnicas erradas** como motivo e sem selecionar **Documento Relacionado**.
- No modo Auto, para exigências iniciadas por `Informar "Data de`, inclui todo o texto da exigência na descrição, com **Características Técnicas erradas** como motivo e sem selecionar **Documento Relacionado**.
- Ao cadastrar exigências no modo Auto, cada item é tentado até três vezes. Antes de repetir, o sistema reabre a aba e verifica se o Certifica já o salvou, evitando duplicatas. Se não conseguir cadastrá-lo, registra erro com requerimento, descrição e última falha, e continua com as demais exigências.
- Antes do cadastro, descrições acima de 300 unidades UTF-16, contando cada quebra de linha como duas, são recusadas e registradas no log para tratamento manual, pois o Certifica corta o texto excedente. As demais exigências continuam sendo processadas.
- Para a exigência **O Número do Certificado (CCT) informado no Certifica não corresponde ao número que consta no CCT anexo ao requerimento. Favor verificar e realizar os ajustes devidos.**, o modo Auto inclui dois registros com a mesma descrição: primeiro relacionado ao CCT e depois ao RACT analisados. Ambos usam **Características Técnicas erradas**; se não identificar os dois documentos, não inclui esses registros e registra erro.
- Ao escolher **Download**, selecione o sistema **SCH (S)** ou **Certifica(C)**.
- A opção **SCH (S)** mantém o fluxo de download atual. A opção **Certifica(C)** abre https://appsnet/Acesso/, aguarda o login do usuário (até a página exibir "Caixa de Entrada Analista") e pergunta o tipo de download (1. Retornos para estudo, 2. Requerimentos em análise, 3. Todos) e o escopo (1. Todos os requerimentos, 2. Um requerimento específico). Se o escopo for **um requerimento específico**, o script lê a lista do tipo escolhido, exibe os requerimentos numerados (com a opção "Cancelar e voltar") e, para o escolhido, apenas cria a pasta e baixa os anexos (respeitando e atualizando `download_status.json`), sem gravar o JSON, ajustar abas ou gerar o `ResumoCCT.pdf`. Para **todos**, segue o fluxo abaixo. Em seguida lê a lista de requerimentos do(s) tipo(s), cria/renomeia a pasta de cada um em `req_inbox` (como no SCH), abre o link do requerimento e grava `<AA.NNNNN>.json` com os blocos `requerimento`, `fabricante`, `solicitante`, `ocd`, `lab`, `produto`, `modelos`, `caracteristicas_tecnicas` e `certificado`. `caracteristicas_tecnicas.produtos` contém o produto principal, com as características antes salvas em `frequencias`, e os demais produtos. Em seguida ajusta os campos previstos nas abas, depois baixa, na mesma pasta, os anexos dos tipos do SCH mais "Registro de Ocorrências" e "Reaproveitamento de Número de Homologação SCH" (`CERTIFICA_TIPOS_ANEXO_BAIXAR`), nomeados `[tipo][aaaa.mm.dd HHhMMmSSs][arquivo - descrição].pdf`, ignorando os marcados "(DESATIVADO)". 
- A opção **T. Auto** é exclusiva do Certifica: percorre todos os requerimentos de **Retornos para estudo** e **Requerimentos em análise**. Após cada download concluído, analisa aquele requerimento antes de seguir para o próximo. Ao final, analisa também todos os demais requerimentos com status `completed` em `download_status.json` e gera um relatório consolidado com todos os concluídos cuja análise foi possível, ordenados pelo número no formato `AA.NNNNN`. Acrescenta linhas à planilha ORCN com o texto da seção **Exigência** na coluna J (**Situação**); quando não houver exigências, grava `Em aprovação`. Nenhuma linha existente é alterada. Se o registro mais recente do requerimento já tiver os mesmos dados, data e situação, não acrescenta uma duplicata. Depois, para cada requerimento concluído analisado, inclui no Certifica as exigências para as quais há regra de preenchimento definida; se não estiver nas listas do analista, procura-o na Caixa Geral. Se o arquivo não existir, o requerimento não estiver registrado ou seu status não for `completed`, não inclui exigências. Para exigências iniciadas por **Incluir no campo Produto | Especificações Adicionais a informação:**, usa o texto completo do item quando não houver subitens; havendo subitens, cria um registro por subitem, repetindo o título do item junto com aquele subitem na descrição. Exigências iniciadas por **O e-mail certificacao@anatel.gov.br não é válido, deve-se informar um e-mail do próprio fabricante no respectivo cadastro no Certifica** ou **Informar nome(s) do(s) modelo(s) conforme CCT** usam o texto completo do item quando não houver subitens. Para esses três tipos, o **Motivo da Exigência** é **Características Técnicas erradas** e **Documento Relacionado** fica sem seleção. Para exigências iniciadas por **Registrar explicitamente no RACT a avaliação da conformidade, ou a não aplicabilidade, dos seguintes requisitos transversais vigentes aplicáveis:**, cria um registro por subitem, repetindo o título do item junto com o subitem; não inclui o subitem do **Ato nº 2436, de 7 de março de 2023** sobre requisitos de segurança cibernética. O motivo também é **Características Técnicas erradas** e o **Documento Relacionado** é o RACT analisado que originou a exigência; se não for possível identificar uma correspondência única entre esse arquivo e as opções do formulário, registra erro e não salva a exigência. Para exigências iniciadas por **No caso de dispensa de ensaios de SAR - previstos no Ato nº 17865, de 30 de dezembro de 2023 - observar o Ato nº 4083, especificamente no item 6.6.8.3. Basta copiar e colar a opção de texto pertinente no CCT.**, usa o texto completo do item, motivo **Documento com informação inconsistente** e **Documento Relacionado** igual ao CCT analisado; se não for possível identificar uma correspondência única entre o CCT analisado e as opções do formulário, registra erro e não salva a exigência. Salva cada registro, mas não aciona **Enviar Exigência**. Outros tipos de exigência, ainda sem regra de campos, são registrados no log e ignorados até que suas regras sejam definidas.
- No modo Auto, quando o relatório gerar a exigência de que `CPF/CPNJ Solicitante` não consta no CCT, também inclui imediatamente depois **Informar o número do CPNJ do Solicitante no CCT com o formato "CNPJ: XX.XXX.XXX/XXXX-XX".**; usa **Características Técnicas erradas** e deixa **Documento Relacionado** sem seleção.
- Sempre que essa exigência de informar o CNPJ do Solicitante for gerada, a exigência **"CPF/CPNJ Solicitante" do Solicitante informado(s) no Certifica não consta(m) no CCT - favor verificar/corrigir, nos termos do item 6.6.8.1. do Ato nº 4083, de 31 de julho de 2020.** também deve constar no relatório de análise e, consequentemente, na coluna J (**Situação**) do `ORCN.xlsx`, além de ser incluída no Certifica. As duas exigências usam **Características Técnicas erradas** e deixam **Documento Relacionado** sem seleção.
- Na leitura das listas do Certifica, o download e o modo Auto aguardam a atualização da lista após cada troca e percorrem todas as páginas. Caso não seja possível ler o total informado, registram erro em vez de tratar a lista como completa.
- Ao preencher **Descrição** no modo Auto, remove o numeral, o ponto e o espaço inicial do item, transforma quebras de linha internas em espaços e, quando há subitem, conserva apenas uma quebra de linha entre o título e o subitem.
- Para associar o CCT ou RACT analisado a **Documento Relacionado**, aceita tanto o nome do arquivo isolado quanto o formato `tipo do documento — nome do arquivo`, conferindo o tipo com o do arquivo local. Se não houver exatamente uma opção correspondente, registra erro e não salva a exigência.
- No modo Auto, o terminal mantém o banner inicial, a espera pelo login, a quantidade de requerimentos encontrados e pendentes, o progresso `Requerimento X/N`, o resumo final dos arquivos e os erros. Omite detalhes da leitura das listas, mensagens informativas por requerimento e etapas intermediárias de salvamento/compilação, sem remover suas chamadas de log do código.

#### Automação de Reaproveitamento de Homologação

Após o download dos anexos, o sistema verifica automaticamente se há necessidade de alterar o número de homologação:

1. **Verificação de Correspondência**: Confere se o número de requerimento (`num_req`, ex: ABCDE/FG) corresponde aos dígitos iniciais do código de homologação (`cod_homologacao`, ex: ABCDE-FG-HIJLM).
2. **Se Correspondência SIM**: Busca arquivos do tipo "Reaproveitamento de Número de Homologação SCH" na pasta do requerimento.
3. **Extração de Números Alternativos**: Extrai números no padrão XXXXX-XX-XXXXX dos arquivos encontrados, usando OCR se necessário.
4. **Validação**: 
   - Se nenhum número alternativo for encontrado: nenhuma ação é tomada
   - Se múltiplos números forem encontrados: registra erro (esperava-se apenas um)
   - Se exatamente um número for encontrado: procede com a alteração automática no Certifica
5. **Alteração Automática no Certifica** (quando aplicável):
   - Abre a "Caixa Geral" do Certifica
   - Aciona o filtro e preenche o campo "Número do Requerimento"
   - Clica em "Pesquisar" e abre o requerimento encontrado
   - Na aba "Fabricante", clica em "Alterar Número de Homologação"
   - Preenche o campo com o novo número encontrado
   - Confirma a alteração e, após a confirmação de sucesso no Certifica, atualiza `requerimento.cod_homologacao` no JSON do requerimento

Por fim abre **Resumo**. Se `Portaria n° 2257` ainda não estiver visível no Resumo, recarrega a página sem usar o cache (equivalente a **Ctrl+F5**) e repete a verificação até o texto aparecer. Então clica em **Gerar PDF** e salva o arquivo na pasta do requerimento como `ResumoCCT.pdf`; se o nome já existir, usa `ResumoCCT(1).pdf`, `ResumoCCT(2).pdf` e assim por diante, sem sobrescrever arquivos existentes.
- ✅ Download automático de PDFs por categoria
- ✅ Nomenclatura padronizada dos arquivos
- ✅ Controle de timeout preventivo (28 minutos)
- ✅ Verificação de arquivos existentes (não redownload)
- ✅ Atualização automática da planilha Excel
- ✅ Navegação por múltiplas páginas (100 itens por página)
- ✅ Automação de reaproveitamento de números de homologação

#### 📋 Categorias de PDFs

O sistema busca PDFs nas seguintes categorias:
- Outros
- ART
- Selo ANATEL
- Relatório de Avaliação da Conformidade - RACT
- Manual do Produto
- Certificado de Conformidade Técnica - CCT
- Contrato Social
- Fotos internas
- Relatório de Ensaio
- Fotos do produto
- Reaproveitamento de Número de Homologação SCH (Certifica)

### Análise de requerimentos

O sistema de análise automatizada avalia todos os documentos de um requerimento e gera relatórios estruturados dos resultados.

#### 🔍 Processo de Análise

**1. Análise por Requerimento**
- Cada requerimento é analisado individualmente
- Todos os documentos da pasta do requerimento são processados
- Aplicação de roteiros específicos por tipo de documento
- Validação automática de conformidade técnica

**2. Tipos de Documentos Analisados**
- O título de cada seção do requerimento no relatório inclui o status do download de `download_status.json`: `completed` em azul e `in_progress` ou `failed` em vermelho. Se o status não estiver registrado ou for inválido, exibe **Desconhecido** em vermelho.
- **CCT (Certificado de Conformidade Técnica)**: Validação de datas, equipamentos e conformidade
- **RACT (Relatório de Avaliação da Conformidade Técnica)**: Verificação de ensaios e normas
- **Manual do Produto**: Análise de especificações técnicas
- **Relatório de Ensaio**: Validação de testes e resultados
- **ART (Anotação de Responsabilidade Técnica)**: Verificação de responsáveis técnicos
- **Fotos do Produto**: Análise visual e conformidade
- **Contrato Social**: Validação de dados da empresa
- Durante a análise, PDFs que falharem ao abrir são listados no início do relatório e acrescentam `failed` ao título do requerimento, sem alterar o status de download. Erros posteriores à abertura, como falhas de extração ou validação, não recebem esse marcador.
- Havendo mais de um CCT ou RACT na pasta do requerimento, é analisado o documento que contém a data mais recente no texto do PDF (ou no OCR, quando necessário), aceitando `dd/mm/aaaa` e datas por extenso em português. Se as datas do conteúdo forem iguais ou não forem encontradas, prevalece a data mais recente no nome do arquivo; persistindo o empate, mantém-se o primeiro documento encontrado.
- Na lista de equipamentos do relatório de cada requerimento, os nomes são identificados sem aceitar palavras parciais; se o nome de um equipamento estiver inteiramente dentro do nome de outro mais específico, só é contado separadamente quando também ocorrer fora desse nome. Depois, os equipamentos são relacionados às famílias em `familias_equipamentos.json` pelo ID. Equipamentos com o mesmo ID são agrupados e exibidos uma única vez com o nome da família; quando não há família correspondente, o nome é obtido em `equipamentos.json`.
- As palavras-chave `reaproveitar`, `reaproveitando`, `reutilizar` e `reutilizando` também são buscadas e exibidas no relatório. Quando uma delas for encontrada, ou quando houver um anexo do tipo **Reaproveitamento de Número de Homologação SCH**, o relatório inclui **Alterar homologação** em vermelho e negrito logo após o item **OCD** do requerimento.
- A validação **Modelos** aparece antes de **Exigência**: quando todos os modelos do JSON são encontrados no CCT, exibe o item `Modelos: OK`; se algum não for encontrado, acrescenta às exigências o item **Informar nome(s) do(s) modelo(s) conforme CCT.**, seguido, entre parênteses, pelos nomes dos modelos não encontrados. Se o nome comercial inteiro de algum modelo for `-`, `N/A`, `NA` ou `Não aplicável`, acrescenta uma exigência para confirmar o valor encontrado ou corrigir o cadastro, exibindo cada nome comercial inválido entre aspas. A comparação ignora maiúsculas/minúsculas e aceita `Não aplicável` com ou sem acentos. O item **Exigência** aparece alinhado como item de lista. Quando há pendências, aparece em vermelho com uma lista numerada para cada ação e subitens com marcadores para informações ausentes; sem pendências, aparece em azul. Quando uma norma com status revogado(a) em `normas.json` é citada no CCT, inclui nas exigências o nome da norma com a indicação de que foi citada nesse documento, concordando "citado"/"citada" com o tipo da norma; isso se aplica mesmo quando ela também é citada no RACT. Normas revogadas citadas apenas no RACT não geram exigência. A validação **Normativos** é apresentada em uma tabela única com as colunas Norma, Observação e Status; o Status sempre exibe `RACT/CCT`, colorindo cada nome de acordo com a validação correspondente e mantendo a barra em preto; nomes em cinza (norma não aplicável àquele documento) aparecem também tachados. Quando há medição numérica em qualquer campo SAR no JSON do requerimento, o Ato nº 17865 aparece em azul para RACT e CCT. Para cada ocorrência de `ipv6` no CCT, só gera a exigência se a mesma frase/período não contiver `não suporta IPv6`, `não implementa IPv6` ou `IPv6 não aplicá`. A comparação ignora maiúsculas/minúsculas, acentos e espaços; a terceira forma é aceita como prefixo de `IPv6 não aplicável`. Se a verificação for necessária, confere se a frase correspondente está em `produto` → `Especificações Adicionais` do JSON do requerimento. As ocorrências de `produto não acabado`, `vinculado` e `vinculada` também são verificadas contra esse campo.
- A validação das citações de documentos normativos continua sendo executada, mas a exigência iniciada por **Adequar as citações aos documentos normativos nesse documento** fica temporariamente omitida dos relatórios de análise.
- A exigência de registrar a avaliação ou a não aplicabilidade do Ato nº 7971 no RACT só é gerada quando houver menção válida a IPv6 no CCT, conforme os mesmos critérios de exceção acima, e o ato não for citado no RACT. Menções em outros documentos, isoladamente, não geram essa exigência.
- A exigência de registrar no RACT a avaliação da conformidade ou a não aplicabilidade dos Atos nº 1120, de 19 de fevereiro de 2018 (Compatibilidade Eletromagnética), e nº 17087, de 19 de dezembro de 2022 (Segurança Elétrica), é gerada quando forem aplicáveis e não estiverem citados no RACT. Se o CCT indicar que o produto é não acabado, esses dois atos não são incluídos nessa exigência.
- A captura das características técnicas mantém as linhas repetidas nas tabelas de origem, inclusive quando os dados estão distribuídos em mais de uma tabela com o mesmo cabeçalho. A validação identifica linhas repetidas dentro de cada produto e inclui em **Exigência** a orientação para remover todas as cópias, listando cada linha repetida com o total de ocorrências (`(xN)`). A comparação considera todas as colunas e ignora espaços; valores vazios e `-` não aparecem na linha exibida.
- A captura das características técnicas do produto principal aceita os cabeçalhos específicos de qualquer tipo de equipamento, incluindo os que não possuem a coluna `Faixa de Frequências`, e mantém as tabelas dos subprodutos separadas. Na validação regulatória, `Frequência Fundamental (MHz)` é tratada como frequência de transmissão; tabelas sem campo de frequência não geram erro de faixa.
- A análise do CCT valida, quando informados no bloco `certificado` do JSON do requerimento, o **Número do Certificado** (comparação sensível a maiúsculas e minúsculas, ignorando espaços) e as **Data de Emissão do CCT** e **Data de Validade do Certificado** (comparação da data, aceitando formatos numéricos e por extenso em português). Para datas não encontradas, as exigências orientam informar o valor conforme o CCT; quando ambas estiverem ausentes, uma única exigência solicita as duas datas.
- A análise do CCT também confere os valores não vazios de `fabricante` (`UNIDADES FABRIS`, `CNPJ`) e `solicitante` (`CPF/CPNJ Solicitante`) do JSON. O CPF/CNPJ do solicitante e os campos não relacionados a CNPJ são comparados literalmente, inclusive a pontuação. Para o CNPJ do fabricante, a comparação considera os 14 dígitos e ignora a pontuação entre eles, inclusive hífen, travessão e soft hyphen inserido na extração do PDF. Se algum valor não constar no CCT, o bullet correspondente lista somente os campos preenchidos que faltam; valores vazios são ignorados. Quando `CPF/CPNJ Solicitante` não consta no CCT, a análise também gera, imediatamente depois, a exigência **Informar o número do CPNJ do Solicitante no CCT com o formato "CNPJ: XX.XXX.XXX/XXXX-XX".**; ambas são incluídas no relatório e no Certifica no modo Auto. Não são verificadas `Razão Social`, `Nome/Razão Social` nem os campos de `lab`.
- **Validação de E-mail do Fabricante**: Durante a geração do relatório de análise, o e-mail do fabricante (campo `E-mail` no bloco `fabricante` do JSON) é validado de acordo com as seguintes regras: (1) Se o e-mail pertencer ao domínio `anatel.gov.br` ou for de um OCD cadastrado em `OCDs.json`, é considerado inválido e gera a exigência **"O e-mail XXXX não é válido, deve-se informar um e-mail do próprio fabricante."** (2) Se não atender ao padrão básico de e-mail válido (algo@algo.algo), gera a exigência **"O e-mail XXXX não parece válido, favor verificar/corrigir cadastro, se necessário."** A validação é case-insensitive e ignora espaços em branco. Se o campo de e-mail estiver vazio ou ausente, nenhuma exigência é gerada.
- A análise não compara as características técnicas do JSON com as tabelas do CCT, pois os formatos dessas tabelas não são padronizados.
- Quando o CCT contém `produto não acabado`, verifica se o arquivo mais recente de **Fotos Externas do Produto** contém a frase “Por se tratar de produto não acabado, o produto sob homologação é integralmente identificado pelas fotos internas, cujo arquivo está anexado no campo respectivo”, ignorando maiúsculas/minúsculas e espaços. Se a frase não estiver presente ou não houver esse anexo, acrescenta às exigências: **Corrigir  “Fotos Externas do Produto”, conforme orientação passada por meio do item 6.6.3.2. I  do Ato nº 4083, de 31 de julho de 2020.**
- A exigência de avaliação de SAR é incluída quando nenhum dos campos `SAR (W/kg) Cabeça`, `SAR (W/kg) Tronco` ou `SAR (W/Kg) Membro` contém valor numérico no JSON do requerimento (como número ou string numérica, inclusive com vírgula decimal) e o CCT não contém uma declaração que desobrigue o Ato nº 17865. As declarações desobrigatórias do CCT são usadas nessa validação, mas não são impressas no relatório.
- Quando o CCT contém `e.i.r.p.`, se nenhum campo do JSON cujo título contenha `eirp` ou `e.i.r.p.` tiver valor numérico, cada campo encontrado gera uma exigência para preenchê-lo conforme informado no CCT. A comparação do título ignora maiúsculas e minúsculas; números em formato brasileiro, como `1,25`, são aceitos.

#### 📊 Saídas do Sistema

Quando todos os equipamentos identificados nos CCTs de um requerimento forem do tipo `EQ093`, a análise verifica se `produto` → `Especificações Adicionais` contém a orientação sobre observar, no fornecimento e no uso, as condições do Regulamento sobre Equipamentos de Radiocomunicação de Radiação Restrita. Se estiver ausente, a orientação é incluída em **Exigência**.

**1. Arquivo JSON de Análise**
- Resultado estruturado da análise de cada requerimento
- Contém status de conformidade por documento
- Inclui detalhes de não conformidades encontradas
- Metadados de processamento e timestamps

**2. Relatório PDF Consolidado**
- Sumário executivo de todos os requerimentos analisados
- Estatísticas de conformidade por categoria
- Lista detalhada de não conformidades
- Recomendações de ações corretivas

#### ⚙️ Regras de Análise

O sistema utiliza arquivos de configuração JSON para definir:
- **`regras.json`**: Regras de negócio e validações
- **`equipamentos.json`**: Catálogo de equipamentos homologados
- **`familias_equipamentos.json`**: Famílias de equipamentos identificadas por ID para agrupamento na lista do relatório
- **`requisitos.json`**: Mapeamento equipamento-norma
- **`normas.json`**: Especificações técnicas por norma
- A verificação semanal de vigência ignora URLs do SEI e URLs de arquivos PDF (extensão `.pdf`, mesmo quando seguida por parâmetros).
- **`ocds.json`**: Códigos OCDS para classificação

#### 🚨 Status de Análise

- ✅ **Conforme**: Documento atende todos os requisitos
- ⚠️ **Não Conforme**: Documento apresenta irregularidades
- ❓ **Inconclusivo**: Análise requer revisão manual
- ❌ **Erro**: Falha no processamento do documento

## 📁 Estrutura do Projeto

```
orcn_utils/
├── core/                    # Módulos principais
│   ├── analyzer.py         # Motor de análise de documentos
│   ├── downloader.py       # Sistema de download
│   ├── log_print.py        # Sistema de logging
│   └── menu.py             # Interface do usuário
├── utils/                   # Arquivos de configuração
│   ├── equipamentos.json   # Catálogo de equipamentos
│   ├── normas.json         # Especificações técnicas
│   ├── regras.json         # Regras de análise
│   ├── requisitos.json     # Mapeamento equipamento-norma
│   └── ocds.json           # Códigos de classificação
├── instrucoes/             # Documentação
│   └── geral.md            # Este arquivo
└── [scripts principais]    # Scripts de execução
```

## 🎯 Orientações gerais

- O sistema opera em dois modos principais: **Download** e **Análise**
- Todos os arquivos de configuração estão centralizados na pasta `utils/`
- Os logs são gerados automaticamente durante a execução
- O sistema possui proteções contra timeout e falhas de rede
- A nomenclatura de arquivos segue padrões específicos da ANATEL

## ⚡ Como Usar

### Execução Principal
```bash
python main.py
```

### Modo de Análise
```bash
python demo.py  # Para demonstração
```

## 🚀 Como Compilar o Executável
```bash
python build_exe.py
```

## 🔧 Configuração

### Arquivos de Configuração
Antes de executar, certifique-se de que os arquivos JSON na pasta `utils/` estão atualizados:
- Verifique se `equipamentos.json` contém todos os equipamentos necessários
- Confirme que `regras.json` possui as validações atualizadas
- Certifique-se de que `requisitos.json` mapeia corretamente equipamentos e normas

### Parâmetros do Sistema
- **Timeout**: 28 minutos por operação
- **Itens por página**: 100 requerimentos
- **Formato de saída**: PDF + JSON
- **Controle de duplicatas**: Automático

## 📊 Atualização da Planilha ORCN

### Função `processar_requerimentos_excel`

A função `processar_requerimentos_excel` em `core/utils.py` permite atualizar automaticamente a planilha ORCN.xlsx com informações de requerimentos.

#### Uso da Função

```python
from core.utils import processar_requerimentos_excel

# Processar um requerimento específico
processar_requerimentos_excel("25.06969")

# Processar todos os requerimentos do diretório
processar_requerimentos_excel("*")
```

#### Funcionalidades

- **Leitura de JSONs**: Lê arquivos `xx.xxxxx.json` do diretório de requerimentos
- **Verificação de Duplicatas**: Na análise padrão, não adiciona uma linha se já houver uma linha com os mesmos dados em B-H e a data de hoje em I. No Auto, compara também a situação em J com o registro mais recente do requerimento.
- **Mapeamento Automático**: Mapeia dados do JSON para colunas da planilha (A-K):
  - **A**: `Simplificada`
  - **B**: Nº do Requerimento
  - **C**: Nº de Homologação  
  - **D**: Nº do Certificado
  - **E**: Tipo do Produto
  - **F**: Modelo Produto e Nome Comercial, um par por linha na mesma célula
  - **G**: Solicitante
  - **H**: Fabricante
  - **I**: Data do processamento, como data Excel exibida em `dd/mm/aaaa`
  - **J**: Em branco na análise padrão; situação no modo Auto
  - **K**: Em branco
- **Processamento em Lote**: Suporte ao caractere "*" para processar todos os requerimentos
- **Relatório Detalhado**: Gera relatório de processamento com estatísticas

#### Requisitos

- **Dependências**: `pandas`, `openpyxl`
- **Arquivos**: Planilha ORCN.xlsx na localização configurada
- **Estrutura**: Diretórios de requerimentos no formato `xx.xxxxx` com arquivos JSON correspondentes

#### Comportamento

1. **Validação**: Verifica existência de arquivos e diretórios necessários
2. **Carregamento**: Lê planilha Excel e identifica requerimentos existentes
3. **Processamento**: Para cada requerimento:
   - Verifica se já existe na planilha uma linha com os mesmos dados em B-H e a data atual em I
   - Lê arquivo JSON correspondente
   - Mapeia dados para formato da planilha
   - Adiciona nova linha se necessário
4. **Salvamento**: Acrescenta linhas à planilha, sem alterar linhas existentes
5. **Relatório**: Apresenta estatísticas de processamento
