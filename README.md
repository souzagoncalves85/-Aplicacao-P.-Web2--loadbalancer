# React + Flask SOLID Architecture

Frontend: ReactJS
Backend: Flask (Clean Architecture + SOLID)
Database: PostgreSQL

Tema: Censo Agrícola

## Executar com Docker

O Compose é usado somente para iniciar o PostgreSQL. As imagens e os containers
do backend e frontend são construídos e iniciados separadamente, mas conectados
à rede Docker `censo-network`.

Na raiz do projeto, inicie e aguarde o banco:

```sh
docker compose up -d --wait db
```

Construa e execute a API:

```sh
docker build -t censo-backend ./backend
docker run -d --name backend --network censo-network \
  -e DB_USER=user \
  -e DB_PASSWORD=password \
  -e DB_HOST=censo-db \
  -e DB_PORT=5432 \
  -e DB_NAME=app_db \
  -p 5000:5000 \
  censo-backend
```

Construa e execute o frontend:

```sh
docker build -t censo-frontend ./frontend
docker run -d --name frontend --network censo-network -p 8080:80 censo-frontend
```

Acesse `http://localhost:8080`. O frontend encaminha as chamadas `/api/*` para
a API no container `backend`; o endpoint de usuários está disponível em
`http://localhost:8080/api/users` (ou diretamente em `http://localhost:5000/users`).
Para consultar o estado do banco, use `docker compose ps`.

Para remover os containers da aplicação, use `docker rm -f frontend backend`.
Para parar o banco, use `docker compose down`. Os dados permanecem no volume
`postgres_data`; use `docker compose down -v` somente se também quiser apagá-los.
