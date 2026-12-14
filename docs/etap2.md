# Etap 2 – Dokumentacja działających endpointów API (SmartStudy)

**Adres bazowy API (lokalnie):** `http://127.0.0.1:8000`  
**Dokumentacja interaktywna Swagger UI:** `http://127.0.0.1:8000/docs`  
**Uwierzytelnianie:** Po rejestracji lub logowaniu klient przekazuje identyfikator użytkownika w nagłówku HTTP `X-User-Id: <id>`.

---

## 1. Lista przygotowanych endpointów API

### Autoryzacja (`/api/auth`)
| Metoda | Adres | Przeznaczenie | Wymaga `X-User-Id` |
| :--- | :--- | :--- | :---: |
| `POST` | `/api/auth/register` | Rejestracja nowego użytkownika w systemie | Nie |
| `POST` | `/api/auth/login` | Logowanie użytkownika i pobranie jego `id` | Nie |
| `GET` | `/api/auth/me` | Pobranie danych aktualnie zalogowanego użytkownika | Tak |

### Przedmioty (`/api/subjects`)
| Metoda | Adres | Przeznaczenie | Wymaga `X-User-Id` |
| :--- | :--- | :--- | :---: |
| `GET` | `/api/subjects` | Pobranie listy przedmiotów zalogowanego użytkownika | Tak |
| `POST` | `/api/subjects` | Utworzenie nowego przedmiotu (`name`, `color`) | Tak |
| `PUT` | `/api/subjects/{subject_id}` | Edycja nazwy i koloru wskazanego przedmiotu | Tak |
| `DELETE` | `/api/subjects/{subject_id}` | Usunięcie przedmiotu wraz z powiązanymi danymi | Tak |

### Zadania (`/api/tasks`)
| Metoda | Adres | Przeznaczenie | Wymaga `X-User-Id` |
| :--- | :--- | :--- | :---: |
| `GET` | `/api/tasks` | Lista zadań z opcjonalnym filtrowaniem (`subject_id`, `status`, `due_before`) | Tak |
| `GET` | `/api/tasks/summary` | Podsumowanie zadań (wykonane, niewykonane, przeterminowane, łącznie) | Tak |
| `POST` | `/api/tasks` | Dodanie nowego zadania przypisanego do przedmiotu | Tak |
| `PUT` | `/api/tasks/{task_id}` | Aktualizacja danych lub statusu zadania | Tak |
| `DELETE` | `/api/tasks/{task_id}` | Usunięcie zadania | Tak |

### Sesje nauki, cele i raporty (`/api`)
| Metoda | Adres | Przeznaczenie | Wymaga `X-User-Id` |
| :--- | :--- | :--- | :---: |
| `GET` | `/api/sessions` | Historia zarejestrowanych sesji nauki użytkownika | Tak |
| `POST` | `/api/sessions` | Zarejestrowanie nowej sesji nauki (czas w minutach, przedmiot, notatka) | Tak |
| `GET` | `/api/goals` | Lista celów tygodniowych/miesięcznych wraz z aktualnym postępem | Tak |
| `POST` | `/api/goals` | Utworzenie nowego celu czasowego i zadaniowego | Tak |
| `GET` | `/api/reports/summary` | Zbiorcze podsumowanie nauki i zadań (łącznie oraz w podziale na przedmioty) | Tak |

---

## 2. Przykładowe żądania i odpowiedzi w formacie JSON

### 2.1. Rejestracja użytkownika (`POST /api/auth/register`)
**Żądanie (Body JSON):**
```json
{
  "username": "wojtek",
  "email": "wojtek@example.com",
  "password": "maniek1234"
}
```
**Odpowiedź (`201 Created`):**
```json
{
  "id": 2,
  "username": "wojtek",
  "email": "wojtek@example.com",
  "created_at": "2026-12-14T15:10:06.380873"
}
```

### 2.2. Logowanie użytkownika (`POST /api/auth/login`)
**Żądanie (Body JSON):**
```json
{
  "email": "wojtek@example.com",
  "password": "maniek1234"
}
```
**Odpowiedź (`200 OK`):**
```json
{
  "id": 2,
  "username": "wojtek",
  "email": "wojtek@example.com",
  "created_at": "2026-12-14T15:10:06.380873"
}

### 2.3. Dodanie przedmiotu (`POST /api/subjects`)
**Nagłówek:** `X-User-Id: 2`  
**Żądanie (Body JSON):**
```json
{
  "name": "matematyka",
  "color": "#0d6efd"
}
```
**Odpowiedź (`201 Created`):**
```json
{
  "name": "matematyka",
  "color": "#0d6efd",
  "id": 1,
  "user_id": 2
}
```

### 2.4. Dodanie zadania (`POST /api/tasks`)
**Nagłówek:** `X-User-Id: 2`  
**Żądanie (Body JSON):**
```json
{
  "subject_id": 1,
  "title": "Zaimplementować REST API w FastAPI",
  "description": "Przygotować modele SQLAlchemy, schematy Pydantic i routery",
  "due_date": "2026-12-14T15:22:24.968Z",
  "priority": "high",
  "status": "in_progress",
  "estimated_minutes": 180
}
```
**Odpowiedź (`201 Created`):**
```json
{
  "id": 1,
  "user_id": 2,
  "subject_id": 1,
  "title": "Zaimplementować REST API w FastAPI",
  "description": "Przygotować modele SQLAlchemy, schematy Pydantic i routery",
  "due_date": "2026-12-14T15:22:24.968000",
  "priority": "high",
  "status": "in_progress",
  "estimated_minutes": 180,
  "completed_at": null
}
```

### 2.5. Podsumowanie zadań (`GET /api/tasks/summary`)
**Nagłówek:** `X-User-Id: 2`  
**Odpowiedź (`200 OK`):**
```json
{
  "completed": 0,
  "pending": 1,
  "overdue": 1,
  "total": 1
}
```

### 2.6. Rejestracja sesji nauki (`POST /api/sessions`)
**Nagłówek:** `X-User-Id: 2`  
**Żądanie (Body JSON):**
```json
{
  "subject_id": 1,
  "task_id": 1,
  "started_at": "2026-12-14T15:27:36.565Z",
  "duration_minutes": 90,
  "notes": "Konfiguracja bazy SQLite i testowanie endpointów w Swagger UI"
}
```
**Odpowiedź (`201 Created`):**
```json
{
  "id": 3,
  "user_id": 2,
  "subject_id": 1,
  "task_id": 1,
  "started_at": "2026-12-14T15:27:36.565000",
  "duration_minutes": 90,
  "notes": "Konfiguracja bazy SQLite i testowanie endpointów w Swagger UI"
}
```

### 2.7. Utworzenie celu i odczyt postępu (`POST /api/goals` / `GET /api/goals`)
**Nagłówek:** `X-User-Id: 2`  
**Żądanie `POST` (Body JSON):**
```json
{
  "period_type": "weekly",
  "target_minutes": 300,
  "target_tasks": 5,
  "start_date": "2026-12-14",
  "end_date": "2026-12-20"
}
```
**Odpowiedź `GET /api/goals` (`200 OK`):**
```json
[
  {
  "period_type": "weekly",
  "target_minutes": 300,
  "target_tasks": 5,
  "start_date": "2026-12-14",
  "end_date": "2026-12-20",
  "id": 1,
  "user_id": 2,
  "progress_minutes": 0,
  "progress_tasks": 0
}
]
```

### 2.8. Raport podsumowujący (`GET /api/reports/summary`)
**Nagłówek:** `X-User-Id: 2`  
**Odpowiedź (`200 OK`):**
```json
{
  "total_minutes": 92,
  "total_hours": 1.53,
  "tasks_done": 0,
  "tasks_total": 1,
  "by_subject": [
    {
      "subject_id": 1,
      "subject_name": "matematyka",
      "color": "#0d6efd",
      "minutes_spent": 92,
      "tasks_done": 0,
      "tasks_total": 1
    }
  ]
}
```

### 2.9. Przykładowa odpowiedź błędu walidacji (`422 Unprocessable Entity`)
**Odpowiedź (np. przy ujemnym czasie sesji `duration_minutes: -50`):**
```json
{
  "detail": [
    {
      "type": "greater_than_equal",
      "loc": [
        "body",
        "duration_minutes"
      ],
      "msg": "Input should be greater than or equal to 1",
      "input": -50,
      "ctx": {
        "ge": 1
      }
    }
  ]
}
```

---

## 3. Informacja o przetestowanych endpointach

Testy przeprowadzono lokalnie za pomocą interaktywnej dokumentacji **Swagger UI** (`http://127.0.0.1:8000/docs`) oraz bazy SQLite (`smartstudy.db`):

* **Przetestowane pozytywnie (poprawne dane i kody `200`/`201`):**
  * `/api/auth/register`, `/api/auth/login`, `/api/auth/me`
  * `/api/subjects` (`GET`, `POST`, `PUT`, `DELETE`)
  * `/api/tasks` (`GET` bez filtrów oraz z filtrami `subject_id` i `status`, `GET /summary`, `POST`, `PUT`, `DELETE`)
  * `/api/sessions` (`GET`, `POST`), `/api/goals` (`GET`, `POST`), `/api/reports/summary` (`GET`)
* **Przetestowane przypadki błędów i walidacji:**
  * `401 Unauthorized` – próba wywołania chronionego endpointu bez nagłówka `X-User-Id`.
  * `404 Not Found` – próba edycji lub usunięcia nieistniejącego zasobu (lub należącego do innego użytkownika).
  * `409 Conflict` – próba rejestracji użytkownika na zajęty adres e-mail lub login.
  * `422 Unprocessable Entity` – przesłanie niepoprawnych danych wejściowych (np. pusty tytuł, niepoprawny format koloru hex, `end_date < start_date`).