import os
import re
import time
from contextlib import nullcontext
from datetime import date, datetime
from typing import Callable, Dict, List, Optional, Tuple
from playwright.sync_api import Locator, Page, sync_playwright
from core.log_print import (
    log_info,
    log_erro,
    log_progresso,
    silenciar_logs_info,
)
from core.const import (
    CHROME_PATH, CHROME_ARGS, CERTIFICA_URL, CERTIFICA_TEXTO_LOGIN_OK, BOTOES,
    TEXTO_PORTARIA_RESUMO, NOME_ARQUIVO_RESUMO_CCT,
    CERTIFICA_INTERVALO_MONITORAMENTO, CERTIFICA_DIV_POR_TIPO,
    CERTIFICA_SELETOR_CONTADOR, CERTIFICA_TIMEOUT_CONTADOR,
    CERTIFICA_ID_DIV_LISTA, CERTIFICA_CAMPOS_REQUERIMENTO,
    CERTIFICA_INDICE_PRIMEIRA_COLUNA, CERTIFICA_TIMEOUT_PAGINA,
    CERTIFICA_ABA_FABRICANTE, CERTIFICA_ABA_SOLICITANTE, CERTIFICA_ABA_PRODUTO,
    CERTIFICA_ABA_ESPECIFICACOES, CERTIFICA_ABA_LABORATORIO, CERTIFICA_ABA_CERTIFICADO,
    CERTIFICA_ROTULO_INICIO_OCD, CERTIFICA_CABECALHO_MODELOS,
    CERTIFICA_CAMPOS_LABORATORIO,
    CERTIFICA_JS_LER_ABA, CERTIFICA_TIPOS_ANEXO_BAIXAR, CERTIFICA_ABA_ANEXOS,
    CERTIFICA_TEXTO_ANEXO_DESATIVADO, CERTIFICA_TIMEOUT_DOWNLOAD, CERTIFICA_TIMEOUT_GERAR_PDF,
    MAX_TENTATIVAS_EXIGENCIA_CERTIFICA, CERTIFICA_LIMITE_DESCRICAO_EXIGENCIA,
    CERTIFICA_JS_LER_ANEXOS, CARACTERES_INVALIDOS, SEPARADOR_LINHA,
    CERTIFICA_ABA_INFO_ADICIONAIS, CERTIFICA_ESPERA_POSTBACK_MS, FRASES
)
from core.utils import (
    get_profile_dir, criar_pasta_se_nao_existir, salvar_json,
    requerimento_ja_baixado, marcar_requerimento_em_progresso,
    obter_requerimentos_pendentes,
    marcar_requerimento_concluido, marcar_requerimento_com_erro,
    carregar_log_downloads,
)
from core.homologacao_reaproveitamento import (
    localizar_link_requerimento_na_tabela,
    preencher_numero_requerimento_filtro,
    processar_reaproveitamento_homologacao_apos_download,
)


PREFIXO_EXIGENCIA_ESPECIFICACOES = (
    "Incluir no campo Produto | Especificações Adicionais a informação:"
)
PREFIXO_EXIGENCIA_RACT = (
    "Registrar explicitamente no RACT a avaliação da conformidade, ou a não "
    "aplicabilidade, dos seguintes requisitos transversais vigentes aplicáveis:"
)
PREFIXO_EXIGENCIA_DISPENSA_SAR = (
    "No caso de dispensa de ensaios de SAR - previstos no Ato nº 17865, de 30 "
    "de dezembro de 2023 - observar o Ato nº 4083, especificamente no item "
    "6.6.8.3. Basta copiar e colar a opção de texto pertinente no CCT."
)
PREFIXO_EXIGENCIA_DIVERGENCIA_ESPECIFICACOES = (
    "Preencher ESPECIFICAÇÕES conforme CCT - há divergência(s)."
)
PREFIXO_EXIGENCIA_NOME_COMERCIAL_MODELOS = (
    "Confirmar o nome comercial do(s) modelo(s) como sendo"
)
PREFIXO_EXIGENCIA_DATA_CERTIFICADO = 'Informar "Data de '
PREFIXO_EXIGENCIA_NUMERO_CERTIFICADO_DIVERGENTE = (
    "O Número do Certificado (CCT) informado no Certifica não corresponde "
    "ao número que consta no CCT anexo ao requerimento. Favor verificar e "
    "realizar os ajustes devidos."
)
SUBITEM_RACT_CIBERSEGURANCA_2436 = (
    "Ato nº 2436, de 7 de março de 2023 - Requisitos mínimos mandatórios de "
    "segurança cibernética para avaliação da conformidade de equipamentos CPE "
    "(Customer Premises Equipment)"
)
PREFIXOS_EXIGENCIAS_COM_FORMULARIO = (
    PREFIXO_EXIGENCIA_ESPECIFICACOES,
    PREFIXO_EXIGENCIA_RACT,
    PREFIXO_EXIGENCIA_DISPENSA_SAR,
    PREFIXO_EXIGENCIA_DIVERGENCIA_ESPECIFICACOES,
    PREFIXO_EXIGENCIA_NOME_COMERCIAL_MODELOS,
    PREFIXO_EXIGENCIA_DATA_CERTIFICADO,
    PREFIXO_EXIGENCIA_NUMERO_CERTIFICADO_DIVERGENTE,
    (
        "O e-mail certificacao@anatel.gov.br não é válido, deve-se informar "
        "um e-mail do próprio fabricante no respectivo cadastro no Certifica"
    ),
    "Informar nome(s) do(s) modelo(s) conforme CCT",
    'Informar o número do CPNJ do Solicitante no CCT com o formato "CNPJ:',
    '"CPF/CPNJ Solicitante" do Solicitante informado(s) no Certifica',
)


def _subitem_ract_ciberseguranca_deve_ser_ignorado(subitem: str) -> bool:
    texto = re.sub(r"^[–-]\s*", "", subitem).strip()
    return texto.casefold().startswith(
        SUBITEM_RACT_CIBERSEGURANCA_2436.casefold()
    )


def _exigencia_requer_documento_ract(descricao: str) -> bool:
    texto = re.sub(r"^\d+\.\s+", "", descricao, count=1)
    return texto.casefold().startswith(PREFIXO_EXIGENCIA_RACT.casefold())


def _exigencia_requer_documento_cct(descricao: str) -> bool:
    texto = re.sub(r"^\d+\.\s+", "", descricao, count=1)
    return texto.casefold().startswith(
        PREFIXO_EXIGENCIA_DISPENSA_SAR.casefold()
    )


def _exigencia_requer_documento_cct_e_ract(descricao: str) -> bool:
    texto = re.sub(r"^\d+\.\s+", "", descricao, count=1)
    return texto.casefold().startswith(
        PREFIXO_EXIGENCIA_NUMERO_CERTIFICADO_DIVERGENTE.casefold()
    )


def _obter_nome_documento_analisado(
    numero_requerimento: str,
    resultados_analise: Optional[List[Dict]],
    tipo_documento: str,
) -> Optional[str]:
    if not resultados_analise:
        return None

    resultado = next(
        (
            item
            for item in resultados_analise
            if str(item.get("numero_requerimento")) == numero_requerimento
        ),
        None,
    )
    if resultado is None:
        return None

    documentos = resultado.get("documentos_analisados", [])
    if not isinstance(documentos, list):
        return None
    documento_analisado = next(
        (
            documento
            for documento in documentos
            if isinstance(documento, dict)
            and str(documento.get("tipo", "")).casefold()
            == tipo_documento.casefold()
        ),
        None,
    )
    nome_arquivo = (
        documento_analisado.get("nome_arquivo")
        if documento_analisado
        else None
    )
    return nome_arquivo if isinstance(nome_arquivo, str) and nome_arquivo else None


def _encontrar_opcao_documento_analisado(
    nome_arquivo_local: str,
    opcoes_documento: List[str],
    tipo_documento: str,
) -> str:
    nome_local = os.path.basename(nome_arquivo_local)
    arquivo = re.match(
        r"^\[([^\]]+)\]\[[^\]]+\]\[(.+)\]\.pdf$", nome_local, re.IGNORECASE
    )
    if not arquivo:
        raise ValueError(
            f"Nome local do {tipo_documento.upper()} analisado tem formato "
            f"inesperado: {nome_local}"
        )

    categoria_local = arquivo.group(1).casefold()
    corpo_local = re.sub(CARACTERES_INVALIDOS, "_", arquivo.group(2)).casefold()
    correspondencias = []
    for opcao in opcoes_documento:
        etiqueta = opcao.strip()
        if not etiqueta or etiqueta == "-- Selecione --":
            continue
        # A nova opção prefixa o nome pelo tipo, que também consta no arquivo local.
        categoria_opcao, separador, nome = etiqueta.partition(" — ")
        if separador and re.sub(
            CARACTERES_INVALIDOS, "_", categoria_opcao
        ).casefold() == categoria_local:
            nome_opcao = nome
        else:
            nome_opcao = etiqueta
        nome_opcao = os.path.splitext(nome_opcao)[0]
        nome_opcao = re.sub(CARACTERES_INVALIDOS, "_", nome_opcao).casefold()
        if corpo_local == nome_opcao or corpo_local.startswith(nome_opcao + " - "):
            correspondencias.append(etiqueta)

    if len(correspondencias) != 1:
        raise ValueError(
            f"Não foi possível associar unicamente o {tipo_documento.upper()} "
            "analisado a uma opção de Documento Relacionado "
            f"({len(correspondencias)} correspondências)."
        )
    return correspondencias[0]


def pagina_contem_texto(page, texto):
    """Verifica se o texto aparece na página ou em algum de seus frames."""
    # Normaliza espaços (inclusive não separáveis) para a comparação não depender da formatação
    texto = " ".join(texto.split())
    for frame in page.frames:
        try:
            if texto in " ".join(frame.inner_text("body", timeout=2000).split()):
                return True
        except Exception:
            # Frame em navegação/recarga: tenta novamente no próximo ciclo
            continue
    return False


def aguardar_login_certifica(page, mostrar_confirmacao=True):
    """Monitora a página até que o texto de login concluído seja exibido."""
    log_info(f"Aguardando login do usuário (monitorando '{CERTIFICA_TEXTO_LOGIN_OK}')...")
    while not pagina_contem_texto(page, CERTIFICA_TEXTO_LOGIN_OK):
        time.sleep(CERTIFICA_INTERVALO_MONITORAMENTO)
    if mostrar_confirmacao:
        log_info("Login identificado.")


def abrir_lista_certifica(page, tipo):
    """Clica no link da div correspondente ao tipo escolhido e aguarda a página carregar."""
    div_id = CERTIFICA_DIV_POR_TIPO[tipo]
    log_info(f"Abrindo lista do tipo {tipo}...")
    lista_anterior = page.query_selector(f"#{CERTIFICA_ID_DIV_LISTA}")
    # O onclick (OsAjax) está no <a> dentro da div; clicar no centro da div pode errar o link
    page.click(f"#{div_id} a")
    if lista_anterior is not None:
        # A lista é substituída após o postback; o contador antigo permanece visível até lá.
        page.wait_for_function(
            "(elemento) => !elemento.isConnected",
            arg=lista_anterior,
            timeout=CERTIFICA_TIMEOUT_CONTADOR,
        )
    page.wait_for_selector(
        f"#{CERTIFICA_ID_DIV_LISTA}:visible", timeout=CERTIFICA_TIMEOUT_CONTADOR
    )
    log_info("Página carregada.")


def obter_total_registros(page):
    """Lê o contador de registros ("NNNN registros") da página e retorna NNNN como inteiro."""
    contador = page.wait_for_selector(CERTIFICA_SELETOR_CONTADOR, timeout=CERTIFICA_TIMEOUT_CONTADOR)
    texto = contador.inner_text()
    # Em listas paginadas o texto é "1 a 50 de 780 registros": o total é o último número
    numeros = re.findall(r"\d+", texto)
    if not numeros:
        raise ValueError(f"Contador de registros em formato inesperado: '{texto}'")
    return int(numeros[-1])


def obter_requerimentos_certifica(page):
    """
    Lê a tabela de requerimentos da lista exibida e retorna uma lista de dicts.
    Usa as colunas de índice 2 a 9 (a partir de 0) e o href do link da primeira delas.
    """
    container = page.wait_for_selector(f"#{CERTIFICA_ID_DIV_LISTA}", timeout=CERTIFICA_TIMEOUT_CONTADOR)
    inicio = CERTIFICA_INDICE_PRIMEIRA_COLUNA
    fim = inicio + len(CERTIFICA_CAMPOS_REQUERIMENTO)
    requerimentos = []
    for linha in container.query_selector_all("tr"):
        # Linhas de cabeçalho usam <th> e não possuem <td>
        colunas = linha.query_selector_all("td")
        if len(colunas) < fim:
            continue

        valores = [coluna.inner_text().strip() for coluna in colunas[inicio:fim]]
        requerimento = dict(zip(CERTIFICA_CAMPOS_REQUERIMENTO, valores))

        link = colunas[inicio].query_selector("a")
        # A propriedade href retorna a URL absoluta, utilizável diretamente em page.goto
        requerimento["link"] = link.evaluate("a => a.href") if link else None
        requerimentos.append(requerimento)
    return requerimentos


def ler_requerimentos_do_tipo(page, tipo):
    """Abre a lista do tipo (1 ou 2) e retorna seus requerimentos (lista vazia se não houver)."""
    abrir_lista_certifica(page, tipo)
    total = obter_total_registros(page)
    log_info(f"{total} registros encontrados.")
    if total == 0:
        log_info("Não há requerimentos a analisar.")
        return []
    requerimentos = []
    numeros_lidos = set()
    while len(requerimentos) < total:
        pagina = obter_requerimentos_certifica(page)
        if not pagina:
            raise RuntimeError(
                f"A lista do tipo {tipo} informa {total} registros, mas a página está vazia."
            )
        for requerimento in pagina:
            numero = requerimento["num_req"]
            if not numero or numero in numeros_lidos:
                raise RuntimeError(
                    f"Requerimento vazio ou repetido na lista do tipo {tipo}: {numero!r}"
                )
            numeros_lidos.add(numero)
            requerimentos.append(requerimento)

        if len(requerimentos) >= total:
            break
        seletor_lista = f"#{CERTIFICA_ID_DIV_LISTA}"
        pagina_atual = page.query_selector(
            f"{seletor_lista} .ListNavigation_CurrentPageNumber"
        )
        proxima_pagina = page.query_selector(f"{seletor_lista} .ListNavigation_Next")
        if pagina_atual is None or proxima_pagina is None:
            raise RuntimeError(
                f"Paginação incompleta na lista do tipo {tipo}: "
                f"{len(requerimentos)} de {total} requerimentos lidos."
            )
        proxima_pagina.click()
        page.wait_for_function(
            "(elemento) => !elemento.isConnected",
            arg=pagina_atual,
            timeout=CERTIFICA_TIMEOUT_CONTADOR,
        )

    if len(requerimentos) != total:
        raise RuntimeError(
            f"Total inconsistente na lista do tipo {tipo}: "
            f"{len(requerimentos)} requerimentos lidos para {total} registros."
        )
    log_info(f"{len(requerimentos)} requerimentos lidos da tabela.")
    return requerimentos


def extrair_exigencias_especificacoes_auto(
    situacao: str,
) -> Tuple[List[str], List[str]]:
    """Separa descrições do tipo já mapeado das exigências ainda sem regra de formulário."""
    itens: List[Tuple[str, List[str]]] = []
    titulo_atual: Optional[str] = None
    subitens_atuais: List[str] = []

    def salvar_item_atual() -> None:
        if titulo_atual is not None:
            itens.append((titulo_atual, subitens_atuais.copy()))

    for linha in situacao.splitlines():
        item = re.match(r"^\s*(\d+)\.\s+(.+)$", linha)
        if item:
            salvar_item_atual()
            titulo_atual = f"{item.group(1)}. {item.group(2).strip()}"
            subitens_atuais = []
            continue
        if titulo_atual is not None:
            subitem = re.match(r"^\s*([–-])\s+(.+)$", linha)
            if subitem:
                subitens_atuais.append(f"{subitem.group(1)} {subitem.group(2).strip()}")
            elif linha.strip():
                if subitens_atuais:
                    subitens_atuais[-1] = (
                        f"{subitens_atuais[-1]} {linha.strip()}"
                    )
                else:
                    titulo_atual = f"{titulo_atual} {linha.strip()}"

    salvar_item_atual()

    descricoes: List[str] = []
    sem_regra: List[str] = []
    for titulo, subitens in itens:
        texto_titulo = " ".join(
            re.sub(r"^\d+\.\s+", "", titulo, count=1).split()
        )
        exigencia_divergencia_especificacoes = texto_titulo.casefold().startswith(
            PREFIXO_EXIGENCIA_DIVERGENCIA_ESPECIFICACOES.casefold()
        )
        exigencia_nome_comercial_modelos = texto_titulo.casefold().startswith(
            PREFIXO_EXIGENCIA_NOME_COMERCIAL_MODELOS.casefold()
        )
        exigencia_data_certificado = texto_titulo.casefold().startswith(
            PREFIXO_EXIGENCIA_DATA_CERTIFICADO.casefold()
        )
        exigencia_numero_certificado_divergente = (
            _exigencia_requer_documento_cct_e_ract(texto_titulo)
        )
        if not any(
            texto_titulo.casefold().startswith(prefixo.casefold())
            for prefixo in PREFIXOS_EXIGENCIAS_COM_FORMULARIO
        ):
            sem_regra.append(titulo)
            continue
        if exigencia_divergencia_especificacoes:
            descricoes.append(texto_titulo)
        elif (
            exigencia_nome_comercial_modelos
            or exigencia_data_certificado
            or exigencia_numero_certificado_divergente
        ):
            descricao = texto_titulo
            if subitens:
                descricao += "\n" + "\n".join(
                    " ".join(subitem.split()) for subitem in subitens
                )
            descricoes.append(descricao)
        elif subitens:
            descricoes.extend(
                f"{texto_titulo}\n{' '.join(subitem.split())}"
                for subitem in subitens
                if not (
                    texto_titulo.casefold().startswith(
                        PREFIXO_EXIGENCIA_RACT.casefold()
                    )
                    and _subitem_ract_ciberseguranca_deve_ser_ignorado(subitem)
                )
            )
        else:
            descricoes.append(texto_titulo)
    return descricoes, sem_regra


def _abrir_aba_exigencias_certifica_auto(
    page: Page,
    link: str,
    num_req: str,
) -> Tuple[Locator, Locator]:
    page.goto(link, timeout=CERTIFICA_TIMEOUT_PAGINA)
    page.get_by_text(
        f"N° do Requerimento: {num_req}", exact=True
    ).wait_for(
        state="visible",
        timeout=CERTIFICA_TIMEOUT_PAGINA,
    )
    page.get_by_role("tab", name="Exigências", exact=True).click()
    painel = page.get_by_role("tabpanel", name="Exigências")
    botao_incluir = painel.get_by_role(
        "button", name="Incluir", exact=True
    )
    botao_incluir.wait_for(
        state="visible",
        timeout=CERTIFICA_TIMEOUT_PAGINA,
    )
    return painel, botao_incluir


def _buscar_link_requerimento_caixa_geral(page: Page, num_req: str) -> str:
    """Busca na Caixa Geral um concluído ausente das listas do analista."""
    page.goto(CERTIFICA_URL, timeout=CERTIFICA_TIMEOUT_PAGINA)
    page.wait_for_load_state("networkidle")
    caixa = page.locator("a:has-text('Caixa Geral')").first
    caixa.wait_for(state="visible", timeout=CERTIFICA_TIMEOUT_PAGINA)
    caixa.click()
    page.wait_for_load_state("networkidle")
    filtrar = page.locator("button:has-text('Filtrar'), input[value='Filtrar']").first
    filtrar.wait_for(state="visible", timeout=CERTIFICA_TIMEOUT_PAGINA)
    filtrar.click()
    preencher_numero_requerimento_filtro(page, num_req)
    pesquisar = page.locator("button:has-text('Pesquisar'), input[value='Pesquisar']").first
    pesquisar.wait_for(state="visible", timeout=CERTIFICA_TIMEOUT_PAGINA)
    pesquisar.click()
    link = localizar_link_requerimento_na_tabela(page, num_req)
    return link.evaluate("a => a.href")


def preencher_exigencias_certifica_auto(
    page: Page,
    requerimentos: List[Dict[str, str]],
    situacoes_por_requerimento: Dict[str, str],
    resultados_analise: Optional[List[Dict]] = None,
) -> None:
    """Inclui no Certifica as exigências mapeadas dos downloads concluídos."""
    status_downloads = carregar_log_downloads()

    def iterar_requerimentos_silenciosamente():
        for indice, item in enumerate(requerimentos, start=1):
            numero = item.get("num_req", "")
            log_progresso(
                f"▶️  Requerimento {indice}/{len(requerimentos)}: {numero}"
            )
            with silenciar_logs_info():
                yield item

    for requerimento in iterar_requerimentos_silenciosamente():
        num_req = requerimento.get("num_req", "")
        status_download = status_downloads.get(num_req)
        if not isinstance(status_download, dict) or status_download.get("status") != "completed":
            log_info(
                f"⏭️ Requerimento {num_req or 'sem número'}: exigências não incluídas "
                "porque o download não consta como completed."
            )
            continue

        partes_numero = num_req.split("/")
        if len(partes_numero) != 2 or not all(partes_numero):
            log_erro(
                f"Não foi possível incluir exigências: número inválido '{num_req}'."
            )
            continue
        numero_relatorio = f"{partes_numero[1]}.{partes_numero[0]}"
        situacao = situacoes_por_requerimento.get(numero_relatorio)
        if situacao is None:
            log_erro(
                f"Requerimento {num_req} consta como completed, mas não possui "
                "seção de exigências no relatório Auto."
            )
            continue

        descricoes, tipos_sem_regra = extrair_exigencias_especificacoes_auto(situacao)
        for titulo in tipos_sem_regra:
            log_info(
                f"⏭️ Requerimento {num_req}: exigência ainda sem regra de "
                f"Motivo/Documento Relacionado; não incluída: {titulo}"
            )
        documentos_analisados = {
            "ract": _obter_nome_documento_analisado(
                numero_relatorio, resultados_analise, "ract"
            ),
            "cct": _obter_nome_documento_analisado(
                numero_relatorio, resultados_analise, "cct"
            ),
        }
        exigencias_com_documento = (
            ("RACT", "ract", _exigencia_requer_documento_ract),
            ("CCT", "cct", _exigencia_requer_documento_cct),
        )
        for (
            rotulo_documento,
            tipo_documento,
            exige_documento,
        ) in exigencias_com_documento:
            if any(exige_documento(descricao) for descricao in descricoes) and (
                documentos_analisados[tipo_documento] is None
            ):
                log_erro(
                    f"Não foi possível incluir exigências de {num_req}: "
                    f"o relatório da análise não identifica o {rotulo_documento} "
                    "analisado."
                )
                descricoes = [
                    descricao
                    for descricao in descricoes
                    if not exige_documento(descricao)
                ]
        if any(
            _exigencia_requer_documento_cct_e_ract(descricao)
            for descricao in descricoes
        ) and any(
            documentos_analisados[tipo_documento] is None
            for tipo_documento in ("cct", "ract")
        ):
            log_erro(
                f"Não foi possível incluir a exigência de divergência do "
                f"Número do Certificado para {num_req}: a análise precisa "
                "identificar tanto o CCT quanto o RACT."
            )
            descricoes = [
                descricao
                for descricao in descricoes
                if not _exigencia_requer_documento_cct_e_ract(descricao)
            ]
        if not descricoes:
            continue
        exigencias_para_incluir: List[Tuple[str, Optional[str]]] = []
        for descricao in descricoes:
            # O formulário envia quebras de linha como CRLF e o Certifica corta o excedente.
            tamanho_descricao = len(
                descricao.replace("\n", "\r\n").encode("utf-16-le")
            ) // 2
            if tamanho_descricao > CERTIFICA_LIMITE_DESCRICAO_EXIGENCIA:
                log_erro(
                    f"Exigência de {num_req} não cadastrada: descrição com "
                    f"{tamanho_descricao} unidades UTF-16 excede o limite de "
                    f"{CERTIFICA_LIMITE_DESCRICAO_EXIGENCIA}; necessário "
                    f"tratamento manual. Descrição: {' '.join(descricao.split())}"
                )
                continue
            if _exigencia_requer_documento_cct_e_ract(descricao):
                exigencias_para_incluir.extend(
                    [(descricao, "cct"), (descricao, "ract")]
                )
            else:
                exigencias_para_incluir.append((descricao, None))
        if not exigencias_para_incluir:
            continue

        link = requerimento.get("link")
        if not link:
            try:
                link = _buscar_link_requerimento_caixa_geral(page, num_req)
                if not link:
                    raise ValueError("A pesquisa não retornou um link válido.")
            except Exception as erro:
                log_erro(
                    f"Não foi possível localizar {num_req} na Caixa Geral "
                    f"para incluir exigências: {erro}"
                )
                continue

        try:
            painel, botao_incluir = _abrir_aba_exigencias_certifica_auto(
                page, link, num_req
            )
            descricoes_existentes = {
                " ".join(linha.split())
                for linha in painel.get_by_role("row").all_inner_texts()
            }
        except Exception as erro:
            log_erro(
                f"Não foi possível abrir a aba Exigências no Certifica para "
                f"o requerimento {num_req}: {erro}"
            )
            continue

        reabrir_aba = False
        for descricao, documento_relacionado_exigencia in exigencias_para_incluir:
            descricao_normalizada = " ".join(descricao.split())
            if documento_relacionado_exigencia is None and any(
                descricao_normalizada in linha
                for linha in descricoes_existentes
            ):
                log_info(
                    f"⏭️ Requerimento {num_req}: exigência já existente; "
                    "não será duplicada."
                )
                continue

            cadastrada = False
            ultimo_erro: Optional[Exception] = None
            for tentativa in range(1, MAX_TENTATIVAS_EXIGENCIA_CERTIFICA + 1):
                if tentativa > 1 or reabrir_aba:
                    try:
                        painel, botao_incluir = (
                            _abrir_aba_exigencias_certifica_auto(
                                page, link, num_req
                            )
                        )
                        descricoes_existentes = {
                            " ".join(linha.split())
                            for linha in painel.get_by_role(
                                "row"
                            ).all_inner_texts()
                        }
                        reabrir_aba = False
                    except Exception as erro:
                        ultimo_erro = erro
                        reabrir_aba = True
                        if tentativa < MAX_TENTATIVAS_EXIGENCIA_CERTIFICA:
                            log_info(
                                f"Falha ao preparar o cadastro da exigência "
                                f"para {num_req} (tentativa {tentativa}/"
                                f"{MAX_TENTATIVAS_EXIGENCIA_CERTIFICA}): {erro}"
                            )
                        continue

                if documento_relacionado_exigencia is None and any(
                    descricao_normalizada in linha
                    for linha in descricoes_existentes
                ):
                    log_info(
                        f"✅ Requerimento {num_req}: exigência já foi "
                        "cadastrada no Certifica."
                    )
                    cadastrada = True
                    break

                try:
                    botao_incluir.click()
                    combos = painel.get_by_role("combobox")
                    motivo_combo = combos.nth(0)
                    documento_combo = combos.nth(1)
                    motivo_combo.wait_for(
                        state="visible",
                        timeout=CERTIFICA_TIMEOUT_PAGINA,
                    )
                    documento_combo.wait_for(
                        state="visible",
                        timeout=CERTIFICA_TIMEOUT_PAGINA,
                    )
                    if combos.count() != 2:
                        raise RuntimeError(
                            "O formulário de exigência não apresentou os dois combos esperados."
                        )
                    tipo_documento_relacionado = (
                        documento_relacionado_exigencia
                    )
                    motivo_exigencia = "Características Técnicas erradas"
                    if tipo_documento_relacionado is None:
                        if _exigencia_requer_documento_ract(descricao):
                            tipo_documento_relacionado = "ract"
                        elif _exigencia_requer_documento_cct(descricao):
                            tipo_documento_relacionado = "cct"
                            motivo_exigencia = (
                                "Documento com informação inconsistente"
                            )
                    motivo_combo.select_option(label=motivo_exigencia)
                    if tipo_documento_relacionado:
                        try:
                            opcoes_documento = documento_combo.locator(
                                "option"
                            ).all_text_contents()
                            nome_opcao_documento = (
                                _encontrar_opcao_documento_analisado(
                                    documentos_analisados[
                                        tipo_documento_relacionado
                                    ]
                                    or "",
                                    opcoes_documento,
                                    tipo_documento_relacionado,
                                )
                            )
                        except ValueError as erro:
                            raise RuntimeError(
                                f"Não foi possível selecionar o documento "
                                f"relacionado analisado para {num_req}: {erro}"
                            ) from erro
                        nome_opcao_normalizado = " ".join(
                            nome_opcao_documento.split()
                        )
                        if documento_relacionado_exigencia is not None and any(
                            descricao_normalizada in linha
                            and nome_opcao_normalizado in linha
                            for linha in descricoes_existentes
                        ):
                            log_info(
                                f"⏭️ Requerimento {num_req}: exigência já "
                                f"cadastrada para o documento "
                                f"{nome_opcao_documento}."
                            )
                            reabrir_aba = True
                            cadastrada = True
                            break
                        documento_combo.select_option(
                            label=nome_opcao_documento
                        )
                    else:
                        documento_combo.select_option(label="-- Selecione --")
                    painel.get_by_role("textbox").fill(descricao)
                    painel.get_by_role(
                        "button", name="Salvar", exact=True
                    ).click()
                    botao_incluir.wait_for(
                        state="visible",
                        timeout=CERTIFICA_TIMEOUT_PAGINA,
                    )

                    linhas_apos_salvar = {
                        " ".join(linha.split())
                        for linha in painel.get_by_role(
                            "row"
                        ).all_inner_texts()
                    }
                    if not any(
                        descricao_normalizada in linha
                        for linha in linhas_apos_salvar
                    ):
                        raise RuntimeError(
                            "O Certifica não confirmou a inclusão na lista."
                        )
                    descricoes_existentes = linhas_apos_salvar
                    log_info(f"✅ Exigência incluída para {num_req}.")
                    cadastrada = True
                    break
                except Exception as erro:
                    ultimo_erro = erro
                    reabrir_aba = True
                    if tentativa < MAX_TENTATIVAS_EXIGENCIA_CERTIFICA:
                        log_info(
                            f"Falha ao cadastrar exigência para {num_req} "
                            f"(tentativa {tentativa}/"
                            f"{MAX_TENTATIVAS_EXIGENCIA_CERTIFICA}); "
                            f"será feita nova tentativa: {erro}"
                        )

            if not cadastrada:
                descricao_log = " ".join(descricao.split())
                log_erro(
                    f"Não foi possível cadastrar a exigência no Certifica "
                    f"após {MAX_TENTATIVAS_EXIGENCIA_CERTIFICA} tentativas. "
                    f"Requerimento: {num_req}. Descrição: {descricao_log}. "
                    f"Último erro: {ultimo_erro or 'erro não identificado'}"
                )


def pares_para_dict(pares):
    """Converte pares [rótulo, valor] em dict, removendo ':' final e ignorando rótulos vazios/repetidos."""
    dados = {}
    for rotulo, valor in pares:
        rotulo = rotulo.rstrip(":").strip()
        if rotulo and rotulo not in dados:
            dados[rotulo] = valor
    return dados


def tabela_por_cabecalho(aba, texto_cabecalho):
    """Retorna as linhas das tabelas com o cabeçalho indicado, ou de todas quando ausente."""
    registros = []
    for linhas in aba["tabelas"]:
        if not linhas or (texto_cabecalho is not None and not any(
            texto_cabecalho.casefold() in celula.casefold() for celula in linhas[0]
        )):
            continue
        cabecalho = linhas[0]
        registros.extend(
            dict(zip(cabecalho, linha))
            for linha in linhas[1:]
            if len(linha) == len(cabecalho) and any(linha)
        )
    return registros


def extrair_dados_fabricante(aba):
    """Pares da aba Fabricante; UNIDADES FABRIS vira a lista de nomes das unidades (ListRecords)."""
    dados = pares_para_dict(aba["pares"])
    # O rótulo vem sem valor: cada unidade é um item da lista, cujo primeiro filho é o nome
    unidades = [registro[0] for registro in aba["registros"] if registro and registro[0]]
    if unidades:
        dados["UNIDADES FABRIS"] = unidades
    return dados


def ativar_aba_certifica(page, sufixo):
    """Ativa a aba e espera seu painel terminar de carregar antes da leitura."""
    rotulos = {
        CERTIFICA_ABA_FABRICANTE: "Fabricante",
        CERTIFICA_ABA_SOLICITANTE: "Solicitante",
        CERTIFICA_ABA_PRODUTO: "Produto",
        CERTIFICA_ABA_ESPECIFICACOES: "Especificações",
        CERTIFICA_ABA_LABORATORIO: "Laboratório",
        CERTIFICA_ABA_ANEXOS: "Anexos",
        CERTIFICA_ABA_CERTIFICADO: "Certificado",
    }
    rotulo = rotulos.get(sufixo)
    if rotulo is None:
        raise ValueError(f"Aba do Certifica não mapeada: {sufixo}")

    padrao = re.compile(r"\s*".join(map(re.escape, rotulo.split())))
    aba = page.locator("[role=tab]", has_text=padrao)
    if not aba.count():
        raise RuntimeError(f"Aba '{rotulo}' não encontrada na página do requerimento.")
    aba.first.click()

    seletor_painel = f'[id$="wttab_{sufixo}_block_wtContent"]'
    painel = page.locator(seletor_painel)
    painel.wait_for(state="visible", timeout=CERTIFICA_TIMEOUT_PAGINA)
    page.wait_for_function(
        """seletor => {
            const painel = document.querySelector(seletor);
            return painel && painel.innerText.trim().length > 0;
        }""",
        arg=seletor_painel,
        timeout=CERTIFICA_TIMEOUT_PAGINA,
    )


def ler_aba_certifica(page, sufixo):
    """Lê uma aba da página de análise; retorna {"pares": [...], "tabelas": [...]} (vazio se ausente)."""
    ativar_aba_certifica(page, sufixo)
    aba = page.evaluate(CERTIFICA_JS_LER_ABA, sufixo)
    if aba is None:
        log_erro(f"Aba '{sufixo}' não encontrada na página do requerimento.")
        return {"pares": [], "tabelas": [], "registros": [], "subprodutos": []}
    return aba


def extrair_dados_requerimento_certifica(page):
    """
    Lê a página de análise do requerimento e retorna os blocos do JSON:
    ocd, lab, fabricante, solicitante, produto, modelos,
    caracteristicas_tecnicas e certificado.
    """
    aba_solicitante = ler_aba_certifica(page, CERTIFICA_ABA_SOLICITANTE)
    pares = aba_solicitante["pares"]
    rotulos = [rotulo for rotulo, _ in pares]
    # Antes do marcador: solicitante; depois: OCD
    corte = rotulos.index(CERTIFICA_ROTULO_INICIO_OCD) if CERTIFICA_ROTULO_INICIO_OCD in rotulos else len(pares)

    aba_produto = ler_aba_certifica(page, CERTIFICA_ABA_PRODUTO)
    aba_especificacoes = ler_aba_certifica(page, CERTIFICA_ABA_ESPECIFICACOES)
    aba_laboratorio = ler_aba_certifica(page, CERTIFICA_ABA_LABORATORIO)

    # Mesmo padrão do SCH: o nome do laboratório fica na chave "Nome" (primeiro registro da lista)
    lab = {}
    if aba_laboratorio["registros"]:
        lab = dict(zip(CERTIFICA_CAMPOS_LABORATORIO, aba_laboratorio["registros"][0]))

    produto = pares_para_dict(aba_produto["pares"])
    produtos = [{
        "nome": str(produto.get("Produto") or "").strip(),
        "caracteristicas": tabela_por_cabecalho(
            {"tabelas": aba_especificacoes.get("tabelas_produto_principal", aba_especificacoes["tabelas"])},
            None,
        ),
    }, *aba_especificacoes["subprodutos"]]

    return {
        "fabricante": extrair_dados_fabricante(ler_aba_certifica(page, CERTIFICA_ABA_FABRICANTE)),
        "solicitante": pares_para_dict(pares[:corte]),
        "ocd": pares_para_dict(pares[corte + 1:]),
        "lab": lab,
        "produto": produto,
        "modelos": tabela_por_cabecalho(aba_produto, CERTIFICA_CABECALHO_MODELOS),
        "caracteristicas_tecnicas": {
            "produtos": produtos,
        },
        "certificado": pares_para_dict(ler_aba_certifica(page, CERTIFICA_ABA_CERTIFICADO)["pares"]),
    }


def gravar_json_requerimento_certifica(requerimento, dados, pasta):
    """Substitui o JSON do requerimento por dados recém-coletados."""
    caminho_json = os.path.join(pasta, f"{os.path.basename(pasta)[1:]}.json")
    conteudo = {"requerimento": requerimento, **dados}
    if not salvar_json(conteudo, caminho_json, indent=4):
        raise OSError(f"Não foi possível gravar {caminho_json}")
    log_info(f"JSON salvo: {caminho_json}")


def formatar_data_anexo(data_hora):
    """Converte 'dd/mm/aaaa hh:mm:ss' para 'aaaa.mm.dd HHhMMmSSs'; '0000.00.00' se a data for inválida."""
    match = re.search(r"(\d{2})/(\d{2})/(\d{4})(?:\s+(\d{2}):(\d{2}):(\d{2}))?", data_hora)
    if not match:
        return "0000.00.00"
    dia, mes, ano, hora, minuto, segundo = match.groups()
    data = f"{ano}.{mes}.{dia}"
    # Sem hora na página, mantém só a data
    return f"{data} {hora}h{minuto}m{segundo}s" if hora else data


def nome_arquivo_anexo(anexo):
    """Monta '[tipo][data][arquivo - descrição].pdf' com caracteres inválidos substituídos por '_'."""
    arquivo = os.path.splitext(anexo["arquivo"])[0]
    corpo = f"{arquivo} - {anexo['descricao']}" if anexo["descricao"] else arquivo
    nome = f"[{anexo['tipo']}][{formatar_data_anexo(anexo['data_hora'])}][{corpo}].pdf"
    return re.sub(CARACTERES_INVALIDOS, "_", nome)


def baixar_anexo_por_requisicao(page, link_id, destino):
    """
    Reproduz o __doPostBack do link via requisição HTTP com os cookies da sessão,
    sem acionar o download do navegador (que fechava o contexto). Retorna False se não aplicável.
    """
    alvo = page.evaluate(
        """id => {
            const link = document.getElementById(id);
            const m = link && (link.getAttribute('href') || '').match(/__doPostBack\\('([^']*)','([^']*)'\\)/);
            if (!m) return null;
            const form = link.closest('form') || document.forms[0];
            const campos = {};
            new FormData(form).forEach((v, k) => { if (typeof v === 'string') campos[k] = v; });
            campos['__EVENTTARGET'] = m[1];
            campos['__EVENTARGUMENT'] = m[2];
            return { acao: form.action || location.href, campos };
        }""",
        link_id,
    )
    if not alvo:
        return False
    return postar_e_salvar_arquivo(page, alvo, destino, CERTIFICA_TIMEOUT_DOWNLOAD)


def postar_e_salvar_arquivo(page, alvo, destino, timeout_ms):
    """Envia o formulário via requisição HTTP com os cookies da sessão e grava o arquivo retornado (não HTML)."""
    resposta = page.context.request.post(
        alvo["acao"], form=alvo["campos"], headers={"Referer": page.url},
        timeout=timeout_ms, ignore_https_errors=True,
    )
    conteudo = resposta.body()
    if not resposta.ok or "text/html" in resposta.headers.get("content-type", "") or not conteudo:
        return False
    with open(destino, "wb") as arquivo:
        arquivo.write(conteudo)
    return True


def baixar_resumo_por_requisicao(page, botao_id, destino):
    """
    Reproduz o envio do formulário pelo botão 'Gerar PDF' via requisição HTTP, sem acionar o
    download do navegador (que fecha o contexto). Retorna False se a resposta não for um arquivo.
    """
    alvo = page.evaluate(
        """id => {
            const botao = document.getElementById(id);
            const form = botao && (botao.form || botao.closest('form'));
            if (!form) return null;
            const campos = {};
            new FormData(form).forEach((v, k) => { if (typeof v === 'string') campos[k] = v; });
            campos[botao.name] = botao.value;
            return { acao: form.action || location.href, campos };
        }""",
        botao_id,
    )
    if not alvo:
        return False
    return postar_e_salvar_arquivo(page, alvo, destino, CERTIFICA_TIMEOUT_GERAR_PDF)


def baixar_anexo_por_clique(page, link_id, destino):
    """Alternativa: dispara o clique do link e salva o download do navegador."""
    with page.expect_download(timeout=CERTIFICA_TIMEOUT_DOWNLOAD) as download_info:
        page.evaluate("id => document.getElementById(id).click()", link_id)
    download_info.value.save_as(destino)


def baixar_anexos_certifica(page, pasta):
    """Baixa anexos para a pasta do requerimento, ignorando arquivos desativados."""
    ativar_aba_certifica(page, CERTIFICA_ABA_ANEXOS)
    anexos = page.evaluate(CERTIFICA_JS_LER_ANEXOS, [CERTIFICA_ABA_ANEXOS, CERTIFICA_TEXTO_ANEXO_DESATIVADO])
    if anexos is None:
        log_erro(f"Aba '{CERTIFICA_ABA_ANEXOS}' não encontrada na página do requerimento.")
        return 0, 1
    log_info(f"📎 {len(anexos)} anexo(s) listado(s) na aba Anexos")
    if not anexos:
        log_erro("A aba Anexos não retornou documentos; o requerimento não será marcado como concluído.")
        return 0, 1
    anexos_baixaveis = [
        anexo for anexo in anexos
        if anexo["tipo"] in CERTIFICA_TIPOS_ANEXO_BAIXAR and not anexo["desativado"]
    ]
    if not anexos_baixaveis:
        log_erro("Nenhum anexo ativo dos tipos configurados foi encontrado.")
        return 0, 1
    baixados = 0
    falhas = 0
    for anexo in anexos_baixaveis:
        destino = os.path.join(pasta, nome_arquivo_anexo(anexo))
        if os.path.exists(destino):
            log_info(f"⏭️ Arquivo já existe, pulando: {os.path.basename(destino)}")
            baixados += 1
            continue
        if page.is_closed():
            log_erro("A página do Certifica foi fechada; interrompendo download dos anexos.")
            return baixados, falhas + 1
        try:
            if not baixar_anexo_por_requisicao(page, anexo["link_id"], destino):
                baixar_anexo_por_clique(page, anexo["link_id"], destino)

            baixados += 1
            log_info(f"✅ Baixado: {os.path.basename(destino)}")
        except Exception as e:
            falhas += 1
            log_erro(f"Erro ao baixar anexo '{anexo['arquivo']}': {str(e)}")
    log_info(f"💾 Total de {baixados} PDF(s) salvos em: {pasta}")
    return baixados, falhas


def painel_aba_certifica(page, sufixo, rotulo):
    """Ativa a aba pelo rótulo e retorna o locator do seu painel."""
    # O rótulo pode vir em spans separados, sem espaço entre as palavras
    padrao = re.compile(r"\s*".join(map(re.escape, rotulo.split())))
    page.locator("[role=tab]", has_text=padrao).first.click()
    painel = page.locator(f'[id$="wttab_{sufixo}_block_wtContent"]')
    painel.locator('input[value="Editar"]').wait_for(state="visible", timeout=CERTIFICA_TIMEOUT_PAGINA)
    return painel


def editar_aba_certifica(painel):
    """Entra no modo de edição da aba e aguarda o postback terminar."""
    painel.locator('input[value="Editar"]').click()
    painel.locator('input[value="Salvar"]').wait_for(state="visible", timeout=CERTIFICA_TIMEOUT_PAGINA)


def salvar_aba_certifica(painel):
    """Clica em Salvar e aguarda a aba voltar ao modo leitura."""
    painel.locator('input[value="Salvar"]').click()
    painel.locator('input[value="Editar"]').wait_for(state="visible", timeout=CERTIFICA_TIMEOUT_PAGINA)


def cancelar_edicao_certifica(painel):
    """Sai do modo de edição sem salvar, se estiver nele."""
    try:
        cancelar = painel.locator('input[value="Cancelar Edição"]')
        if cancelar.count() and cancelar.first.is_visible():
            cancelar.first.click()
            painel.locator('input[value="Editar"]').wait_for(state="visible", timeout=CERTIFICA_TIMEOUT_PAGINA)
    except Exception:
        pass


def _data_emissao_cct_ate_hoje(valor_data):
    """Retorna se a data de emissão, em dd/mm/aaaa ou aaaa-mm-dd, não é futura."""
    data_emissao = None
    for formato in ("%d/%m/%Y", "%Y-%m-%d"):
        try:
            data_emissao = datetime.strptime(valor_data.strip(), formato).date()
            break
        except ValueError:
            continue
    return data_emissao is not None and data_emissao <= date.today()


def limpar_campo_aba_certifica(
    page, sufixo, rotulo_aba, seletor_campo, nome_campo, condicao_limpeza=None
):
    """Clica em Editar, limpa o campo se estiver preenchido e salva. Retorna False em caso de erro."""
    painel = None
    try:
        painel = painel_aba_certifica(page, sufixo, rotulo_aba)
        # Condição avaliada com os dados já extraídos, sem ler o DOM nem entrar em edição
        if condicao_limpeza is not None and not condicao_limpeza():
            log_info(
                f"ℹ️ '{nome_campo}' mantido: a Data de Emissão do CCT é futura "
            )
            return True
        # O valor só é carregado no campo após entrar no modo de edição
        editar_aba_certifica(painel)
        campo = painel.locator(seletor_campo)
        campo.wait_for(state="visible", timeout=CERTIFICA_TIMEOUT_PAGINA)
        if not campo.input_value().strip():
            log_info(f"ℹ️ '{nome_campo}' já está vazio.")
            cancelar_edicao_certifica(painel)
            return True
        campo.fill("")
        salvar_aba_certifica(painel)
        log_info(f"✅ '{nome_campo}' limpo e salvo na aba '{rotulo_aba}'.")
        return True
    except Exception as e:
        log_erro(f"Falha ao limpar '{nome_campo}': {e}")
        if painel is not None:
            cancelar_edicao_certifica(painel)
        return False


def preencher_info_adicionais_certifica(page):
    """Marca 'Acompanhar o processo', preenche a justificativa, limpa a data de previsão e salva."""
    painel = None
    try:
        painel = painel_aba_certifica(page, CERTIFICA_ABA_INFO_ADICIONAIS, "Informações Adicionais")
        editar_aba_certifica(painel)
        painel.locator('input[type="checkbox"]').check()
        # O checkbox dispara um postback; a justificativa só fica editável depois dele
        page.wait_for_timeout(CERTIFICA_ESPERA_POSTBACK_MS)
        justificativa = painel.locator('textarea[id$="wtTextJustificativa"]')
        justificativa.wait_for(state="visible", timeout=CERTIFICA_TIMEOUT_PAGINA)
        deadline = time.time() + CERTIFICA_TIMEOUT_PAGINA / 1000
        while not justificativa.is_editable():
            if time.time() > deadline:
                raise TimeoutError("Campo 'Justificativa' não ficou disponível para edição.")
            page.wait_for_timeout(500)
        justificativa.fill(FRASES["analise_simplificada"])
        data = painel.locator('input[id$="wtDataValidadeModelo2"]')
        if data.input_value().strip():
            # O datepicker restaura o valor após fill(""); é preciso apagar via teclado
            data.click()
            page.keyboard.press("Control+A")
            page.keyboard.press("Backspace")
            data.blur()
            page.wait_for_timeout(500)
            if data.input_value().strip():
                raise RuntimeError("Não foi possível limpar a data de previsão de emissão.")
        salvar_aba_certifica(painel)
        log_info("✅ Aba 'Informações Adicionais' preenchida e salva.")
        return True
    except Exception as e:
        log_erro(f"Falha ao preencher 'Informações Adicionais': {e}")
        if painel is not None:
            cancelar_edicao_certifica(painel)
        return False


def ajustar_campos_certifica(page, dados):
    """Limpa/preenche os campos exigidos nas abas. Retorna o número de falhas."""
    resultados = [
        limpar_campo_aba_certifica(
            page, CERTIFICA_ABA_ESPECIFICACOES, "Especificações",
            'textarea[id$="wtObsProduto"]', "Observações do Produto",
        ),
        preencher_info_adicionais_certifica(page),
        limpar_campo_aba_certifica(
            page, CERTIFICA_ABA_CERTIFICADO, "Certificado",
            'textarea[id$="AnaliseCertificadoCCT_wt45"]', "Especificações Complementares",
            # Correção temporária para bug_data_cct_futura; remover ao encerrar o tratamento.
            condicao_limpeza=lambda: _data_emissao_cct_ate_hoje(
                dados.get("certificado", {}).get("Data de Emissão do CCT", "")
            ),
        ),
    ]
    return resultados.count(False)


def gerar_pdf_resumo_certifica(page, pasta):
    """Abre o Resumo, aguarda o texto da Portaria e salva o PDF sem sobrescrever arquivos."""
    prazo = time.monotonic() + CERTIFICA_TIMEOUT_PAGINA / 1000
    padrao_aba = re.compile(r"\s*".join(map(re.escape, BOTOES["resumo"].split())))
    sufixo_painel = BOTOES["resumo"]
    painel = page.locator(f'[id$="wttab_{sufixo_painel}_block_wtContent"]')

    while True:
        restante_ms = int((prazo - time.monotonic()) * 1000)
        if restante_ms <= 0:
            raise TimeoutError(
                f"'{TEXTO_PORTARIA_RESUMO}' não ficou visível na aba '{BOTOES['resumo']}'."
            )

        page.locator("[role=tab]", has_text=padrao_aba).first.click(timeout=restante_ms)
        painel.wait_for(state="visible", timeout=restante_ms)
        page.wait_for_timeout(min(CERTIFICA_ESPERA_POSTBACK_MS, restante_ms))

        # inner_text só considera conteúdo visível, então abas ocultas não geram falso positivo
        if pagina_contem_texto(page, TEXTO_PORTARIA_RESUMO):
            break

        restante_ms = int((prazo - time.monotonic()) * 1000)
        if restante_ms <= 0:
            continue
        log_info(
            f"'{TEXTO_PORTARIA_RESUMO}' não está visível no Resumo; "
            "recarregando a página com Ctrl+F5."
        )
        with page.expect_navigation(wait_until="domcontentloaded", timeout=restante_ms):
            page.keyboard.press("Control+F5")

    botao_gerar_pdf = page.locator(
        'input[value="Gerar PDF"]:visible, button:has-text("Gerar PDF"):visible, '
        'a:has-text("Gerar PDF"):visible'
    ).first
    restante_ms = int((prazo - time.monotonic()) * 1000)
    if restante_ms <= 0:
        raise TimeoutError("Tempo limite excedido antes de gerar o PDF do Resumo.")
    botao_gerar_pdf.wait_for(state="visible", timeout=restante_ms)
    nome_base, extensao = os.path.splitext(NOME_ARQUIVO_RESUMO_CCT)
    destino = os.path.join(pasta, NOME_ARQUIVO_RESUMO_CCT)
    indice = 1
    while os.path.exists(destino):
        destino = os.path.join(pasta, f"{nome_base}({indice}){extensao}")
        indice += 1

    # Espera de até 10 min pela geração; o clique do navegador fecharia o contexto ao baixar
    if not baixar_resumo_por_requisicao(page, botao_gerar_pdf.get_attribute("id"), destino):
        raise RuntimeError("O Certifica não retornou um PDF ao acionar 'Gerar PDF'.")
    log_info(f"✅ Resumo PDF salvo: {os.path.basename(destino)}")


def processar_requerimento_certifica(page, requerimento, somente_anexos=False):
    """
    Cria a pasta do requerimento, abre seu link, lê os dados, grava o JSON e baixa os anexos.
    Com somente_anexos=True, apenas os anexos são baixados (sem JSON, ajuste de abas ou PDF do Resumo).
    """
    num_req = requerimento["num_req"]
    if num_req.count("/") != 1:
        log_erro(f"Número de requerimento inválido (esperado 'num/ano'): '{num_req}'")
        return False
    if requerimento_ja_baixado(num_req):
        log_info(f"✅ Requerimento {num_req} já baixado, pulando.")
        return False
    marcar_requerimento_em_progresso(num_req)
    pasta = criar_pasta_se_nao_existir(num_req)
    if not requerimento.get("link"):
        log_erro(f"Requerimento {num_req} sem link para a página de análise.")
        marcar_requerimento_com_erro(num_req, "Requerimento sem link para a página de análise")
        return False
    log_info(f"Lendo dados do requerimento {num_req}...")
    page.goto(requerimento["link"], timeout=CERTIFICA_TIMEOUT_PAGINA)
    page.get_by_text("N° do Processo SEI:").wait_for(
        state="visible",
        timeout=CERTIFICA_TIMEOUT_PAGINA,
    )
    falhas_campos = 0
    if not somente_anexos:
        dados = extrair_dados_requerimento_certifica(page)
        gravar_json_requerimento_certifica(requerimento, dados, pasta)
        falhas_campos = ajustar_campos_certifica(page, dados)
    baixados, falhas = baixar_anexos_certifica(page, pasta)

    # Processa reaproveitamento de homologação após download dos anexos
    if not somente_anexos:
        caminho_json = os.path.join(pasta, f"{os.path.basename(pasta)[1:]}.json")
        processar_reaproveitamento_homologacao_apos_download(pasta, caminho_json, page)

    falha_resumo = False
    if not somente_anexos:
        try:
            gerar_pdf_resumo_certifica(page, pasta)
            baixados += 1
        except Exception as e:
            falha_resumo = True
            log_erro(f"Falha ao gerar o PDF do Resumo do requerimento {num_req}: {e}")
    if falhas:
        marcar_requerimento_com_erro(num_req, f"Falha ao baixar {falhas} anexo(s)")
        log_erro(f"Requerimento {num_req} marcado com erro por falhas no processamento dos anexos")
    elif falhas_campos:
        marcar_requerimento_com_erro(num_req, f"Falha ao ajustar {falhas_campos} aba(s) do Certifica")
        log_erro(f"Requerimento {num_req} marcado com erro por falhas no preenchimento das abas")
    elif falha_resumo:
        marcar_requerimento_com_erro(num_req, "Falha ao gerar o PDF do Resumo")
        log_erro(f"Requerimento {num_req} marcado com erro por falha na geração do Resumo")
    else:
        marcar_requerimento_concluido(num_req, baixados)
        if baixados:
            log_info(f"✅ Requerimento {num_req} marcado como concluído ({baixados} arquivos)")
        else:
            log_info(f"✅ Requerimento {num_req} marcado como concluído (0 novos arquivos; anexos já existiam)")
    return not (falhas or falhas_campos or falha_resumo)


def baixar_documentos_certifica(
    obter_tipo,
    obter_escopo,
    obter_requerimento,
    ao_concluir_requerimento=None,
    aguardar_enter=True,
    ao_finalizar_ciclo: Optional[
        Callable[[Page, List[Dict[str, str]]], None]
    ] = None,
    modo_auto=False,
):
    """
    Abre o Certifica, aguarda o login do usuário e pergunta o tipo e o escopo do download.
    obter_tipo: função que interage com o usuário e retorna o tipo escolhido (ou None).
    obter_escopo: função que retorna "T" (todos) ou "E" (requerimento específico); None se cancelado.
    obter_requerimento: recebe a lista de requerimentos lidos e retorna o escolhido (ou None).
    """
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch_persistent_context(
                get_profile_dir(),
                headless=False,
                executable_path=CHROME_PATH,
                args=CHROME_ARGS,
                accept_downloads=True,
            )
            try:
                page = browser.new_page()
                page.goto(CERTIFICA_URL)

                aguardar_login_certifica(
                    page, mostrar_confirmacao=not modo_auto
                )
                if modo_auto:
                    log_progresso(SEPARADOR_LINHA)

                tipo = obter_tipo()
                if tipo is None:
                    return

                escopo = obter_escopo()
                if escopo is None:
                    return
                somente_anexos = escopo == "E"

                # "Todos" lê primeiro os retornos para estudo (1) e depois os em análise (2)
                tipos_a_ler = ["1", "2"] if tipo == "3" else [tipo]
                requerimentos: List[Dict[str, str]] = []
                contexto_logs = (
                    silenciar_logs_info() if modo_auto else nullcontext()
                )
                with contexto_logs:
                    for tipo_atual in tipos_a_ler:
                        requerimentos.extend(
                            ler_requerimentos_do_tipo(page, tipo_atual)
                        )
                if not modo_auto:
                    log_info(f"Total de requerimentos lidos: {len(requerimentos)}.")

                # No modo específico, o usuário escolhe um único requerimento da lista lida
                if somente_anexos:
                    escolhido = obter_requerimento(requerimentos)
                    if escolhido is None:
                        return
                    requerimentos = [escolhido]

                if modo_auto:
                    log_progresso(
                        f"🔎 {len(requerimentos)} requerimentos encontrados nas listas"
                    )
                else:
                    log_info(SEPARADOR_LINHA)
                    log_info("🤖 DOWNLOAD CERTIFICA - ANEXOS")
                    log_info(SEPARADOR_LINHA)
                    log_info(f"🔎 {len(requerimentos)} requerimentos encontrados nas listas")

                # Preserva a lista completa para localizar concluídos ao finalizar o Auto.
                requerimentos_lidos = requerimentos
                # Como no SCH, requerimentos já concluídos no download_status.json são pulados
                pendentes = set(obter_requerimentos_pendentes([r["num_req"] for r in requerimentos]))
                requerimentos = [r for r in requerimentos if r["num_req"] in pendentes]
                if somente_anexos and not requerimentos:
                    log_info("✅ O requerimento escolhido já consta como baixado em download_status.json.")

                if requerimentos:
                    log_info(f"⏳ {len(requerimentos)} requerimento(s) serão processados")

                # Para cada requerimento: cria a pasta (ou renomeia, como no SCH), lê a página e grava o JSON
                for indice, requerimento in enumerate(requerimentos, start=1):
                    num_req = requerimento["num_req"]
                    log_progresso(SEPARADOR_LINHA)
                    log_progresso(
                        f"▶️  Requerimento {indice}/{len(requerimentos)}: {num_req}"
                    )
                    log_progresso(SEPARADOR_LINHA)
                    try:
                        with silenciar_logs_info():
                            processado = processar_requerimento_certifica(
                                page, requerimento, somente_anexos
                            )
                            if processado and ao_concluir_requerimento:
                                try:
                                    ao_concluir_requerimento(num_req)
                                except Exception as e:
                                    log_erro(
                                        f"Erro ao analisar requerimento "
                                        f"{num_req}: {str(e)}"
                                    )
                    except Exception as e:
                        log_erro(f"Erro ao processar requerimento {num_req}: {str(e)[:100]}")
                        marcar_requerimento_com_erro(num_req, str(e)[:200])

                if ao_finalizar_ciclo:
                    ao_finalizar_ciclo(page, requerimentos_lidos)

                log_info(SEPARADOR_LINHA)
                log_info("✅ PROCESSAMENTO CONCLUÍDO!")
                log_info(SEPARADOR_LINHA)

                if aguardar_enter:
                    # Mantém o navegador aberto até o usuário confirmar
                    log_info("Pressione ENTER para encerrar...")
                    input()
            finally:
                if not browser.is_closed():
                    browser.close()
    except Exception as e:
        log_erro(f"Erro no download do Certifica: {str(e)}")
