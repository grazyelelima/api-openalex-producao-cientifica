from fastapi import APIRouter, Depends, Query
from pymongo.database import Database

from app.database import get_db

router = APIRouter(prefix="/estatisticas", tags=["Estatísticas e agregações"])


@router.get("/resumo", summary="Contar documentos nas cinco coleções")
def resumo(db: Database = Depends(get_db)):
    nomes = ["obras", "autores", "instituicoes", "fontes", "temas"]
    return {nome: db[nome].count_documents({}) for nome in nomes}


@router.get("/obras-por-ano", summary="Agrupar obras por ano e calcular citações")
def obras_por_ano(db: Database = Depends(get_db)):
    pipeline = [
        {"$match": {"ano_publicacao": {"$ne": None}}},
        {"$group": {"_id": "$ano_publicacao", "quantidade_obras": {"$sum": 1},
                    "citacoes_total": {"$sum": "$quantidade_citacoes"},
                    "media_citacoes": {"$avg": "$quantidade_citacoes"}}},
        {"$sort": {"_id": 1}},
        {"$project": {"_id": 0, "ano": "$_id", "quantidade_obras": 1,
                       "citacoes_total": 1, "media_citacoes": {"$round": ["$media_citacoes", 2]}}},
    ]
    return list(db.obras.aggregate(pipeline))


@router.get("/acesso-aberto", summary="Contar obras por condição de acesso aberto")
def acesso_aberto(db: Database = Depends(get_db)):
    pipeline = [
        {"$group": {"_id": "$acesso_aberto", "quantidade_obras": {"$sum": 1},
                    "citacoes_total": {"$sum": "$quantidade_citacoes"},
                    "media_citacoes": {"$avg": "$quantidade_citacoes"}}},
        {"$sort": {"_id": -1}},
        {"$project": {"_id": 0, "acesso_aberto": "$_id", "quantidade_obras": 1,
                       "citacoes_total": 1, "media_citacoes": {"$round": ["$media_citacoes", 2]}}},
    ]
    return list(db.obras.aggregate(pipeline))


@router.get("/obras-por-tipo", summary="Agrupar obras por tipo")
def obras_por_tipo(db: Database = Depends(get_db)):
    pipeline = [
        {"$match": {"tipo": {"$type": "string", "$ne": ""}}},
        {"$group": {"_id": "$tipo", "quantidade": {"$sum": 1},
                    "citacoes_total": {"$sum": "$quantidade_citacoes"}}},
        {"$sort": {"quantidade": -1}},
        {"$project": {"_id": 0, "tipo": "$_id", "quantidade": 1, "citacoes_total": 1}},
    ]
    return list(db.obras.aggregate(pipeline))


@router.get("/obras-por-tema", summary="Contar obras por tema usando unwind e lookup")
def obras_por_tema(limite: int = Query(default=20, ge=1, le=100), db: Database = Depends(get_db)):
    pipeline = [
        {"$unwind": "$temas_embutidos"},
        {"$group": {"_id": "$temas_embutidos.tema_id", "quantidade_obras": {"$sum": 1}}},
        {"$sort": {"quantidade_obras": -1}},
        {"$limit": limite},
        {"$lookup": {"from": "temas", "localField": "_id", "foreignField": "_id", "as": "dados_tema"}},
        {"$unwind": {"path": "$dados_tema", "preserveNullAndEmptyArrays": True}},
        {"$project": {"_id": 0, "tema_id": "$_id", "tema": "$dados_tema.nome", "quantidade_obras": 1}},
    ]
    return list(db.obras.aggregate(pipeline))


@router.get("/autores-mais-publicados", summary="Autores com mais obras na amostra")
def autores_mais_publicados(limite: int = Query(default=10, ge=1, le=100), db: Database = Depends(get_db)):
    pipeline = [
        {"$sort": {"quantidade_obras_amostra": -1, "nome": 1}},
        {"$limit": limite},
        {"$project": {"_id": 0, "autor_id": "$_id", "nome": 1,
                       "quantidade_obras_amostra": 1, "citacoes_total_amostra": 1}},
    ]
    return list(db.autores.aggregate(pipeline))


@router.get("/obras-por-instituicao", summary="Instituições com mais obras associadas na amostra")
def obras_por_instituicao(limite: int = Query(default=10, ge=1, le=100), db: Database = Depends(get_db)):
    pipeline = [
        {"$sort": {"quantidade_obras_amostra": -1, "nome": 1}},
        {"$limit": limite},
        {"$project": {"_id": 0, "instituicao_id": "$_id", "nome": 1,
                       "quantidade_obras_amostra": 1, "anos_publicacao": 1}},
    ]
    return list(db.instituicoes.aggregate(pipeline))


@router.get("/fontes-mais-publicadas", summary="Fontes com mais obras na amostra")
def fontes_mais_publicadas(limite: int = Query(default=10, ge=1, le=100), db: Database = Depends(get_db)):
    pipeline = [
        {"$sort": {"quantidade_obras_amostra": -1, "nome": 1}},
        {"$limit": limite},
        {"$project": {"_id": 0, "fonte_id": "$_id", "nome": 1,
                       "quantidade_obras_amostra": 1, "citacoes_total_amostra": 1}},
    ]
    return list(db.fontes.aggregate(pipeline))