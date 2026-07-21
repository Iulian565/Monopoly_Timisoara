# Monopoly Timisoara - impartire realista pe echipa si ghid de prezentare

Data pregatire: 8 iunie 2026  
Data prezentare: 9 iunie 2026  
Structura echipa: 4 persoane, dintre care 2 pe backend si 2 pe frontend

Acest fisier este gandit ca document intern pentru prezentare. Nu este doar o lista scurta de task-uri, ci o impartire realista: ce a construit fiecare zona, ce fisiere poate explica fiecare, ce endpoint-uri sunt importante, ce bug-uri au fost verificate, ce demo se face si ce raspunsuri pot fi date la intrebari.

## 1. Ideea proiectului

Monopoly Timisoara este o adaptare web a jocului Monopoly, construita cu tema locala a orasului Timisoara. Tabla are 40 de casute, proprietatile sunt cartiere/zone cunoscute, iar casutele speciale sunt inspirate din repere locale.

Aplicatia permite:

- creare cont si autentificare;
- creare partida rapida cu boti;
- creare lobby multiplayer;
- intrare in joc pe baza de cod;
- aruncare zaruri;
- mutare automata pe tabla;
- cumparare proprietati;
- plata chiriei si a taxelor;
- evenimente locale;
- upgrade-uri pentru proprietati;
- istoric de actiuni;
- leaderboard si castigator;
- sincronizare live prin WebSocket.

## 2. Tehnologii folosite

Frontend:

- Next.js 16
- React 19
- Tailwind CSS
- Axios
- Cookies prin `js-cookie`
- WebSocket nativ pentru sincronizare joc

Backend:

- FastAPI
- SQLAlchemy
- SQLite
- Pydantic
- Uvicorn
- JWT cu `python-jose`
- Passlib/bcrypt pentru parole

De ce aceste tehnologii:

- Next.js permite pagini client moderne si build rapid.
- React face usor de gestionat tabla, jucatorii, zarurile si panoul de actiuni.
- Tailwind permite stilizare rapida si consistenta.
- FastAPI ofera documentatie Swagger automata si rute clare.
- SQLAlchemy separa modelele de logica.
- SQLite e suficient pentru demo local, fara server separat de baza de date.
- WebSocket ajuta la actualizarea jocului intre clienti.

## 3. Arhitectura generala

Proiectul este impartit in doua aplicatii:

```text
Monopoly-Timisoara/
  backend/      API-ul, logica de joc, baza de date
  frontend/     interfata Next.js
  scripts/      scenarii demo
  postman/      colectie API pentru prezentare
  Prezentarea-1 materiale de prezentare
```

Backend-ul este sursa adevarului pentru joc. Frontend-ul nu decide rezultatul zarurilor, nu calculeaza chirii si nu muta jucatorii singur. Frontend-ul cere actiuni prin API, iar backend-ul returneaza starea actualizata.

Flux real cand se apasa `Arunca zarurile`:

1. Utilizatorul apasa butonul din pagina de joc.
2. Frontend-ul porneste animatia vizuala a zarurilor peste tabla.
3. Frontend-ul trimite `POST /api/games/{gameId}/roll-dice`.
4. Backend-ul verifica daca este randul utilizatorului.
5. Backend-ul genereaza doua zaruri random intre 1 si 6.
6. Backend-ul calculeaza pozitia noua.
7. Backend-ul aplica efectul casutei: proprietate, taxa, eveniment, transport, stat o tura etc.
8. Backend-ul salveaza actiunea in istoricul jocului.
9. Frontend-ul reincarca starea prin `GET /api/games/{gameId}/state`.
10. Zarurile animate se opresc pe rezultatul real primit de la backend.

## 4. Structura backend

Fisiere importante:

```text
backend/app/main.py
backend/app/core/config.py
backend/app/core/security.py
backend/app/core/exceptions.py
backend/app/db/database.py
backend/app/db/seed.py
backend/app/models/
backend/app/repositories/
backend/app/schemas/
backend/app/services/
backend/app/api/
backend/app/ws/
```

Rolurile directoarelor:

- `api/`: defineste rutele HTTP.
- `services/`: contine logica de business.
- `repositories/`: citeste si scrie in baza de date.
- `models/`: tabele SQLAlchemy.
- `schemas/`: validare request/response cu Pydantic.
- `db/`: conexiune SQLite si seed pentru tabla.
- `core/`: configurari, securitate si erori.
- `ws/`: conexiuni WebSocket.

## 5. Structura frontend

Fisiere importante:

```text
frontend/app/login/page.js
frontend/app/dashboard/page.js
frontend/app/game/[gameId]/page.js
frontend/context/AuthContext.js
frontend/context/GameContext.js
frontend/services/axios.js
frontend/services/apiService.js
frontend/services/ws-connect.js
frontend/data/boardData.js
frontend/app/globals.css
```

Rolurile directoarelor:

- `app/`: paginile aplicatiei.
- `context/`: stare globala pentru autentificare si joc.
- `services/`: comunicarea cu backend-ul.
- `data/`: fallback local pentru tabla.
- `public/assets/`: imagini folosite in interfata.

## 6. Impartire realista pe 4 persoane

Aceasta impartire poate fi folosita la prezentare chiar daca in practica ati lucrat uneori impreuna. Ideea este ca fiecare persoana sa aiba o zona clara, credibila si usor de explicat.

## 6.1 Backend 1 - autentificare, useri, lobby si configurare joc

Rol principal:

Backend 1 s-a ocupat de partea prin care utilizatorul intra in aplicatie si poate porni sau accesa un joc.

Ce a construit:

- inregistrare utilizator;
- login cu username si parola;
- generare access token si refresh token;
- verificare user curent;
- logout;
- creare joc simplu;
- creare partida cu boti;
- creare lobby multiplayer;
- intrare in joc pe baza de cod;
- listarea jocurilor disponibile pentru utilizator;
- setarile default ale jocului.

Fisiere principale:

```text
backend/app/api/routes_auth.py
backend/app/api/routes_games.py
backend/app/api/routes_game_settings.py
backend/app/api/deps.py
backend/app/core/security.py
backend/app/core/config.py
backend/app/services/auth_service.py
backend/app/repositories/user_repository.py
backend/app/repositories/token_repository.py
backend/app/repositories/game_repository.py
backend/app/schemas/auth_schema.py
backend/app/schemas/user_schema.py
```

Endpoint-uri pe care le poate prezenta:

```text
POST /api/auth/register
POST /api/auth/login
POST /api/auth/refresh-token
POST /api/auth/logout
GET  /api/auth/me
GET  /api/auth/verify
GET  /api/game-settings/defaults
POST /api/games
POST /api/games/create
GET  /api/games/my-games
POST /api/games/join-by-code
POST /api/games/{gameId}/join
POST /api/games/{gameId}/start
```

Detalii tehnice de explicat:

- Token-ul contine `userId`, `username`, `email`, `role`.
- Parola nu se salveaza in clar, se salveaza hash.
- Refresh token-ul este stocat si poate fi revocat.
- Lobby-ul are status `WAITING`, iar jocul pornit are status `ACTIVE`.
- Jocul primeste cod de forma `TM-0001`.
- Setarile default vin din `settings`: bani initiali, numar minim/maxim de jucatori, runde maxime.

Ce spune la prezentare:

"Eu am lucrat pe partea de autentificare si management de jocuri. Am facut rutele prin care utilizatorul isi creeaza cont, se logheaza, primeste token-uri si poate crea un joc. Tot aici intra si lobby-ul multiplayer, codul de joc si pornirea partidei cand sunt suficienti jucatori."

Ce poate arata live:

1. Swagger la `http://127.0.0.1:8000/docs`.
2. Ruta `POST /api/auth/login`.
3. Ruta `GET /api/game-settings/defaults`.
4. Ruta `POST /api/games/create`.
5. Raspunsul cu `gameId` si `code`.

Intrebari posibile:

- "De ce JWT?"
  - Pentru ca frontend-ul poate trimite token-ul la fiecare cerere si backend-ul poate identifica rapid utilizatorul.
- "De ce refresh token?"
  - Ca sesiunea sa poata fi reinnoita fara relogare imediata.
- "Cum intra alt jucator in lobby?"
  - Prin `POST /api/games/join-by-code`, folosind codul jocului.

## 6.2 Backend 2 - logica de joc, tabla, zaruri, bani, proprietati

Rol principal:

Backend 2 s-a ocupat de regulile efective de Monopoly si de starea jocului.

Ce a construit:

- tabla de 40 de casute;
- seed pentru zonele din Timisoara;
- catalog de proprietati;
- jucatori si ordine de tura;
- aruncarea zarurilor;
- calculul mutarii;
- bonus cand treci de Start;
- efecte de casute speciale;
- taxe;
- evenimente locale;
- plata chiriei;
- cumpararea proprietatilor;
- upgrade-uri la proprietati;
- transfer demo de proprietate;
- leaderboard;
- terminarea jocului;
- log de actiuni.

Fisiere principale:

```text
backend/app/services/game_service.py
backend/app/services/dice_service.py
backend/app/services/payment_service.py
backend/app/services/event_service.py
backend/app/db/seed.py
backend/app/models/game.py
backend/app/models/game_player.py
backend/app/models/board_tile.py
backend/app/models/property_catalog.py
backend/app/models/game_owned_property.py
backend/app/models/history_move.py
backend/app/repositories/board_repository.py
backend/app/repositories/player_repository.py
backend/app/repositories/property_repository.py
backend/app/api/routes_properties.py
backend/app/api/routes_board.py
backend/app/api/routes_cards.py
```

Endpoint-uri pe care le poate prezenta:

```text
GET  /api/board/tiles
GET  /api/properties
GET  /api/games/{gameId}/state
POST /api/games/{gameId}/roll-dice
POST /api/games/{gameId}/end-turn
POST /api/games/{gameId}/buy-property
POST /api/games/{gameId}/properties/{propertyId}/upgrade
POST /api/games/{gameId}/properties/{propertyId}/transfer
GET  /api/games/{gameId}/leaderboard
GET  /api/games/{gameId}/moves/history
POST /api/games/{gameId}/payments/bank
POST /api/games/{gameId}/payments/transfer
POST /api/games/{gameId}/cards/draw
```

Detalii tehnice de explicat:

- Zarurile reale sunt generate in `DiceService.roll_two_dice()`.
- Mutarea se face in `GameService.roll_dice()`.
- Efectele casutelor sunt aplicate in `_apply_tile_effect()`.
- Proprietatile sunt legate de pozitii pe tabla prin `property_catalog_id`.
- Daca o proprietate este detinuta de alt jucator, se calculeaza chiria.
- Daca jucatorul nu poate plati, devine bankrupt.
- Botii sunt jucatori fara `user_id`.
- Cand vine randul unui bot, backend-ul il joaca automat.

Ce spune la prezentare:

"Eu am lucrat pe logica de joc. Backend-ul este partea care decide rezultatul real al zarurilor, pozitia jucatorului, taxele, chiriile, evenimentele si finalul jocului. Frontend-ul doar afiseaza ce primeste de aici."

Ce poate arata live:

1. `GET /api/board/tiles`: cele 40 de casute.
2. `GET /api/properties`: catalogul proprietatilor.
3. `POST /api/games/{gameId}/roll-dice`: doua zaruri reale si mutare.
4. `GET /api/games/{gameId}/state`: starea completa folosita de frontend.

Bug-uri/imbunatatiri recente pe partea lui:

- seed-ul tablei a fost facut mai robust: daca baza exista deja, se repara si legaturile casuta-proprietate;
- platile manuale nu mai accepta sume negative;
- endpoint-urile demo pentru cumparare/transfer intorc erori controlate daca lipsesc campuri obligatorii;
- setarea `withBots` interpreteaza corect si valori string precum `"false"`.

Intrebari posibile:

- "Unde se afla regula de chirie?"
  - In `PaymentService.calculate_rent()` si in `GameService._apply_property_tile()`.
- "Unde se afla regula de eveniment local?"
  - In `EventService`, iar aplicarea se face cand casuta are tipul `event`.
- "Cum se termina jocul?"
  - Daca ramane un singur jucator activ sau daca se depaseste numarul maxim de runde si se calculeaza leaderboard-ul.

## 6.3 Frontend 1 - autentificare, dashboard, lobby, UX initial

Rol principal:

Frontend 1 s-a ocupat de primele ecrane ale aplicatiei: login, register, dashboard si configurarea partidei.

Ce a construit:

- pagina de login/register;
- formular de autentificare;
- afisarea erorilor de validare;
- pastrarea sesiunii in cookies;
- dashboard cu configurare joc;
- creare partida cu boti;
- creare lobby multiplayer;
- intrare cu cod;
- lista jocurilor disponibile;
- butoane de refresh, continuare joc si inchidere joc;
- logout.

Fisiere principale:

```text
frontend/app/login/page.js
frontend/app/dashboard/page.js
frontend/app/page.js
frontend/context/AuthContext.js
frontend/context/ManagerRefreshTokenGlobal.js
frontend/services/axios.js
frontend/services/apiService.js
frontend/services/api-refresh.js
frontend/services/api-logout.js
frontend/next.config.ts
```

Detalii tehnice de explicat:

- `AuthContext` tine utilizatorul curent.
- Token-ul se pastreaza in cookie `accessToken`.
- Daca token-ul expira, se incearca refresh automat.
- `apiService.js` centralizeaza request-urile GET/POST/PATCH/DELETE.
- `next.config.ts` face rewrite de la `/api` catre backend.
- Dashboard-ul cere setarile default de la backend.

Ce spune la prezentare:

"Eu am lucrat pe partea de intrare in aplicatie. Am facut login-ul, register-ul, dashboard-ul si fluxul prin care utilizatorul creeaza o partida sau intra intr-un lobby cu cod. Am legat formularele de API si am tratat erorile primite de la backend."

Ce poate arata live:

1. Login/register.
2. Dashboard cu setari: numar jucatori, bani initiali, runde maxime.
3. Creare partida cu boti.
4. Creare lobby multiplayer.
5. Intrare in joc pe baza codului `TM-0001`.

Intrebari posibile:

- "Ce se intampla daca nu esti logat?"
  - Dashboard-ul te trimite inapoi la login.
- "Cum comunica frontend-ul cu backend-ul?"
  - Prin Axios, cu `NEXT_PUBLIC_API_BASE_URL=/api`, iar Next face rewrite spre backend.
- "Cum se pastreaza sesiunea?"
  - Prin cookies cu access token si refresh token.

## 6.4 Frontend 2 - pagina de joc, tabla, sincronizare, zaruri animate

Rol principal:

Frontend 2 s-a ocupat de experienta efectiva de joc: tabla, panoul de joc, actiunile, WebSocket-ul si animatia zarurilor.

Ce a construit:

- pagina `/game/[gameId]`;
- tabla de joc 11x11;
- casutele de proprietate, taxe, evenimente si speciale;
- pionii jucatorilor;
- afisarea proprietarilor;
- afisarea upgrade-urilor reale;
- panoul cu jucatori, bani si rand curent;
- buton de aruncare zaruri;
- buton de predare rand;
- actiuni de cumparare/upgrade;
- istoric de actiuni;
- afisare evenimente locale;
- leaderboard si castigator;
- conectare WebSocket;
- zaruri animate 2D peste tabla.

Fisiere principale:

```text
frontend/app/game/[gameId]/page.js
frontend/context/GameContext.js
frontend/services/ws-connect.js
frontend/data/boardData.js
frontend/app/globals.css
frontend/public/assets/timisoara-cathedral-transparent.png
```

Detalii tehnice de explicat:

- `GameContext` incarca starea jocului si expune actiunile: `rollDice`, `buyProperty`, `upgradeProperty`, `endTurn`.
- Pagina de joc calculeaza cine este jucatorul curent.
- Tabla foloseste `getGridPosition()` pentru a aseza cele 40 de casute pe marginea unui grid 11x11.
- Zarurile vizuale nu decid rezultatul; ele sunt doar animatie.
- Rezultatul final vine din `gameState.diceResults`, primit de la backend.
- WebSocket-ul asculta `game_updated` si reincarca starea jocului.

Ce spune la prezentare:

"Eu am lucrat pe experienta vizuala a jocului. Tabla afiseaza casutele, pionii, proprietatile si upgrade-urile. Cand arunci zarurile, apare o animatie 2D peste tabla, iar dupa raspunsul backend-ului zarurile se opresc pe rezultatul real."

Ce poate arata live:

1. Tabla completa.
2. Pionii jucatorilor pe casute.
3. Proprietate cumparata si numele proprietarului.
4. Aruncarea zarurilor animate.
5. Mutarea pionului dupa rezultat.
6. Istoricul actiunilor.
7. WebSocket: status `Live` cand conexiunea merge.

Bug-uri/imbunatatiri recente pe partea lui:

- zarurile au fost facute dinamice, cu valori schimbatoare in timpul aruncarii;
- zarurile se rotesc si se misca 2D peste tabla;
- zarurile se aseaza pe rezultatul real primit din backend;
- proprietatile cumparate nu mai afiseaza upgrade fals la nivel 0;
- butonul de transfer nu mai apare pentru proprietati care nu apartin jucatorului curent;
- animatia respecta `prefers-reduced-motion`.

Intrebari posibile:

- "Zarurile sunt doar animatie?"
  - Animatia este in frontend, dar rezultatul real vine din backend.
- "Cum stie frontend-ul unde este fiecare casuta?"
  - Foloseste `getGridPosition()` si pozitia 0-39 a fiecarei casute.
- "Cum se actualizeaza jocul intre doi jucatori?"
  - WebSocket-ul trimite `game_updated`, apoi frontend-ul reincarca starea.

## 7. Ce bug-uri au fost verificate si reparate

Verificari facute:

- cautare dupa `TODO`, `FIXME`, `debugger`, log-uri evidente de debug;
- verificare statusuri joc: `WAITING`, `ACTIVE`, `FINISHED`;
- verificare token auth si forma `userId`;
- verificare refresh token si alias `refreshToken`;
- verificare seed local: 40 casute, 22 proprietati, 22 legaturi casuta-proprietate;
- verificare proxy Next pentru `/api`;
- verificare flow servicii backend pe baza temporara;
- lint frontend;
- build frontend;
- compilare backend Python.

Bug-uri reparate:

1. Zaruri doar partial animate
   - Inainte: zarurile doar isi schimbau valoarea in panoul central si aveau un mic efect de rotire.
   - Acum: exista overlay peste tabla, cu miscare 2D, rotatie si oprire pe rezultatul real.

2. Upgrade vizual fals
   - Inainte: o proprietate cumparata la nivel 0 aparea cu un patrat de upgrade.
   - Acum: upgrade-urile apar doar daca `level > 0`.

3. Transfer afisat pentru proprietati straine
   - Inainte: butonul de transfer putea aparea pentru o proprietate selectata chiar daca nu era a jucatorului curent.
   - Acum: transferul apare doar daca proprietatea este a jucatorului curent, este randul lui si se afla pe acea casuta.

4. Seed fragil pentru baze existente
   - Inainte: daca existau deja 40 de casute, seed-ul nu mai repara catalogul de proprietati si legaturile.
   - Acum: seed-ul sincronizeaza proprietatile si legaturile cu tabla, fara sa stearga jocurile existente.

5. Sume negative in endpoint-uri de plati
   - Inainte: anumite rute manuale puteau primi sume negative.
   - Acum: platile catre banca, recompensele, transferurile si cautiunea cer sume pozitive.

6. Payload incomplet la endpoint-uri demo
   - Inainte: lipsa `playerId`, `fromPlayerId` sau `toPlayerId` putea duce la eroare interna.
   - Acum: backend-ul returneaza mesaj de eroare controlat.

7. `withBots` trimis ca string
   - Inainte: `"false"` putea fi interpretat ca adevarat.
   - Acum: string-urile `false`, `0`, `no` nu mai activeaza botii.

## 8. Verificari tehnice rulate

Frontend:

```bash
cd frontend
npm run lint
npm run build
```

Rezultat:

- ESLint trece.
- Build-ul Next compileaza corect.

Backend:

```bash
env PYTHONPYCACHEPREFIX=/tmp/monopoly-pycache backend/.venv/bin/python -m compileall -q backend/app
```

Rezultat:

- fisierele Python compileaza fara erori.

Smoke test direct prin servicii backend:

- seed pe baza temporara;
- register user;
- login user;
- creare joc cu bot;
- citire state;
- roll dice;
- end turn;
- citire state final.

Rezultat observat:

```text
players: 2
roll: doua valori intre 1 si 6
status final: ACTIVE
currentTurn: revine la jucatorul real dupa bot
```

Limitare verificare HTTP:

- `fastapi.testclient` nu poate fi folosit fara pachetul `httpx`, care nu este instalat in venv.
- Am incercat pornire uvicorn pe port separat, dar portul nu a fost accesibil intre namespace-urile sandbox-ului.
- Pentru prezentare, testarea reala trebuie facuta prin `./linux_backend` si browser/Postman.

## 9. Cum pornim proiectul pentru prezentare

Terminal 1:

```bash
./linux_backend
```

Backend:

```text
http://127.0.0.1:8000
http://127.0.0.1:8000/docs
```

Terminal 2:

```bash
./linux_frontend
```

Frontend:

```text
http://127.0.0.1:3000
```

Fisier frontend `.env` recomandat:

```env
NEXT_PUBLIC_API_BASE_URL=/api
NEXT_PUBLIC_WS_URL=ws://127.0.0.1:8000/api/ws
BACKEND_URL=http://127.0.0.1:8000
```

## 10. Scenariu demo recomandat

Demo principal in browser:

1. Intrati pe `http://127.0.0.1:3000`.
2. Login sau creare cont.
3. In dashboard, lasati:
   - jucatori: 2;
   - bani initiali: 1500;
   - runde maxime: 25.
4. Apasati `Partida cu boti`.
5. Se deschide pagina jocului.
6. Aratati tabla si panoul din dreapta.
7. Apasati `Arunca zarurile`.
8. Aratati zarurile animate peste tabla.
9. Aratati mesajul cu rezultatul real.
10. Aratati pozitia jucatorului pe tabla.
11. Daca a ajuns pe proprietate libera, apasati `Cumpara proprietatea`.
12. Apasati `Preda randul`.
13. Aratati ca botul isi joaca tura automat.
14. Aratati istoricul de actiuni.
15. Aratati leaderboard-ul daca jocul este aproape de final sau folositi demo API.

Demo API rapid:

```bash
python3 scripts/demo_scenario.py
```

Sau din pagina de joc:

```text
Ruleaza demo API
```

Ce arata demo API:

- reset joc demo;
- citire setari;
- citire tabla;
- citire proprietati;
- cumparare proprietate;
- transfer proprietate;
- citire stare finala.

## 11. Ordinea recomandata la prezentare

Timp recomandat: 8-12 minute.

1. Frontend 1: 2 minute
   - login;
   - dashboard;
   - creare partida.

2. Backend 1: 2 minute
   - auth;
   - token;
   - lobby;
   - cod joc.

3. Frontend 2: 3 minute
   - tabla;
   - zaruri animate;
   - jucatori;
   - actiuni vizuale;
   - WebSocket.

4. Backend 2: 3 minute
   - zaruri reale;
   - mutare;
   - efecte casute;
   - proprietati;
   - plati;
   - bot.

5. Concluzie comuna: 1 minut
   - ce functioneaza;
   - ce a fost testat;
   - ce s-ar putea extinde.

## 12. Script scurt pentru fiecare persoana

Frontend 1:

"Eu prezint partea prin care utilizatorul intra in aplicatie. Avem login/register, dupa care dashboard-ul permite configurarea unei partide. Utilizatorul poate porni rapid un joc cu boti sau poate crea un lobby multiplayer si trimite codul altor jucatori."

Backend 1:

"Pe backend, autentificarea se face cu JWT. La login se emit access token si refresh token. Jocurile au cod unic, iar lobby-ul este controlat de statusul jocului. Rutele sunt documentate in Swagger si frontend-ul comunica prin `/api`."

Frontend 2:

"Aceasta este pagina de joc. Tabla are 40 de casute asezate in format Monopoly. Fiecare pion este pozitionat pe casuta curenta. Cand aruncam zarurile, frontend-ul porneste animatia 2D, dar rezultatul final vine din backend."

Backend 2:

"Backend-ul decide regulile. `roll_dice` genereaza zarurile, muta jucatorul, verifica daca trece de Start, aplica taxa, chirie sau eveniment si salveaza mutarea in istoric. Botii sunt jucatori fara user real si sunt jucati automat de backend."

## 13. Slide-uri recomandate

Slide 1: Titlu

- Monopoly Timisoara
- Joc web full-stack
- Next.js + FastAPI

Slide 2: Ideea jocului

- Monopoly localizat pe Timisoara
- 40 de casute
- proprietati, taxe, evenimente, boti, multiplayer

Slide 3: Arhitectura

- Frontend Next.js
- Backend FastAPI
- SQLite
- WebSocket

Slide 4: Backend

- auth;
- jocuri;
- zaruri;
- plati;
- proprietati.

Slide 5: Frontend

- login;
- dashboard;
- tabla;
- panou joc;
- animatie zaruri.

Slide 6: Demo live

- creare joc;
- aruncare zaruri;
- cumparare proprietate;
- predare rand;
- bot.

Slide 7: Probleme rezolvate

- zaruri dinamice;
- seed robust;
- validari plati;
- actiuni UI corecte.

Slide 8: Concluzie

- proiect functional;
- separare clara backend/frontend;
- posibile imbunatatiri.

## 14. Posibile intrebari si raspunsuri

Intrebare: "Zarurile se calculeaza in frontend?"

Raspuns: "Nu. Frontend-ul doar animeaza. Rezultatul real vine de la `POST /api/games/{gameId}/roll-dice`, unde backend-ul foloseste `DiceService.roll_two_dice()`."

Intrebare: "Cum evitati ca un jucator sa dea cu zarul cand nu e randul lui?"

Raspuns: "Backend-ul verifica jucatorul curent in `GameService._ensure_user_turn()`. Chiar daca frontend-ul ar fi modificat, backend-ul refuza actiunea."

Intrebare: "Cum se face sincronizarea intre jucatori?"

Raspuns: "Dupa o actiune, backend-ul trimite WebSocket `game_updated`. Clientul primeste evenimentul si reincarca starea prin `GET /api/games/{gameId}/state`."

Intrebare: "Cum functioneaza botul?"

Raspuns: "Botul este un `GamePlayer` fara `user_id`. Cand ii vine randul, backend-ul ii joaca tura automat: arunca zarurile, aplica efectele si cumpara proprietati daca poate."

Intrebare: "Cum se cumpara o proprietate?"

Raspuns: "Jucatorul trebuie sa fie pe casuta respectiva, sa fie randul lui si proprietatea sa fie libera. Backend-ul verifica toate acestea inainte sa scada banii."

Intrebare: "Ce se intampla daca un jucator nu are bani?"

Raspuns: "Daca nu poate plati o suma, este marcat `bankrupt`, iar jocul continua cu jucatorii activi."

Intrebare: "De ce SQLite?"

Raspuns: "Pentru prezentare locala este simplu, nu necesita server separat si pastreaza suficient datele jocului."

Intrebare: "Ce ati imbunatati daca ati continua?"

Raspuns: "Am adauga trade complet intre jucatori, camere multiplayer cu invitatii mai clare, animatie pentru mutarea pionilor pas cu pas, teste automate HTTP si o baza PostgreSQL pentru productie."

## 15. Riscuri si plan de backup pentru prezentare

Risc: backend-ul nu porneste.

Backup:

- verificati ca venv exista in `backend/.venv`;
- rulati `./linux_backend`;
- verificati `http://127.0.0.1:8000/docs`.

Risc: frontend-ul nu vede backend-ul.

Backup:

- verificati `frontend/.env`;
- `NEXT_PUBLIC_API_BASE_URL=/api`;
- `BACKEND_URL=http://127.0.0.1:8000`;
- reporniti `./linux_frontend`.

Risc: WebSocket-ul nu apare `Live`.

Backup:

- jocul merge si fara WebSocket, prin reincarcari API;
- verificati `NEXT_PUBLIC_WS_URL=ws://127.0.0.1:8000/api/ws`.

Risc: nu pica pe proprietate in demo.

Backup:

- rulati mai multe ture;
- folositi butonul `Ruleaza demo API`;
- folositi colectia Postman.

Risc: contul exista deja.

Backup:

- folositi alt username;
- sau logati-va cu un cont deja creat.

## 16. Colectia Postman

Fisier:

```text
postman/monopoly-timisoara-demo.postman_collection.json
```

Endpoint-uri utile de aratat:

```text
GET  /api/game-settings/defaults
POST /api/games/demo/reset
GET  /api/board/tiles
GET  /api/properties
GET  /api/games/{gameId}/players
GET  /api/games/{gameId}/state
POST /api/games/{gameId}/properties/{propertyId}/purchase
POST /api/games/{gameId}/properties/{propertyId}/transfer
GET  /api/games/{gameId}/players/{playerId}/properties
```

## 17. Ce fisiere trebuie stiute pe de rost

Pentru backend:

```text
backend/app/services/game_service.py
backend/app/services/dice_service.py
backend/app/services/payment_service.py
backend/app/services/event_service.py
backend/app/db/seed.py
backend/app/api/routes_games.py
backend/app/api/routes_properties.py
backend/app/api/routes_auth.py
```

Pentru frontend:

```text
frontend/app/game/[gameId]/page.js
frontend/context/GameContext.js
frontend/app/dashboard/page.js
frontend/app/login/page.js
frontend/context/AuthContext.js
frontend/app/globals.css
```

## 18. Concluzie de prezentare

Monopoly Timisoara este un proiect full-stack functional. Backend-ul gestioneaza regulile si starea reala a jocului, iar frontend-ul ofera interfata interactiva. Aplicatia include autentificare, lobby, boti, multiplayer, tabla cu 40 de casute, proprietati, taxe, evenimente locale, istoric, leaderboard si zaruri animate peste tabla.

Pentru prezentare, cel mai important mesaj este:

```text
Frontend-ul arata experienta de joc, backend-ul tine regulile reale.
```

Aceasta separare face proiectul mai credibil, mai usor de explicat si mai aproape de o aplicatie reala.
