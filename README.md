# MAC BOT
The BACKEND of MAC BOT written in FASTAPI.

Signup and login work over GraphQL. The chat feature is not built yet.

## Setup
You need Python 3.11 and a running Postgres server.

```bash
python3.11 -m venv venv
source venv/bin/activate
pip install -r chateuler/requirements.txt
createdb chateuler
cp .env.example .env   # then fill in DB_CONFIG and SECRET_KEY
cd chateuler
python main.py
```

The `users` table is created on startup. Open http://localhost:8080/graphql to try it:

```graphql
mutation { createUser(username: "ada", password: "secret") { userId username } }
mutation { login(username: "ada", password: "secret") }
```

`login` returns a token that lasts 30 minutes. Send it as an `Authorization: Bearer <token>` header to read your own account:

```graphql
{ currentUser { userId username } }
```

## Tests
Use a separate database, because the tests add users to it.

```bash
pip install -r requirements-dev.txt
createdb chateuler_test
TEST_DB_CONFIG=postgresql+asyncpg://USER:PASSWORD@localhost:5432/chateuler_test pytest
```
