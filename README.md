# SmartStudy – Aplikacja do organizacji nauki i zarządzania zadaniami

**Cel projektu:** Wspomaganie studentów w planowaniu nauki, zarządzaniu zadaniami przypisanymi do przedmiotów, pilnowaniu terminów oraz monitorowaniu postępów i produktywności.  
**Zakres docelowy:** Ocena 4.0 (funkcjonalności podstawowe + rozszerzone)  
**Zespół:**
- **Backend (Wojtek):**  – architektura FastAPI, baza danych SQLite/SQLAlchemy, autoryzacja, endpointy CRUD, sesje nauki, cele oraz raporty.
- **Frontend (Bartosz):**  – interfejs HTML/CSS/Bootstrap, komunikacja z API (`fetch()`), kalendarz, dashboard z wykresami (Chart.js).

---

## 1. Użytkownicy i funkcjonalności

- **Gość (niezalogowany):** rejestracja i logowanie do systemu.
- **Student (zalogowany):**
  - *Podstawowe:* zarządzanie przedmiotami i zadaniami (CRUD), określanie terminów, priorytetów i statusów, filtrowanie zadań (przedmiot, termin, status) oraz podsumowanie zadań (wykonane, niewykonane, przeterminowane).
  - *Rozszerzone:* rejestrowanie czasu nauki (sesje), kalendarz zadań, cele tygodniowe i miesięczne, raporty postępów oraz dashboard z wykresami aktywności.

---

## 2. Stos technologiczny

- **Backend:** Python, FastAPI, Pydantic, SQLAlchemy ORM (async)
- **Baza danych:** SQLite (`aiosqlite`)
- **Frontend:** HTML5, CSS3, Bootstrap 5, JavaScript (`fetch()`), Chart.js
- **Narzędzia:** Git, GitHub, Swagger UI (`/docs`), ReDoc (`/redoc`)

---

## 3. Projekt bazy danych

| Tabela | Kluczowe kolumny | Relacje |
| :--- | :--- | :--- |
| **`users`** | `id` (PK), `username` (UNIQUE), `email` (UNIQUE), `password_hash`, `created_at` | 1:N z `subjects`, `tasks`, `study_sessions`, `goals` |
| **`subjects`** | `id` (PK), `user_id` (FK), `name`, `color` | N:1 z `users`; 1:N z `tasks`, `study_sessions` |
| **`tasks`** | `id` (PK), `user_id` (FK), `subject_id` (FK), `title`, `description`, `due_date`, `priority`, `status`, `estimated_minutes`, `completed_at` | N:1 z `users` i `subjects` |
| **`study_sessions`** | `id` (PK), `user_id` (FK), `subject_id` (FK), `task_id` (FK, opcjonalne), `started_at`, `duration_minutes`, `notes` | N:1 z `users`, `subjects`, `tasks` |
| **`goals`** | `id` (PK), `user_id` (FK), `period_type` (`weekly`/`monthly`), `target_minutes`, `target_tasks`, `start_date`, `end_date` | N:1 z `users` |

---

## 4. Główne endpointy API

### Autoryzacja (`/api/auth`)
- `POST /api/auth/register` – rejestracja użytkownika
- `POST /api/auth/login` – logowanie użytkownika
- `GET /api/auth/me` – dane zalogowanego użytkownika

### Przedmioty (`/api/subjects`)
- `GET /api/subjects` – lista przedmiotów użytkownika
- `POST /api/subjects` – dodanie przedmiotu
- `PUT /api/subjects/{subject_id}` – edycja przedmiotu
- `DELETE /api/subjects/{subject_id}` – usunięcie przedmiotu

### Zadania (`/api/tasks`)
- `GET /api/tasks` – lista zadań z filtrowaniem (`?subject_id=&status=&due_before=`)
- `GET /api/tasks/summary` – podsumowanie (wykonane, niewykonane, przeterminowane)
- `POST /api/tasks` – dodanie zadania
- `PUT /api/tasks/{task_id}` – edycja zadania
- `DELETE /api/tasks/{task_id}` – usunięcie zadania

### Sesje nauki, cele i raporty (`/api`)
- `GET / POST /api/sessions` – lista oraz rejestrowanie czasu nauki
- `GET / POST /api/goals` – cele tygodniowe i miesięczne wraz z postępem
- `GET /api/reports/summary` – podsumowanie postępów i dane do wykresów na dashboardzie

---

## 5. Struktura projektu

```text
smartstudy/
├── backend/
│   ├── main.py
│   ├── database.py
│   ├── models.py
│   ├── schemas.py
│   ├── auth_utils.py
│   ├── requirements.txt
│   └── routers/
│       ├── auth.py
│       ├── subjects.py
│       ├── tasks.py
│       └── study.py
├── frontend/
│   ├── index.html
│   ├── app.js
│   └── style.css
├── .gitignore
└── README.md
```

---

## 6. Uruchomienie lokalne (Backend)

```bash
cd backend
python -m venv venv
.\venv\Scripts\activate
pip install -r requirements.txt
uvicorn main:app --reload
```

- **API:** `http://127.0.0.1:8000`
- **Dokumentacja Swagger UI:** `http://127.0.0.1:8000/docs`
- **Dokumentacja ReDoc:** `http://127.0.0.1:8000/redoc`
