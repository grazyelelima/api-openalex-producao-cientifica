"""Aplicação principal. Execute com: uvicorn app.main:app --reload"""

import logging
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from pymongo.errors import PyMongoError

from app.database import get_client
from app.routers import estatisticas, obras, recursos, relacionamentos

logging.basicConfig(level=logging.INFO, format="%(levelname)s %(name)s: %(message)s")
logger = logging.getLogger("api_openalex")

app = FastAPI(
    title="API de Produção Científica — OpenAlex",
    version="1.0.0",
    description="API de consultas sobre uma amostra de obras científicas do OpenAlex, persistida no MongoDB.",
)

app.include_router(obras.router)
app.include_router(recursos.router)
app.include_router(estatisticas.router)
app.include_router(relacionamentos.router)


@app.exception_handler(PyMongoError)
async def tratar_erro_mongodb(request: Request, exc: PyMongoError):
    logger.exception("Falha no MongoDB em %s %s", request.method, request.url.path)
    return JSONResponse(
        status_code=503,
        content={"detail": "MongoDB indisponível. Confira se o serviço está ligado e se o .env está correto."},
    )


@app.get("/", tags=["Sistema"])
def inicio():
    return {
        "mensagem": "API de Produção Científica — OpenAlex",
        "versao": app.version,
        "documentacao": "/docs",
        "fonte_dados": "https://openalex.org/",
        "banco": "producao_cientifica",
        "colecoes": ["obras", "autores", "instituicoes", "fontes", "temas"],
        "modo": "somente consultas GET",
    }


@app.get("/health", tags=["Sistema"])
def health():
    get_client().admin.command("ping")
    return {"status": "ok", "mongodb": "conectado"}