# Monopoly Timisoara

## Descriere

Monopoly Timisoara este o adaptare web a jocului Monopoly, construita in jurul unor zone si repere cunoscute din Timisoara. Proiectul transforma orasul intr-o tabla de joc interactiva, unde jucatorii pot cumpara proprietati, pot plati chirii, pot primi evenimente locale si pot concura pana ramane un castigator.

Aplicatia permite atat partide rapide cu boti, cat si partide multiplayer reale intre jucatori.

## Scopul proiectului

Scopul proiectului este realizarea unui joc web functional, inspirat din Monopoly, in care logica principala a jocului este gestionata automat:

- crearea unei sesiuni de joc
- intrarea jucatorilor in lobby
- pornirea jocului
- gestionarea turelor
- aruncarea zarurilor
- mutarea pionilor pe tabla
- cumpararea proprietatilor
- plata chiriei
- aplicarea taxelor si evenimentelor
- finalizarea jocului

## Tema locala

Jocul foloseste zone si repere din Timisoara pentru a inlocui casutele clasice din Monopoly.

Exemple de zone folosite:

- Cetate
- Iosefin
- Fabric
- Elisabetin
- Mehala
- Complex
- Centru
- Giroc
- Parcul Rozelor
- Canalul Bega
- Freidorf
- Piata Libertatii
- Catedrala Sf. 3 Ierarhi
- Bastionul Theresia

Aceasta tema locala face ca jocul sa fie mai apropiat de oras si mai usor de recunoscut pentru jucatori.

## Moduri de joc

### Joc cu boti

Jucatorul poate porni rapid o partida impotriva unui bot. Botul isi joaca automat tura, arunca zarurile, se muta pe tabla si poate interactiona cu proprietatile sau taxele.

Acest mod permite testarea rapida a jocului fara sa fie nevoie de alti jucatori reali.

### Multiplayer

Jucatorii pot crea un lobby multiplayer si pot intra in joc folosind un cod de sesiune.

Fiecare joc are un cod de forma:

```text
TM-0001
```

Un jucator creeaza jocul, iar ceilalti pot intra folosind codul primit.

## Reguli principale

- Jocul incepe cu 2-6 jucatori.
- Fiecare jucator primeste 1500 de bani.
- La fiecare tura, jucatorul arunca doua zaruri.
- Jucatorul avanseaza pe tabla cu suma obtinuta.
- Daca trece peste Start, primeste 200 de bani.
- Daca ajunge pe o proprietate libera, o poate cumpara.
- Daca ajunge pe o proprietate detinuta de alt jucator, plateste chirie.
- Daca detine toate proprietatile dintr-o categorie, chiria se dubleaza.
- Pe o proprietate se pot construi maximum 3 upgrade-uri.
- Daca un jucator nu mai poate plati, este eliminat.
- Castiga ultimul jucator ramas sau cel cu cea mai mare avere dupa 25 de runde.

## Casute speciale

### Parcul Rozelor

Inlocuieste ideea clasica de Chance. Cand un jucator ajunge aici, primeste un eveniment local.

Exemple de evenimente:

- Festival: jucatorul primeste bani
- Lucrari publice: jucatorul plateste taxa
- Bonus turistic: jucatorul trage inca doua carti
- Bicicleta libera: urmatoarea aruncare valoreaza dublu

### Canalul Bega

Este o casuta de tip transport. Cand jucatorul ajunge aici, poate arunca zarurile din nou.

### Freidorf

Este o zona cu taxa. Jucatorul plateste bani catre banca.

### Piata Libertatii

Este o casuta de taxa locala.

### Catedrala Sf. 3 Ierarhi

Este o casuta speciala. Jucatorul este trimis inapoi pe tabla.

### Bastionul Theresia

Este o casuta de stat o tura. Jucatorul pierde urmatoarea tura.

## Tabla de joc

Tabla are 40 de casute, asezate in format clasic de Monopoly. Fiecare casuta poate avea unul dintre urmatoarele roluri:

- Start
- proprietate
- taxa
- eveniment local
- transport
- casuta speciala
- stat o tura

Proprietatile cumparate afiseaza numele proprietarului si casute verzi pentru upgrade-uri.

## Interfata jocului

Interfata este impartita in doua zone principale:

### Tabla

Tabla afiseaza:

- casutele jocului
- pionii jucatorilor
- proprietatile cumparate
- upgrade-urile
- pozitia curenta a fiecarui jucator

### Panoul de joc

Panoul din dreapta afiseaza:

- jucatorul care este la rand
- banii fiecarui jucator
- zarurile
- actiunea disponibila
- casuta pe care se afla jucatorul
- mesajul ultimei actiuni

Cand un jucator pica pe o casuta, actiunea potrivita apare automat in panoul din dreapta.

## Elemente implementate

- autentificare utilizatori
- lobby de jocuri
- intrare in joc pe baza de cod
- inchidere sesiuni de joc
- joc cu boti
- multiplayer
- tabla completa cu 40 de casute
- zaruri animate
- pioni colorati
- proprietati cumparabile
- afisarea proprietarului pe tabla
- upgrade-uri pentru proprietati
- chirii
- taxe
- evenimente locale
- casuta de stat o tura
- final de joc
- istoric de mutari
- sincronizare intre jucatori

## Flux de utilizare

1. Jucatorul isi creeaza cont sau se autentifica.
2. Alege intre partida cu boti sau lobby multiplayer.
3. Daca alege multiplayer, trimite codul jocului celorlalti jucatori.
4. Jucatorii intra in lobby pe baza codului.
5. Jocul porneste cand sunt minimum 2 jucatori.
6. Fiecare jucator arunca zarurile cand ii vine randul.
7. Jocul aplica automat efectul casutei.
8. Jucatorul cumpara proprietati sau plateste chirii/taxe.
9. Tura este predata urmatorului jucator.
10. Jocul continua pana la castigator.

## Concluzie

Monopoly Timisoara este un joc web interactiv care combina regulile clasice de Monopoly cu o tema locala inspirata din orasul Timisoara. Proiectul include logica de joc, multiplayer, boti, tabla personalizata, evenimente locale si o interfata moderna pentru o experienta cat mai apropiata de un joc complet.

## Partea tehnica

### Tehnologii folosite

Frontend:

- Next.js
- React
- Tailwind CSS
- Axios
- WebSocket pentru sincronizarea jocului

Backend:

- FastAPI
- SQLAlchemy
- SQLite
- Uvicorn
- JWT pentru autentificare
- Passlib si bcrypt pentru parole

### Structura proiectului

```text
Monopoly-Timisoara/
├── backend/
│   ├── app/
│   │   ├── api/          rutele API
│   │   ├── core/         configurari si securitate
│   │   ├── db/           conexiunea la baza de date si seed-ul tablei
│   │   ├── models/       modelele bazei de date
│   │   ├── repositories/ acces la date
│   │   ├── schemas/      scheme pentru request si response
│   │   ├── services/     logica jocului
│   │   └── ws/           conexiuni WebSocket
│   ├── requirements.txt
│   └── monopoly.db
├── frontend/
│   ├── app/              paginile aplicatiei
│   ├── context/          starea globala pentru autentificare si joc
│   ├── data/             date pentru tabla de joc
│   ├── services/         comunicarea cu API-ul
│   └── package.json
├── Prezentarea-1/
└── README.md
```

### Instalare si rulare

1. Backend

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

2. Frontend

```bash
cd frontend
npm install
npm run dev
```

Aplicatia frontend ruleaza local pe:

```text
http://localhost:3000
```

Backend-ul ruleaza local pe:

```text
http://127.0.0.1:8000
```

### Variabile de mediu

Backend-ul foloseste fisierul `backend/.env`, iar frontend-ul foloseste fisierul `frontend/.env`.

Exemplu pentru frontend:

```env
NEXT_PUBLIC_API_BASE_URL=/api
NEXT_PUBLIC_WS_URL=ws://127.0.0.1:8000/api/ws
BACKEND_URL=http://127.0.0.1:8000
```

Exemplu pentru backend:

```env
DATABASE_URL=sqlite:///./monopoly.db
SECRET_KEY=change-me-in-production
START_MONEY=1500
START_BONUS=200
MIN_PLAYERS=2
MAX_PLAYERS=6
MAX_ROUNDS=25
```

## API-uri disponibile

API-ul ruleaza cu prefixul:

```text
/api
```

### Autentificare

| Metoda | Ruta | Descriere |
|---|---|---|
| POST | `/auth/register` | Inregistrare utilizator nou |
| POST | `/auth/login` | Autentificare utilizator |
| POST | `/auth/logout` | Delogare utilizator |
| POST | `/auth/refresh-token` | Reimprospatare token |
| GET | `/auth/me` | Datele utilizatorului curent |
| GET | `/auth/verify` | Verificare sesiune/token |

### Utilizatori

| Metoda | Ruta | Descriere |
|---|---|---|
| GET | `/users/{id}` | Datele unui utilizator |

### Jocuri si lobby

| Metoda | Ruta | Descriere |
|---|---|---|
| GET | `/games` | Listeaza jocurile |
| POST | `/games` | Creeaza joc nou/lobby |
| POST | `/games/create` | Creeaza partida rapida, inclusiv cu bot |
| GET | `/games/my-games` | Jocurile disponibile pentru utilizator |
| POST | `/games/join-by-code` | Intrare in joc pe baza de cod |
| GET | `/games/{gameId}` | Detalii joc |
| PATCH | `/games/{gameId}` | Actualizare setari joc |
| DELETE | `/games/{gameId}` | Stergere/inchidere joc |
| POST | `/games/{gameId}/join` | Alaturare la lobby |
| POST | `/games/{gameId}/leave` | Parasire joc |
| POST | `/games/{gameId}/start` | Pornire joc |
| GET | `/games/{gameId}/state` | Starea completa pentru frontend |
| GET | `/games/{gameId}/turn` | Tura curenta |
| GET | `/games/{gameId}/leaderboard` | Clasament joc |
| GET | `/games/{gameId}/settings` | Setarile aplicate jocului |
| PATCH | `/games/{gameId}/settings` | Actualizare setari inainte de start |
| PATCH | `/games/{gameId}/state` | Actualizare stare joc pentru demo |
| POST | `/games/demo/reset` | Reseteaza si creeaza joc demo |
| GET | `/games/demo/data` | Date demo din baza de date |

### Jucatori

| Metoda | Ruta | Descriere |
|---|---|---|
| POST | `/games/{gameId}/players` | Adauga jucator in joc |
| GET | `/games/{gameId}/players` | Lista jucatorilor din joc |
| GET | `/games/{gameId}/players/{playerId}` | Detalii jucator |
| GET | `/games/{gameId}/players/{playerId}/properties` | Proprietatile jucatorului |
| GET | `/games/{gameId}/players/{playerId}/balance` | Balanta jucatorului |
| PATCH | `/games/{gameId}/players/{playerId}/status` | Actualizare status jucator |
| PATCH | `/games/{gameId}/players/{playerId}` | Actualizare nume, bani, pozitie sau status |
| DELETE | `/games/{gameId}/players/{playerId}` | Elimina jucator din lobby |

### Tabla si proprietati

| Metoda | Ruta | Descriere |
|---|---|---|
| GET | `/board` | Configuratia tablei |
| GET | `/board/tiles` | Cele 40 de casute |
| GET | `/properties` | Lista proprietatilor globale |
| GET | `/properties/{propertyId}` | Detalii proprietate |
| POST | `/games/{gameId}/buy` | Cumpara proprietatea curenta |
| POST | `/games/{gameId}/buy-property` | Cumpara proprietate dupa pozitia de pe tabla |
| POST | `/games/{gameId}/properties/{propertyId}/buy` | Cumpara proprietate dupa ID |
| POST | `/games/{gameId}/properties/{propertyId}/upgrade` | Construieste upgrade |
| PATCH | `/games/{gameId}/properties/{propertyId}/build` | Construieste upgrade |
| POST | `/games/{gameId}/properties/{propertyId}/mortgage` | Ipotecare proprietate |
| GET | `/games/{gameId}/properties/{propertyId}/rent` | Calculeaza chiria |
| POST | `/games/{gameId}/properties/{propertyId}/pay-rent` | Plateste chirie |
| GET | `/games/{gameId}/owned-properties` | Proprietatile detinute in joc |
| POST | `/games/{gameId}/properties/{propertyId}/purchase` | Cumpara proprietate pentru un jucator indicat |
| POST | `/games/{gameId}/properties/{propertyId}/transfer` | Transfera proprietate intre doi jucatori |
| PATCH | `/games/{gameId}/properties/{propertyId}` | Actualizeaza owner, ipoteca sau nivel |
| DELETE | `/games/{gameId}/properties/{propertyId}` | Elibereaza proprietatea |

### Setari joc

| Metoda | Ruta | Descriere |
|---|---|---|
| GET | `/game-settings/defaults` | Valorile default pentru ecranul de configurare |
| GET | `/game-settings/games/{gameId}` | Setarile unui joc existent |

### Ture si mutari

| Metoda | Ruta | Descriere |
|---|---|---|
| POST | `/games/{gameId}/roll-dice` | Arunca zarurile |
| POST | `/games/{gameId}/roll` | Alias pentru aruncarea zarurilor |
| POST | `/games/{gameId}/move` | Muta jucatorul manual/fortat |
| POST | `/games/{gameId}/end-turn` | Finalizeaza tura |
| GET | `/games/{gameId}/moves/history` | Istoricul mutarilor |

### Plati

| Metoda | Ruta | Descriere |
|---|---|---|
| POST | `/games/{gameId}/payments/transfer` | Transfer intre jucatori |
| POST | `/games/{gameId}/payments/bank` | Plata catre banca |
| POST | `/games/{gameId}/payments/reward` | Recompensa de la banca |
| GET | `/games/{gameId}/payments/history` | Istoricul platilor |

### Carti si evenimente locale

| Metoda | Ruta | Descriere |
|---|---|---|
| GET | `/cards/chance` | Lista cartilor de eveniment local |
| GET | `/cards/community` | Lista cartilor community |
| POST | `/games/{gameId}/cards/draw` | Trage o carte de eveniment |
| POST | `/games/{gameId}/cards/{cardId}/apply` | Aplica efectul unei carti |
| GET | `/games/{gameId}/cards/history` | Istoricul cartilor trase |

### Stat o tura / Bastionul Theresia

| Metoda | Ruta | Descriere |
|---|---|---|
| POST | `/games/{gameId}/jail/send` | Trimite jucatorul pe casuta de stat o tura |
| POST | `/games/{gameId}/jail/pay` | Plateste pentru anularea statului pe loc |
| POST | `/games/{gameId}/jail/roll` | Incearca iesirea prin dublu la zar |

### Trade-uri

| Metoda | Ruta | Descriere |
|---|---|---|
| POST | `/games/{gameId}/trades` | Creeaza oferta de trade |
| POST | `/games/{gameId}/trades/{tradeId}/accept` | Accepta oferta |
| DELETE | `/games/{gameId}/trades/{tradeId}` | Respinge sau sterge oferta |

### WebSocket

| Ruta | Descriere |
|---|---|
| `ws://127.0.0.1:8000/api/ws/games/{gameId}` | Sincronizare live a jocului |

## Demo pentru prezentare

Pornire aplicatie:

```bash
./linux_backend
./linux_frontend
```

Backend-ul porneste pe `http://127.0.0.1:8000`, iar frontend-ul pe `http://localhost:3000`.

Scenariu automat cu transfer de proprietate:

```bash
python3 scripts/demo_scenario.py
```

Daca backend-ul ruleaza pe alt URL:

```bash
python3 scripts/demo_scenario.py http://127.0.0.1:8000/api
```

Colectia Postman pentru rulare cap-coada este in:

```text
postman/monopoly-timisoara-demo.postman_collection.json
```

In browser, intra in dashboard, completeaza zona `Configurare joc`, porneste o partida si deschide DevTools -> Network. Pentru demo rapid in joc exista butonul `Ruleaza demo API`, care apeleaza reset demo, citire setari, tabla, proprietati, jucatori, cumparare, transfer si citire stare finala.

Endpoint-uri utile de aratat in Postman sau Network:

- `GET /api/game-settings/defaults`
- `POST /api/games/demo/reset`
- `GET /api/board/tiles`
- `GET /api/properties`
- `GET /api/games/{gameId}/players`
- `GET /api/games/{gameId}/state`
- `POST /api/games/{gameId}/properties/{propertyId}/purchase`
- `POST /api/games/{gameId}/properties/{propertyId}/transfer`
- `GET /api/games/{gameId}/players/{playerId}/properties`
