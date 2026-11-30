"""Consultas de autores, instituições, fontes e temas."""

import re
from fastapi import APIRouter, Depends, HTTPException, Query
from pymongo.database import Database

from app.database import get_db
from app.schemas import PaginaDocumentos, serializar_documento

router = APIRouter(tags=["Recursos"])


def _listar_recurso(db: Database, colecao: str, busca: str | None, min_obras: int | None,
                    pagina: int, limite: int) -> dict:
    condicoes = []
    if busca:
        condicoes.append({"nome": {"$regex": re.escape(busca.strip()), "$options": "i"}})
    if min_obras is not None:
        condicoes.append({"quantidade_obras_amostra": {"$gte": min_obras}})
    filtro = {"$and": condicoes} if len(condicoes) > 1 else (condicoes[0] if condicoes else {})
    total = db[colecao].count_documents(filtro)
    cursor = (
        db[colecao].find(filtro)
        .sort([("nome", 1), ("_id", 1)])
        .skip((pagina - 1) * limite)
        .limit(limite)
    )
    return {
        "total": total,
        "pagina": pagina,
        "limite": limite,
        "total_paginas": (total + limite - 1) // limite,
        "dados": serializar_documento(list(cursor)),
    }


def _detalhar_recurso(db: Database, colecao: str, identificador: str):
    documento = db[colecao].find_one({"_id": identificador.strip()})
    if documento is None:
        raise HTTPException(status_code=404, detail="Registro não encontrado")
    return serializar_documento(documento)


@router.get("/autores", response_model=PaginaDocumentos, summary="Listar e pesquisar autores")
def listar_autores(busca: str | None = None, min_obras: int | None = Query(default=None, ge=1),
                   pagina: int = Query(default=1, ge=1), limite: int = Query(default=10, ge=1, le=100),
                   db: Database = Depends(get_db)):
    return _listar_recurso(db, "autores", busca, min_obras, pagina, limite)


@router.get("/autores/{autor_id}", summary="Consultar autor por ID")
def consultar_autor(autor_id: str, db: Database = Depends(get_db)):
    return _detalhar_recurso(db, "autores", autor_id)


@router.get("/instituicoes", response_model=PaginaDocumentos, summary="Listar e pesquisar instituições")
def listar_instituicoes(busca: str | None = None, min_obras: int | None = Query(default=None, ge=1),
                        pagina: int = Query(default=1, ge=1), limite: int = Query(default=10, ge=1, le=100),
                        db: Database = Depends(get_db)):
    return _listar_recurso(db, "instituicoes", busca, min_obras, pagina, limite)


@router.get("/instituicoes/{instituicao_id}", summary="Consultar instituição por ID")
def consultar_instituicao(instituicao_id: str, db: Database = Depends(get_db)):
    return _detalhar_recurso(db, "instituicoes", instituicao_id)


@router.get("/fontes", response_model=PaginaDocumentos, summary="Listar e pesquisar fontes")
def listar_fontes(busca: str | None = None, min_obras: int | None = Query(default=None, ge=1),
                  pagina: int = Query(default=1, ge=1), limite: int = Query(default=10, ge=1, le=100),
                  db: Database = Depends(get_db)):
    return _listar_recurso(db, "fontes", busca, min_obras, pagina, limite)


@router.get("/fontes/{fonte_id}", summary="Consultar fonte por ID")
def consultar_fonte(fonte_id: str, db: Database = Depends(get_db)):
    return _detalhar_recurso(db, "fontes", fonte_id)


@router.get("/temas", response_model=PaginaDocumentos, summary="Listar e pesquisar temas")
def listar_temas(busca: str | None = None, min_obras: int | None = Query(default=None, ge=1),
                 pagina: int = Query(default=1, ge=1), limite: int = Query(default=10, ge=1, le=100),
                 db: Database = Depends(get_db)):
    return _listar_recurso(db, "temas", busca, min_obras, pagina, limite)


@router.get("/temas/{tema_id}", summary="Consultar tema por ID")
def consultar_tema(tema_id: str, db: Database = Depends(get_db)):
    return _detalhar_recurso(db, "temas", tema_id)