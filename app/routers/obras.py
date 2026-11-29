"""Consultas às publicações científicas."""

import re
from datetime import date
from typing import Literal

from fastapi import APIRouter, Depends, HTTPException, Query
from pymongo.database import Database

from app.database import get_db
from app.schemas import PaginaDocumentos, serializar_documento

router = APIRouter(prefix="/obras", tags=["Obras"])


@router.get("", response_model=PaginaDocumentos, summary="Listar obras com filtros, ordenação e paginação")
def listar_obras(
    ano_de: int | None = Query(default=None, ge=1900, le=2100),
    ano_ate: int | None = Query(default=None, ge=1900, le=2100),
    data_inicio: date | None = None,
    data_fim: date | None = None,
    citacoes_maior_que: int | None = Query(default=None, ge=0),
    citacoes_menor_que: int | None = Query(default=None, ge=0),
    citacoes_diferentes_de: int | None = Query(default=None, ge=0),
    tipos: str | None = Query(default=None, description="Tipos separados por vírgula"),
    termo: str | None = Query(default=None, description="Busca no título, DOI, autores e temas"),
    somente_acesso_aberto: bool | None = None,
    sem_doi: bool | None = None,
    ordenar_por: Literal["titulo", "ano_publicacao", "quantidade_citacoes"] = "ano_publicacao",
    ordem: Literal["asc", "desc"] = "desc",
    pagina: int = Query(default=1, ge=1),
    limite: int = Query(default=10, ge=1, le=100),
    db: Database = Depends(get_db),
):
    condicoes: list[dict] = []
    if ano_de is not None or ano_ate is not None:
        intervalo = {}
        if ano_de is not None:
            intervalo["$gte"] = ano_de
        if ano_ate is not None:
            intervalo["$lte"] = ano_ate
        condicoes.append({"ano_publicacao": intervalo})
    if data_inicio is not None or data_fim is not None:
        intervalo = {}
        if data_inicio is not None:
            intervalo["$gte"] = data_inicio.isoformat()
        if data_fim is not None:
            intervalo["$lte"] = data_fim.isoformat()
        condicoes.append({"data_publicacao": intervalo})
    if citacoes_maior_que is not None:
        condicoes.append({"quantidade_citacoes": {"$gt": citacoes_maior_que}})
    if citacoes_menor_que is not None:
        condicoes.append({"quantidade_citacoes": {"$lt": citacoes_menor_que}})
    if citacoes_diferentes_de is not None:
        condicoes.append({"quantidade_citacoes": {"$ne": citacoes_diferentes_de}})
    if tipos:
        lista_tipos = [item.strip().lower() for item in tipos.split(",") if item.strip()]
        if lista_tipos:
            condicoes.append({"tipo": {"$in": lista_tipos}})
    if termo:
        regex = {"$regex": re.escape(termo.strip()), "$options": "i"}
        condicoes.append({"$or": [
            {"titulo": regex}, {"doi": regex},
            {"autores_nomes": regex}, {"temas_nomes": regex},
        ]})
    if somente_acesso_aberto is not None:
        condicoes.append({"acesso_aberto": somente_acesso_aberto})
    if sem_doi is True:
        condicoes.append({"doi": None})
    elif sem_doi is False:
        condicoes.append({"doi": {"$ne": None}})
    if ano_de is not None and ano_ate is not None and ano_de > ano_ate:
        raise HTTPException(status_code=422, detail="ano_de não pode ser maior que ano_ate")
    if data_inicio and data_fim and data_inicio > data_fim:
        raise HTTPException(status_code=422, detail="data_inicio não pode ser posterior a data_fim")

    filtro = {"$and": condicoes} if len(condicoes) > 1 else (condicoes[0] if condicoes else {})
    direcao = 1 if ordem == "asc" else -1
    total = db.obras.count_documents(filtro)
    cursor = (
        db.obras.find(filtro)
        .sort([(ordenar_por, direcao), ("_id", 1)])
        .skip((pagina - 1) * limite)
        .limit(limite)
    )
    return {
        "total": total,
        "pagina": pagina,
        "limite": limite,
        "total_paginas": (total + limite - 1) // limite,
        "filtros_aplicados": filtro,
        "dados": serializar_documento(list(cursor)),
    }


@router.get("/{obra_id}", summary="Consultar uma obra pelo ID OpenAlex")
def consultar_obra(obra_id: str, db: Database = Depends(get_db)):
    documento = db.obras.find_one({"_id": obra_id.strip()})
    if documento is None:
        raise HTTPException(status_code=404, detail="Obra não encontrada")
    return serializar_documento(documento)