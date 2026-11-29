"""Funções simples de serialização das respostas da API."""

from datetime import date, datetime
from typing import Any
from pydantic import BaseModel

try:
    from bson import ObjectId
except ImportError:
    ObjectId = ()  


def serializar_documento(documento: Any) -> Any:
    if isinstance(documento, list):
        return [serializar_documento(item) for item in documento]
    if isinstance(documento, dict):
        resultado = {}
        for chave, valor in documento.items():
            nome = "id" if chave == "_id" else chave
            resultado[nome] = serializar_documento(valor)
        return resultado
    if isinstance(documento, (datetime, date)):
        return documento.isoformat()
    if ObjectId and isinstance(documento, ObjectId):
        return str(documento)
    return documento


class PaginaDocumentos(BaseModel):
    total: int
    pagina: int
    limite: int
    total_paginas: int
    dados: list[dict[str, Any]]
    filtros_aplicados: dict[str, Any] | None = None