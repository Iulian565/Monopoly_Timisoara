# Monopoly Timisoara Backend

Backend FastAPI pentru jocul Monopoly Timisoara.

## Ce contine

- autentificare: register, login, logout, me
- lobby si management jocuri
- jucatori intr-un joc
- tabla seed-uita cu zone din Timisoara
- proprietati, cumparare, upgrade si chirie
- roll dice, end turn, history si leaderboard
- websocket simplu pentru evenimente pe joc

## Pornire locala

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

API-ul porneste implicit la:

```text
http://127.0.0.1:8000
```

Documentatia interactiva este la:

```text
http://127.0.0.1:8000/docs
```

## Endpoint-uri principale

- `POST /api/auth/register`
- `POST /api/auth/login`
- `POST /api/auth/refresh-token`
- `GET /api/auth/verify`
- `GET /api/board`
- `GET /api/board/tiles`
- `POST /api/games`
- `GET /api/games/my-games`
- `POST /api/games/create`
- `GET /api/games/{game_id}`
- `GET /api/games/{game_id}/state`
- `POST /api/games/{game_id}/players`
- `POST /api/games/{game_id}/start`
- `POST /api/games/{game_id}/roll-dice`
- `POST /api/games/{game_id}/end-turn`
- `POST /api/games/{game_id}/buy`
- `POST /api/games/{game_id}/properties/{property_id}/buy`
- `PATCH /api/games/{game_id}/properties/{property_id}/build`
- `GET /api/games/{game_id}/leaderboard`

## Legare cu frontend-ul Next.js

Frontend-ul din arhiva `monopoly-timisoara-frontend.zip` foloseste `NEXT_PUBLIC_API_BASE_URL=/api`, gandit pentru nginx/reverse proxy. Pentru rulare locala fara proxy, seteaza in `.env` din frontend:

```text
NEXT_PUBLIC_API_BASE_URL=http://127.0.0.1:8000/api
NEXT_PUBLIC_WS_URL=ws://127.0.0.1:8000/api/ws
```

Backend-ul returneaza token-uri in formatul asteptat de frontend: `accessToken`, `refreshToken`, `username`, `userId`. Endpoint-ul `POST /api/games/create` creeaza un joc activ cu utilizatorul curent si `AlexBot`, ca pagina de joc sa aiba imediat 2 jucatori.

Daca exista deja un `monopoly.db` creat cu versiunea veche de seed, sterge-l inainte de pornire ca sa fie reincarcata tabla de 40 de pozitii compatibila cu frontend-ul.

## Migrations

Pentru baza de date locala, aplicatia creeaza tabelele automat la pornire. Daca vrei sa folosesti Alembic:

```bash
alembic revision --autogenerate -m "initial"
alembic upgrade head
```
