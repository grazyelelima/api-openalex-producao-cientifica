"""Conexão com MongoDB e criação dos índices usados nas consultas."""

from functools import lru_cache
from pymongo import ASCENDING, DESCENDING, MongoClient
from pymongo.database import Database

from app.config import mongo_db_name, mongo_uri


@lru_cache(maxsize=1)
def get_client() -> MongoClient:
    return MongoClient(mongo_uri(), serverSelectionTimeoutMS=5000)


def get_db() -> Database:
    return get_client()[mongo_db_name()]


def criar_indices(db: Database) -> None:
    indices = {
        "obras": [
            [("ano_publicacao", ASCENDING)], [("quantidade_citacoes", DESCENDING)],
            [("tipo", ASCENDING)], [("acesso_aberto", ASCENDING)],
            [("autores_ids", ASCENDING)], [("instituicoes_ids", ASCENDING)],
            [("fonte_id", ASCENDING)], [("temas_ids", ASCENDING)],
            [("data_publicacao", ASCENDING)],
        ],
        "autores": [[("nome", ASCENDING)], [("quantidade_obras_amostra", DESCENDING)]],
        "instituicoes": [[("nome", ASCENDING)], [("quantidade_obras_amostra", DESCENDING)]],
        "fontes": [[("nome", ASCENDING)], [("quantidade_obras_amostra", DESCENDING)]],
        "temas": [[("nome", ASCENDING)], [("quantidade_obras_amostra", DESCENDING)]],
    }
    for nome_colecao, lista_indices in indices.items():
        for indice in lista_indices:
            db[nome_colecao].create_index(indice)