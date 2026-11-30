"""Transforma linhas do CSV OpenAlex em documentos para cinco coleções MongoDB."""

from __future__ import annotations

import hashlib
from collections import defaultdict
from datetime import datetime, timezone
from typing import Any

ORIGEM = "OpenAlex — exportação CSV do site"
ESCOPO = "estatísticas calculadas somente sobre a amostra importada"

COLUNAS_OBRIGATORIAS = {
    "Title", "Author", "Year", "Citation count", "Open access", "Work ID",
    "DOI", "Type", "Date", "Author IDs", "Institution IDs", "Source",
    "Source IDs", "Topic", "Topic IDs", "Institution",
}


def _texto(valor: Any) -> str:
    return str(valor).strip() if valor is not None else ""


def _inteiro(valor: Any, padrao: int = 0) -> int:
    try:
        return int(float(_texto(valor)))
    except (TypeError, ValueError):
        return padrao


def _partes_pipe(valor: Any, preservar_vazios: bool = False) -> list[str]:
    texto = _texto(valor)
    if not texto:
        return []
    partes = [parte.strip() for parte in texto.split("|")]
    return partes if preservar_vazios else [parte for parte in partes if parte]


def _id_curto(valor: str) -> str:
    valor = _texto(valor)
    if not valor:
        return ""
    return valor.rstrip("/").split("/")[-1]


def _id_local(prefixo: str, nome: str, contexto: str) -> str:
    # Sem ID oficial, não pressupõe que homônimos de obras diferentes sejam a mesma entidade.
    chave = f"{contexto}|{nome.casefold()}"
    resumo = hashlib.sha1(chave.encode("utf-8")).hexdigest()[:16]
    return f"LOCAL_{prefixo}_{resumo}"


def _pares_entidade(nomes_raw: Any, ids_raw: Any, prefixo: str, contexto: str) -> list[dict[str, str | None]]:
    nomes = _partes_pipe(nomes_raw, preservar_vazios=True)
    ids = _partes_pipe(ids_raw, preservar_vazios=True)
    quantidade = max(len(nomes), len(ids))
    resultado: list[dict[str, str | None]] = []
    for indice in range(quantidade):
        nome = nomes[indice] if indice < len(nomes) else ""
        identificador = ids[indice] if indice < len(ids) else ""
        if not nome and not identificador:
            continue
        nome = nome or "Nome não informado"
        id_openalex = _id_curto(identificador)
        id_documento = id_openalex or _id_local(prefixo, nome, contexto)
        resultado.append({"id": id_documento, "openalex_id": id_openalex or None, "nome": nome})
    return resultado


def _novo_agregador(entidade_id: str, nome: str, openalex_id: str | None) -> dict[str, Any]:
    return {"id": entidade_id, "openalex_id": openalex_id, "nome": nome, "obras": {}}


def _adicionar_entidade(registro: dict[str, dict[str, Any]], entidade: dict[str, Any], resumo_obra: dict[str, Any]) -> None:
    entidade_id = entidade["id"]
    if entidade_id not in registro:
        registro[entidade_id] = _novo_agregador(entidade_id, entidade["nome"], entidade.get("openalex_id"))
    registro[entidade_id]["obras"][resumo_obra["obra_id"]] = resumo_obra


def _documento_entidade(base: dict[str, Any], tipo: str) -> dict[str, Any]:
    obras = list(base["obras"].values())
    anos = sorted({obra["ano"] for obra in obras if obra["ano"] is not None})
    citacoes = [obra["citacoes"] for obra in obras]
    documento = {
        "_id": base["id"], "openalex_id": base["openalex_id"], "nome": base["nome"],
        "obras_ids": sorted(base["obras"].keys()),
        "quantidade_obras_amostra": len(obras), "anos_publicacao": anos,
        "primeiro_ano_amostra": min(anos) if anos else None,
        "ultimo_ano_amostra": max(anos) if anos else None,
        "citacoes_total_amostra": sum(citacoes),
        "media_citacoes_amostra": round(sum(citacoes) / len(citacoes), 2) if citacoes else 0,
        "obras_com_doi_amostra": sum(1 for obra in obras if obra["tem_doi"]),
        "obras_acesso_aberto_amostra": sum(1 for obra in obras if obra["acesso_aberto"]),
        "origem_dados": ORIGEM, "escopo_estatisticas": ESCOPO,
    }
    if tipo == "autor":
        documento["coautores_nas_obras"] = sorted({autor_id for obra in obras for autor_id in obra["autores_ids"] if autor_id != base["id"]})
        documento["temas_das_obras"] = sorted({tema for obra in obras for tema in obra["temas_nomes"]})
        documento["fontes_das_obras"] = sorted({obra["fonte_nome"] for obra in obras if obra["fonte_nome"]})
    elif tipo == "instituicao":
        documento["temas_das_obras"] = sorted({tema for obra in obras for tema in obra["temas_nomes"]})
        documento["fontes_das_obras"] = sorted({obra["fonte_nome"] for obra in obras if obra["fonte_nome"]})
        documento["autores_das_obras"] = sorted({autor for obra in obras for autor in obra["autores_ids"]})
    elif tipo == "fonte":
        documento["autores_das_obras"] = sorted({autor for obra in obras for autor in obra["autores_ids"]})
        documento["instituicoes_das_obras"] = sorted({inst for obra in obras for inst in obra["instituicoes_ids"]})
        documento["temas_das_obras"] = sorted({tema for obra in obras for tema in obra["temas_nomes"]})
    elif tipo == "tema":
        documento["autores_das_obras"] = sorted({autor for obra in obras for autor in obra["autores_ids"]})
        documento["instituicoes_das_obras"] = sorted({inst for obra in obras for inst in obra["instituicoes_ids"]})
        documento["fontes_das_obras"] = sorted({obra["fonte_nome"] for obra in obras if obra["fonte_nome"]})
    return documento


def transformar_linhas(linhas: list[dict[str, Any]]) -> dict[str, list[dict[str, Any]]]:
    obras_docs: list[dict[str, Any]] = []
    autores: dict[str, dict[str, Any]] = {}
    instituicoes: dict[str, dict[str, Any]] = {}
    fontes: dict[str, dict[str, Any]] = {}
    temas: dict[str, dict[str, Any]] = {}
    data_importacao = datetime.now(timezone.utc)

    for linha in linhas:
        work_id = _id_curto(linha.get("Work ID", ""))
        titulo = _texto(linha.get("Title"))
        if not work_id or not titulo:
            continue
        autorias = _pares_entidade(linha.get("Author"), linha.get("Author IDs"), "A", work_id)
        insts = _pares_entidade(linha.get("Institution"), linha.get("Institution IDs"), "I", work_id)
        fontes_linha = _pares_entidade(linha.get("Source"), linha.get("Source IDs"), "S", work_id)
        temas_linha = _pares_entidade(linha.get("Topic"), linha.get("Topic IDs"), "T", work_id)
        ano = _inteiro(linha.get("Year"), 0) or None
        citacoes = _inteiro(linha.get("Citation count"), 0)
        doi = _texto(linha.get("DOI")) or None
        acesso = _texto(linha.get("Open access")).casefold() == "open access"
        data_publicacao = _texto(linha.get("Date")) or None
        tipo = _texto(linha.get("Type")).casefold() or "não informado"
        fonte_principal = fontes_linha[0] if fontes_linha else None
        resumo_obra = {
            "obra_id": work_id, "ano": ano, "citacoes": citacoes, "tem_doi": bool(doi),
            "acesso_aberto": acesso, "autores_ids": [item["id"] for item in autorias],
            "instituicoes_ids": [item["id"] for item in insts],
            "temas_nomes": [item["nome"] for item in temas_linha],
            "fonte_nome": fonte_principal["nome"] if fonte_principal else None,
        }
        obra = {
            "_id": work_id, "openalex_id": work_id, "titulo": titulo, "doi": doi,
            "ano_publicacao": ano, "data_publicacao": data_publicacao, "tipo": tipo,
            "quantidade_citacoes": citacoes, "acesso_aberto": acesso,
            "autores_ids": [item["id"] for item in autorias],
            "autores_nomes": [item["nome"] for item in autorias],
            "autorias": [{"autor_id": item["id"], "nome": item["nome"], "posicao": posicao} for posicao, item in enumerate(autorias, start=1)],
            "instituicoes_ids": [item["id"] for item in insts],
            "instituicoes_nomes": [item["nome"] for item in insts],
            "instituicoes_embutidas": [{"instituicao_id": item["id"], "nome": item["nome"]} for item in insts],
            "fonte_id": fonte_principal["id"] if fonte_principal else None,
            "fonte_nome": fonte_principal["nome"] if fonte_principal else None,
            "temas_ids": [item["id"] for item in temas_linha],
            "temas_nomes": [item["nome"] for item in temas_linha],
            "temas_embutidos": [{"tema_id": item["id"], "nome": item["nome"]} for item in temas_linha],
            "origem_dados": ORIGEM, "data_importacao": data_importacao,
            "escopo_dados": "amostra de obras exportadas pelo grupo",
        }
        obras_docs.append(obra)
        for autor in autorias:
            _adicionar_entidade(autores, autor, resumo_obra)
        for instituicao in insts:
            _adicionar_entidade(instituicoes, instituicao, resumo_obra)
        for fonte in fontes_linha:
            _adicionar_entidade(fontes, fonte, resumo_obra)
        for tema in temas_linha:
            _adicionar_entidade(temas, tema, resumo_obra)

    return {
        "obras": obras_docs,
        "autores": [_documento_entidade(item, "autor") for item in autores.values()],
        "instituicoes": [_documento_entidade(item, "instituicao") for item in instituicoes.values()],
        "fontes": [_documento_entidade(item, "fonte") for item in fontes.values()],
        "temas": [_documento_entidade(item, "tema") for item in temas.values()],
    }