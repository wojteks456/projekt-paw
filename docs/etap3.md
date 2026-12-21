# Etap 3 – Dokumentacja działającej implementacji podstawowych funkcjonalności (SmartStudy)

**Adres lokalny API:** `http://127.0.0.1:8000`  
**Dokumentacja interaktywna (Swagger UI):** `http://127.0.0.1:8000/docs`  
**Uwierzytelnianie w przykładach:** nagłówek HTTP `X-User-Id: 2`

---

## 1. Przykłady operacji CRUD (główny zasób: Zadania `/api/tasks`)

Poniżej przedstawiono pełny cykl operacji CRUD (utworzenie, pobranie, edycja, usunięcie) dla głównego zasobu aplikacji – zadań studenta.

### 1.1. Dodawanie zadania (`POST /api/tasks`)
**Nagłówek:** `X-User-Id: 2`  
**Żądanie (Body JSON):**
```json
{
  "subject_id": 1,
  "title": "Zaimplementować REST API w FastAPI",
  "description": "Przygotować modele SQLAlchemy, schematy Pydantic i routery",
  "due_date": "2026-12-22T18:00:00Z",
  "priority": "high",
  "status": "todo",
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
  "due_date": "2026-12-22T18:00:00",
  "priority": "high",
  "status": "todo",
  "estimated_minutes": 180,
  "completed_at": null
}
```

### 1.2. Pobieranie listy zadań (`GET /api/tasks`)
**Nagłówek:** `X-User-Id: 2`  
**Odpowiedź (`200 OK`):**
```json
[
  {
    "id": 1,
    "user_id": 2,
    "subject_id": 1,
    "title": "Zaimplementować REST API w FastAPI",
    "description": "Przygotować modele SQLAlchemy, schematy Pydantic i routery",
    "due_date": "2026-12-22T18:00:00",
    "priority": "high",
    "status": "todo",
    "estimated_minutes": 180,
    "completed_at": null
  }
]
```

### 1.3. Edycja zadania (`PUT /api/tasks/1`)
**Nagłówek:** `X-User-Id: 2`  
**Żądanie (Body JSON):**
```json
{
  "title": "Zaimplementować i przetestować REST API w FastAPI",
  "status": "in_progress",
  "priority": "medium"
}
```
**Odpowiedź (`200 OK`):**
```json
{
  "id": 1,
  "user_id": 2,
  "subject_id": 1,
  "title": "Zaimplementować i przetestować REST API w FastAPI",
  "description": "Przygotować modele SQLAlchemy, schematy Pydantic i routery",
  "due_date": "2026-12-22T18:00:00",
  "priority": "medium",
  "status": "in_progress",
  "estimated_minutes": 180,
  "completed_at": null
}
```

### 1.4. Usuwanie zadania (`DELETE /api/tasks/1`)
**Nagłówek:** `X-User-Id: 2`  
**Odpowiedź (`200 OK`):**
```json
{
  "message": "Usunięto zadanie."
}
```

---

## 2. Przykłady logiki biznesowej (SmartStudy)

### 2.1. Automatyczne oznaczanie czasu ukończenia zadania (`completed_at`) oraz podsumowanie zadań przeterminowanych
Gdy użytkownik zmienia status zadania na `"done"`, backend automatycznie zapisuje bieżący znacznik czasu UTC w polu `completed_at` (a przy cofnięciu statusu na `"todo"` lub `"in_progress"` pole jest zerowane). Dodatkowo endpoint `GET /api/tasks/summary` dynamicznie analizuje terminy `due_date` względem aktualnego czasu i zlicza zadania przeterminowane (`overdue`).

**Zmiana statusu na ukończony (`PUT /api/tasks/2`):**
```json
{
  "status": "done"
}
```
**Odpowiedź (`200 OK`):**
```json
{
  "id": 2,
  "user_id": 2,
  "subject_id": 1,
  "title": "Zaimplementować i przetestować REST API w FastAPI",
  "description": "Przygotować modele SQLAlchemy, schematy Pydantic i routery",
  "due_date": "2026-12-22T18:00:00",
  "priority": "medium",
  "status": "done",
  "estimated_minutes": 180,
  "completed_at": "2026-12-21T11:43:55.437894"
}
```

**Podsumowanie stanu zadań (`GET /api/tasks/summary`, nagłówek `X-User-Id: 2`):**
**Odpowiedź (`200 OK`):**
```json
{
  "completed": 1,
  "pending": 0,
  "overdue": 0,
  "total": 1
}
```

### 2.2. Automatyczne wyliczanie postępu celów nauki (`GET /api/goals`)
System automatycznie porównuje założony cel tygodniowy lub miesięczny (`target_minutes`, `target_tasks`) z faktycznie zarejestrowanymi sesjami nauki (`/api/sessions`) oraz ukończonymi zadaniami w przedziale dat `start_date` – `end_date`, zwracając aktualny postęp (`progress_minutes`, `progress_tasks`).

**Zapytanie:** `GET /api/goals` (nagłówek `X-User-Id: 2`)  
**Odpowiedź (`200 OK`):**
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
    "progress_minutes": 92,
    "progress_tasks": 0
  }
]
```

---

## 3. Przykłady wyszukiwania i filtrowania danych

Endpoint `GET /api/tasks` obsługuje jednoczesne wyszukiwanie tekstowe (`q`), filtrowanie po przedmiocie (`subject_id`), statusie (`status`) oraz terminie (`due_before`), a wyniki są domyślnie sortowane malejąco według identyfikatora (`id DESC`).

### 3.1. Wyszukiwanie pełnotekstowe po tytule lub opisie (`GET /api/tasks?q=FastAPI`)
**Nagłówek:** `X-User-Id: 2`  
**Odpowiedź (`200 OK`):**
```json
[
  {
    "id": 2,
    "user_id": 2,
    "subject_id": 1,
    "title": "Zaimplementować i przetestować REST API w FastAPI",
    "description": "Przygotować modele SQLAlchemy, schematy Pydantic i routery",
    "due_date": "2026-12-22T18:00:00",
    "priority": "medium",
    "status": "done",
    "estimated_minutes": 180,
    "completed_at": "2026-12-21T11:43:55.437894"
  }
]
```

### 3.2. Filtrowanie wielokryterialne po przedmiocie i statusie (`GET /api/tasks?subject_id=1&status=done`)
**Nagłówek:** `X-User-Id: 2`  
**Odpowiedź (`200 OK`):**
```json
[
  {
    "id": 2,
    "user_id": 2,
    "subject_id": 1,
    "title": "Zaimplementować i przetestować REST API w FastAPI",
    "description": "Przygotować modele SQLAlchemy, schematy Pydantic i routery",
    "due_date": "2026-12-22T18:00:00",
    "priority": "medium",
    "status": "done",
    "estimated_minutes": 180,
    "completed_at": "2026-12-21T11:43:55.437894"
  }
]
```

---

## 4. Przykłady walidacji i obsługi błędów

### 4.1. Błąd walidacji danych wejściowych – niepoprawna wartość pola (`422 Unprocessable Entity`)
**Żądanie:** `POST /api/sessions` (nagłówek `X-User-Id: 2`) z ujemnym czasem trwania sesji:
```json
{
  "subject_id": 1,
  "duration_minutes": -50,
  "notes": "Test walidacji"
}
```
**Odpowiedź (`422 Unprocessable Entity`):**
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

### 4.2. Brak autoryzacji – pominięcie nagłówka `X-User-Id` (`401 Unauthorized`)
**Żądanie:** `GET /api/tasks` (bez nagłówka `X-User-Id`)  
**Odpowiedź (`401 Unauthorized`):**
```json
{
  "detail": "Brak nagłówka X-User-Id (zaloguj się przez /api/auth/login)."
}
```

### 4.3. Próba dostępu do nieistniejącego zasobu (`404 Not Found`)
**Żądanie:** `PUT /api/tasks/9999` (nagłówek `X-User-Id: 2`)  
**Odpowiedź (`404 Not Found`):**
```json
{
  "detail": "Zadanie nie istnieje."
}
```

---

## 5. Repozytorium projektu (GitHub)

* **Link do aktualnego repozytorium:** [https://github.com/wojteks456/projekt-paw](https://github.com/wojteks456/projekt-paw)

* <img width="475" height="421" alt="image" src="https://github.com/user-attachments/assets/04654818-4c41-43ed-b61f-b4955bde780f" />
