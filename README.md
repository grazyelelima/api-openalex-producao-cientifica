# Explorador de Produção Científica — OpenAlex


**Trabalho Prático 3 da disciplina QXD0099 — Desenvolvimento de Software para Persistência**  
Universidade Federal do Ceará — Campus Quixadá  
Professor: Francisco Victor da Silva Pinheiro


## Integrantes


- Ivna Leite
- Maria Grazyele
- Sâmia Feitosa


## Tema


**Explorador de Produção Científica**


O projeto consiste no desenvolvimento de uma API REST para consulta e exploração de publicações científicas, permitindo pesquisar obras acadêmicas e consultar informações relacionadas a autores, instituições, fontes de publicação e temas de pesquisa.


## Objetivo


Desenvolver uma aplicação que permita consultar e analisar informações sobre produção científica, utilizando dados abertos do OpenAlex e armazenamento em banco de dados MongoDB.


A API permite:


- Pesquisar publicações científicas por título e DOI.
- Filtrar publicações por ano, data, tipo, quantidade de citações e acesso aberto.
- Consultar autores, instituições, fontes e temas.
- Ordenar e paginar resultados.
- Gerar estatísticas sobre as publicações.
- Consultar relacionamentos entre diferentes coleções.
- Utilizar operadores e agregações disponibilizados pelo MongoDB.


A aplicação foi desenvolvida com foco em operações de consulta (GET). A importação inicial dos dados é realizada separadamente por um script Python.


## Fonte de dados


A base utilizada no projeto é a **OpenAlex**, uma plataforma aberta de informações sobre publicações e entidades acadêmicas.


Site: https://openalex.org/


Foram exportados registros da categoria Works (publicações científicas), utilizando os seguintes critérios:


- Termo pesquisado: Machine Learning.
- Período: 2020 a 2025.
- Tipo de publicação: Article.
- Formato: CSV.
- Quantidade: 100 publicações.


O arquivo utilizado é `dados/obras_openalex.csv`.


As informações disponíveis na exportação incluem títulos, autores, ano de publicação, DOI, quantidade de citações, instituições, fontes, temas e informações de acesso aberto.


## Tecnologias utilizadas


| Tecnologia | Utilização |
|---|---|
| Python | Linguagem de programação |
| FastAPI | Desenvolvimento da API REST |
| Uvicorn | Execução do servidor |
| MongoDB | Banco de dados NoSQL |
| PyMongo | Comunicação com MongoDB |
| Pydantic | Modelagem e validação dos dados |
| python-dotenv | Configuração de variáveis de ambiente |
| Git e GitHub | Versionamento e colaboração |


## Estrutura do projeto


```text
api-openalex-producao-cientifica/
│
├── app/
│   ├── __init__.py
│   ├── config.py
│   ├── database.py
│   ├── main.py
│   ├── schemas.py
│   │
│   └── routers/
│       ├── __init__.py
│       ├── obras.py
│       ├── recursos.py
│       ├── estatisticas.py
│       └── relacionamentos.py
│
├── scripts/
│   ├── __init__.py
│   ├── importar_dados.py
│   └── openalex_transformacao.py
│
├── dados/
│   ├── README.md
│   └── obras_openalex.csv
│
├── docs/
│   └── consultas.md
│
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```


## Entidades e coleções


O banco de dados utilizado é o `producao_cientifica`, composto por cinco coleções:


| Coleção | Descrição |
|---|---|
| obras | Publicações científicas, com seus títulos, anos, DOI e citações |
| autores | Pesquisadores identificados nas publicações |
| instituicoes | Universidades e organizações associadas às obras |
| fontes | Revistas e outras fontes de publicação |
| temas | Temas científicos associados às publicações |


Cada coleção possui atributos descritivos e estatísticos derivados da amostra importada.


## Relacionamentos


O projeto utiliza relacionamentos por referências entre documentos e também documentos incorporados (embedding).


| Relacionamento | Tipo |
|---|---|
| Obras e autores | N:N |
| Obras e instituições | N:N |
| Obras e temas | N:N |
| Obras e fonte principal | N:1 |


Também são armazenadas informações incorporadas nas obras, como autorias, instituições e temas, facilitando determinadas consultas.


**Observação:** a exportação apresenta listas de autores e instituições por publicação, mas não informa necessariamente qual instituição corresponde individualmente a cada autor. Portanto, o projeto não inventa essas associações.


## Instalação e configuração


### 1. Clonar o repositório


```powershell
git clone https://github.com/grazyelelima/api-openalex-producao-cientifica.git


cd api-openalex-producao-cientifica
```


### 2. Criar o ambiente virtual


```powershell
py -m venv .venv
```


Ativar:


```powershell
.\.venv\Scripts\Activate.ps1
```


### 3. Instalar as dependências


```powershell
pip install -r requirements.txt
```


### 4. Configurar o MongoDB


Instalar o MongoDB Community Server e verificar se o serviço está em execução:


```powershell
Get-Service MongoDB
```


Criar o arquivo `.env` a partir do modelo:


```powershell
Copy-Item .env.example .env
```


Configurações:


```env
MONGODB_URI=mongodb://127.0.0.1:27017
MONGODB_DB=producao_cientifica
```


### 5. Importar os dados


Colocar o arquivo CSV em `dados/obras_openalex.csv`.


Executar:


```powershell
python -m scripts.importar_dados
```


O script realiza a leitura, transformação e importação dos documentos para as cinco coleções MongoDB.


### 6. Executar a API


```powershell
uvicorn app.main:app --reload
```


Acessos locais:


- Página inicial: http://127.0.0.1:8000/
- Verificação do MongoDB: http://127.0.0.1:8000/health
- Documentação interativa: http://127.0.0.1:8000/docs


## Consultas disponíveis


A API disponibiliza endpoints GET para:


- Obras científicas.
- Autores.
- Instituições.
- Fontes de publicação.
- Temas científicos.
- Estatísticas e agregações.
- Relacionamentos entre coleções.


## Operadores MongoDB utilizados


O projeto demonstra operações de consulta e agregação, incluindo:


- `$gt`, `$gte`, `$lt`, `$lte`, `$ne`.
- `$in`, `$and`, `$or`, `$regex`.
- `$match`, `$group`, `$sort`, `$project`.
- `$sum`, `$avg`, `$round`, `$unwind`.
- `$lookup`.
- `find()`, `find_one()`, `count_documents()`.
- `sort()`, `skip()`, `limit()` e `aggregate()`.


## Repositório


https://github.com/grazyelelima/api-openalex-producao-cientifica

