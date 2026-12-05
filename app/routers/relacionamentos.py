from fastapi import APIRouter, Depends, HTTPException
from pymongo.database import Database

from app.database import get_db
from app.schemas import serializar_documento

router = APIRouter(prefix="/relacionamentos", tags=["Relacionamentos ($lookup)"])


@router.get("/obras/{obra_id}", summary="Consultar uma obra junto às entidades relacionadas")
def detalhes_obra(obra_id: str, db: Database = Depends(get_db)):
    pipeline = [
        {"$match": {"_id": obra_id}},
        {"$lookup": {"from": "autores", "localField": "autores_ids", "foreignField": "_id", "as": "autores"}},
        {"$lookup": {"from": "instituicoes", "localField": "instituicoes_ids", "foreignField": "_id", "as": "instituicoes"}},
        {"$lookup": {"from": "fontes", "localField": "fonte_id", "foreignField": "_id", "as": "fonte"}},
        {"$lookup": {"from": "temas", "localField": "temas_ids", "foreignField": "_id", "as": "temas"}},
    ]
    resultado = next(iter(db.obras.aggregate(pipeline)), None)
    if resultado is None:
        raise HTTPException(status_code=404, detail="Obra não encontrada")
    return serializar_documento(resultado)


@router.get("/autores/{autor_id}/obras", summary="Consultar um autor e suas obras relacionadas")
def obras_do_autor(autor_id: str, db: Database = Depends(get_db)):
    pipeline = [
        {"$match": {"_id": autor_id}},
        {"$lookup": {"from": "obras", "localField": "obras_ids", "foreignField": "_id", "as": "obras"}},
        {"$project": {"_id": 1, "nome": 1, "openalex_id": 1,
                       "quantidade_obras_amostra": 1, "obras": 1}},
    ]
    resultado = next(iter(db.autores.aggregate(pipeline)), None)
    if resultado is None:
        raise HTTPException(status_code=404, detail="Autor não encontrado")
    return serializar_documento(resultado)