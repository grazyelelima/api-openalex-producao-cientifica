# Exemplos de consultas

Com a API ligada em `http://127.0.0.1:8000`, teste:

| Objetivo | URL |
|---|---|
| Verificar API e MongoDB | `/health` |
| Listar obras | `/obras` |
| Obras entre 2020 e 2025 | `/obras?ano_de=2020&ano_ate=2025` |
| Mais de 100 citações (`$gt`) | `/obras?citacoes_maior_que=100` |
| Menos de 50 citações (`$lt`) | `/obras?citacoes_menor_que=50` |
| Citações diferentes de 20 (`$ne`) | `/obras?citacoes_diferentes_de=20` |
| Vários tipos (`$in`) | `/obras?tipos=article,review` |
| Busca por texto (`$regex`) | `/obras?termo=machine%20learning` |
| Acesso aberto | `/obras?somente_acesso_aberto=true` |
| Obras sem DOI | `/obras?sem_doi=true` |
| Combinação de filtros (`$and`) | `/obras?ano_de=2020&citacoes_maior_que=100` |
| Busca em título ou DOI (`$or`) | `/obras?termo=machine` |
| Ordenar por citações | `/obras?ordenar_por=quantidade_citacoes&ordem=desc` |
| Paginação | `/obras?pagina=2&limite=10` |
| Pesquisar autores | `/autores?busca=smith` |
| Pesquisar instituições | `/instituicoes?busca=university` |
| Pesquisar fontes | `/fontes?busca=journal` |
| Pesquisar temas | `/temas?busca=artificial` |
| Resumo das coleções | `/estatisticas/resumo` |
| Obras por ano | `/estatisticas/obras-por-ano` |
| Obras por tema | `/estatisticas/obras-por-tema` |
| Autores mais publicados | `/estatisticas/autores-mais-publicados` |
| Obra e entidades relacionadas (`$lookup`) | `/relacionamentos/obras/W_ID_DA_OBRA` |

Substitua `W_ID_DA_OBRA` por um ID real retornado por `/obras`.

Operadores: `$gt`, `$gte`, `$lt`, `$lte`, `$ne`, `$in`, `$and`, `$or`, `$regex`. Ordenação com `sort()`, paginação com `skip()` e `limit()`. Agregações: `$match`, `$group`, `$sort`, `$project`, `$sum`, `$avg`, `$unwind` e `$lookup`.

As contagens estatísticas de autores, instituições, fontes e temas representam somente as obras presentes no CSV importado.