# Como rodar o projeto

Guia passo a passo para rodar a Central de Ofertas no seu computador.

## 1. O que instalar antes

| Programa | Versão | Para quê | Como conferir |
|---|---|---|---|
| Git | qualquer recente | baixar e versionar o código | `git --version` |
| Python | 3.11 ou mais novo | backend | `python --version` (ou `python3 --version`) |
| Node.js | 22 ou mais novo | frontend | `node --version` |

> No Windows, os comandos com `source` mudam. Veja as observações em cada passo.

## 2. Baixar o código

```bash
git clone https://github.com/ErickBomfim3/central-de-ofertas.git
cd central-de-ofertas
```

Se você já tem o projeto, só atualize: `git checkout main` e depois `git pull`.

## 3. Criar o arquivo `.env`

```bash
cp .env.example .env
```

No Windows (PowerShell): `copy .env.example .env`.

O `.env` guarda as configurações e senhas do **seu** computador e nunca vai para o GitHub.
Por enquanto pode deixar como está: os valores vazios são aceitos.

## 4. Backend (Python)

Todos os comandos abaixo são dentro da pasta `backend`:

```bash
cd backend
```

**4.1. Criar o ambiente virtual** (só na primeira vez):

```bash
python -m venv .venv
```

O ambiente virtual é uma pasta (`.venv`) onde ficam as bibliotecas só deste projeto.

**4.2. Ativar o ambiente virtual** (toda vez que abrir um terminal novo):

```bash
source .venv/bin/activate        # Linux e macOS
.venv\Scripts\activate           # Windows
```

Quando estiver ativo, aparece `(.venv)` no começo da linha do terminal.

**4.3. Instalar as dependências** (na primeira vez e sempre que o `requirements.txt` mudar):

```bash
pip install -r requirements.txt
```

**4.4. Rodar os testes:**

```bash
pytest
```

O esperado é que todos passem (algo como `27 passed`). Se algum teste falhar, o pytest mostra qual e por quê.

**4.5. Subir o servidor:**

```bash
uvicorn app.main:app --reload
```

Abra no navegador:

- http://127.0.0.1:8000/health → deve mostrar `{"status":"ok"}`
- http://127.0.0.1:8000/docs → documentação automática da API

Para parar o servidor: `Ctrl + C` no terminal.

O banco de dados SQLite é criado sozinho em `backend/central_de_ofertas.db` quando for usado.

**4.6. Criar a senha do painel** (só na primeira vez, ou para trocar a senha):

O painel é protegido por senha. O `.env` guarda só o *hash* da senha (uma "impressão digital" que não
dá para reverter), nunca a senha em si. Com o ambiente virtual ativo, dentro de `backend/`:

```bash
python -m scripts.gerar_hash_senha
```

Digite a senha duas vezes (ela não aparece na tela; mínimo de 12 caracteres). O script imprime uma linha
`ADMIN_PASSWORD_HASH='...'`. Copie a linha inteira, com as aspas simples, para o seu `.env`.

Gere também a chave secreta da sessão e coloque no `.env` como `SESSION_SECRET=...`:

```bash
python -c "import secrets; print(secrets.token_urlsafe(32))"
```

Sem o `ADMIN_PASSWORD_HASH`, ninguém consegue entrar no painel (nem com a senha certa). Sem o
`SESSION_SECRET`, o login funciona, mas você é deslogado sempre que o servidor reinicia.

**4.7. Testar o login pela documentação da API:**

Com o servidor rodando, abra http://127.0.0.1:8000/docs e use as rotas do grupo **login**:

1. `GET /api/auth/me` → `{"logado": false}`.
2. `POST /api/auth/login` com `{"senha": "sua senha"}` → `{"logado": true}`. O navegador guarda o cookie
   `sessao_painel`.
3. `GET /api/auth/me` de novo → `{"logado": true}`.
4. `POST /api/auth/logout` → `{"logado": false}`.

Errar a senha 5 vezes em 15 minutos bloqueia o login por um tempo (resposta 429). Reiniciar o servidor zera
a contagem.

## 5. Frontend (React)

Abra **outro terminal** (o backend pode continuar rodando no primeiro) e vá para a pasta `frontend`:

```bash
cd frontend
npm install        # na primeira vez e sempre que o package.json mudar
npm run dev
```

Abra http://localhost:5173. Deve aparecer o título "Dashboard" e a frase "Página em construção".
Cada página tem seu endereço: experimente http://localhost:5173/pendentes ou http://localhost:5173/configuracoes.

Outros comandos úteis:

```bash
npm run build      # confere se o TypeScript compila e gera a versão final
npm run lint       # procura problemas comuns no código
```

## 6. Problemas comuns

| Problema | Causa provável | O que fazer |
|---|---|---|
| `python: command not found` | Python não instalado ou com outro nome | Tente `python3`, ou instale o Python |
| `No module named 'fastapi'` | Ambiente virtual não ativado ou dependências não instaladas | Rode o passo 4.2 e depois o 4.3 |
| `No module named 'app'` | Comando rodado fora da pasta `backend` | Entre em `backend/` antes |
| `address already in use` | Já tem um servidor rodando nessa porta | Feche o outro terminal ou use `--port 8001` |
| `npm: command not found` | Node.js não instalado | Instale o Node.js 22+ |
| Erro de versão no `npm run dev` | Node.js antigo | Atualize para o Node.js 22+ |
