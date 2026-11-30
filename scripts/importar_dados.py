"""Importa CSV exportado manualmente do OpenAlex para o MongoDB."""

import argparse
import csv
import logging
from pathlib import Path
from typing import Any

from pymongo import ReplaceOne
from pymongo.database import Database

from app.database import criar_indices, get_db
from scripts.openalex_transformacao import COLUNAS_OBRIGATORIAS, transformar_linhas

logging.basicConfig(level=logging.INFO, format="%(levelname)s %(name)s: %(message)s")
logger = logging.getLogger("importar_openalex")
PASTA_PROJETO = Path(__file__).resolve().parents[1]
ARQUIVO_PADRAO = PASTA_PROJETO / "dados" / "obras_openalex.csv"


def ler_csv(caminho: Path, limite: int = 0) -> list[dict[str, Any]]:
    if not caminho.is_file():
        raise FileNotFoundError(f"CSV não encontrado: {caminho}")
    with caminho.open("r", encoding="utf-8-sig", newline="") as arquivo:
        leitor = csv.DictReader(arquivo)
        colunas = set(leitor.fieldnames or [])
        faltando = COLUNAS_OBRIGATORIAS - colunas
        if faltando:
            raise ValueError("Colunas ausentes no CSV: " + ", ".join(sorted(faltando)))
        linhas = []
        for linha in leitor:
            linhas.append(linha)
            if limite and len(linhas) >= limite:
                break
    return linhas


def salvar_documentos(db: Database, documentos: dict[str, list[dict[str, Any]]]) -> None:
    """Insere ou substitui documentos pelo _id, sem duplicar ao reimportar."""
    for nome_colecao, itens in documentos.items():
        if not itens:
            logger.warning("Coleção %s sem documentos nesta importação.", nome_colecao)
            continue
        operacoes = [ReplaceOne({"_id": item["_id"]}, item, upsert=True) for item in itens]
        resultado = db[nome_colecao].bulk_write(operacoes, ordered=False)
        logger.info(
            "%s: %d documentos processados (%d inseridos, %d modificados).",
            nome_colecao, len(itens), resultado.upserted_count, resultado.modified_count,
        )


def main() -> None:
    parser = argparse.ArgumentParser(description="Importar CSV do OpenAlex para MongoDB")
    parser.add_argument("--arquivo", type=Path, default=ARQUIVO_PADRAO)
    parser.add_argument("--limite", type=int, default=0, help="0 importa todas as linhas")
    args = parser.parse_args()
    if args.limite < 0:
        parser.error("--limite deve ser zero ou positivo")
    linhas = ler_csv(args.arquivo, args.limite)
    if not linhas:
        raise SystemExit("O CSV não possui linhas para importar.")
    documentos = transformar_linhas(linhas)
    db = get_db()
    db.client.admin.command("ping")
    salvar_documentos(db, documentos)
    criar_indices(db)
    print("\nImportação finalizada.")
    for nome, itens in documentos.items():
        print(f"- {nome}: {len(itens)} documentos preparados")
    print("Índices MongoDB criados.")


if __name__ == "__main__":
    main()