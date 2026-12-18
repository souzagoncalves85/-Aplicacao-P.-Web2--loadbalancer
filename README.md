# Censo Agrícola — Load Balancer com Nginx

Aplicação React compilada e servida por cinco nós Nginx, com outro Nginx na
frente distribuindo as requisições em Round Robin. A API Flask e o PostgreSQL
continuam separados; as requisições `/api/*` passam pelo balanceador até a API.

## Estrutura relevante

```text
build/                 Aplicação React compilada (gerada pelo Vite)
nginx.conf             Configuração principal do Nginx balanceador
default.conf           Upstream de cinco nós e roteamento do balanceador
frontend/node.conf     Configuração dos servidores que hospedam o React
```

O diretório `build/` é gerado a partir do código em `frontend/src`. Os arquivos
de configuração do balanceador são montados do host como volumes somente
leitura nos caminhos `/etc/nginx/nginx.conf` e
`/etc/nginx/conf.d/default.conf`.

## Executar com Docker

Execute os comandos a partir da raiz do repositório. O Docker Compose é usado
para iniciar o PostgreSQL; os demais containers são criados com comandos
`docker` básicos.

### 1. Iniciar o banco e a API

```sh
docker compose up -d --wait db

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

### 2. Compilar o React

```sh
npm --prefix frontend ci
npm --prefix frontend run build
```

O Vite grava o resultado no diretório `build/` na raiz do projeto.

### 3. Iniciar os cinco nós da aplicação

Todos os nós compartilham o mesmo build somente leitura e a configuração que
serve a aplicação React:

```sh
docker run -d --name frontend-1 --network censo-network \
  -v "$PWD/build:/usr/share/nginx/html:ro" \
  -v "$PWD/frontend/node.conf:/etc/nginx/conf.d/default.conf:ro" \
  nginx:alpine

docker run -d --name frontend-2 --network censo-network \
  -v "$PWD/build:/usr/share/nginx/html:ro" \
  -v "$PWD/frontend/node.conf:/etc/nginx/conf.d/default.conf:ro" \
  nginx:alpine

docker run -d --name frontend-3 --network censo-network \
  -v "$PWD/build:/usr/share/nginx/html:ro" \
  -v "$PWD/frontend/node.conf:/etc/nginx/conf.d/default.conf:ro" \
  nginx:alpine

docker run -d --name frontend-4 --network censo-network \
  -v "$PWD/build:/usr/share/nginx/html:ro" \
  -v "$PWD/frontend/node.conf:/etc/nginx/conf.d/default.conf:ro" \
  nginx:alpine

docker run -d --name frontend-5 --network censo-network \
  -v "$PWD/build:/usr/share/nginx/html:ro" \
  -v "$PWD/frontend/node.conf:/etc/nginx/conf.d/default.conf:ro" \
  nginx:alpine
```

### 4. Iniciar o balanceador

```sh
docker run -d --name censo-lb --network censo-network -p 8080:80 \
  -v "$PWD/nginx.conf:/etc/nginx/nginx.conf:ro" \
  -v "$PWD/default.conf:/etc/nginx/conf.d/default.conf:ro" \
  nginx:alpine
```

Acesse a aplicação em <http://localhost:8080>. O endpoint da API fica em
<http://localhost:8080/api/users>.

## Verificação

Consulte os containers e faça várias requisições:

```sh
docker ps
curl -i http://localhost:8080/
curl -i http://localhost:8080/api/users

for i in 1 2 3 4 5 6 7 8 9 10; do
  curl -sS -o /dev/null http://localhost:8080/
done
```

O Nginx usa Round Robin por padrão quando os servidores são listados em um
bloco `upstream` sem outro método de balanceamento. Confira o endereço do nó
selecionado e o IP recebido pelo balanceador nos logs:

```sh
docker logs censo-lb
docker logs frontend-1
docker logs frontend-2
docker logs frontend-3
docker logs frontend-4
docker logs frontend-5
```

O balanceador encaminha `X-Real-IP` e `X-Forwarded-For` para os nós e para a
API. O IP registrado é o endereço que o Nginx observa na conexão; se houver
outro proxy ou NAT antes dele, o endereço pode ser o desse intermediário.

## Configurações

- `nginx.conf`: configuração principal, logs e inclusão dos arquivos de
  servidor.
- `default.conf`: cinco nós no upstream, distribuição Round Robin e proxy da
  API.
- `frontend/node.conf`: servidor estático com fallback para `index.html`, para
  suportar rotas do React.

Após alterar qualquer configuração montada, recrie o container do balanceador
ou reinicie-o para que o Nginx carregue os arquivos atualizados. Após alterar
o React, gere o build novamente; os nós compartilham o diretório `build/`
montado do host.

## Encerrar

```sh
docker rm -f censo-lb frontend-1 frontend-2 frontend-3 frontend-4 frontend-5 backend
docker compose down
```

Os dados do PostgreSQL permanecem no volume `postgres_data`. Use
`docker compose down -v` somente se também quiser apagá-los.
