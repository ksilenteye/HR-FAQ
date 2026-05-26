# API Routes Documentation

Base URL: `http://localhost:8000/api`

Interactive docs: `http://localhost:8000/docs`

---

## Authentication (`/auth`)

| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| POST | `/auth/register` | No | Register new employee |
| POST | `/auth/login` | No | Login, returns JWT |
| GET | `/auth/me` | Bearer | Get current user profile |
| PATCH | `/auth/language` | Bearer | Update preferred language (`en`/`hi`) |

---

## Chat (`/chat`)

| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| GET | `/chat/sessions` | Bearer | List user's chat sessions |
| GET | `/chat/sessions/{id}` | Bearer | Get session with messages |
| DELETE | `/chat/sessions/{id}` | Bearer | Delete a session |
| POST | `/chat/message` | Bearer | Send message, get AI reply |

**POST `/chat/message` body:**
```json
{
  "message": "How many leave days do I have?",
  "session_id": null,
  "language": "en"
}
```

---

## FAQ Knowledge Base (`/faqs`)

| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| GET | `/faqs` | Bearer | List FAQs (filter: category, language, search) |
| GET | `/faqs/categories` | Bearer | List FAQ categories |
| GET | `/faqs/{id}` | Bearer | Get single FAQ |
| POST | `/faqs` | Admin | Create FAQ |
| PUT | `/faqs/{id}` | Admin | Update FAQ |
| DELETE | `/faqs/{id}` | Admin | Deactivate FAQ |

---

## Leave & Benefits (`/leave`)

| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| GET | `/leave/balance` | Bearer | Get employee leave balances |
| GET | `/leave/policies` | Bearer | Leave policy FAQs |
| GET | `/leave/benefits` | Bearer | Benefits & reimbursement FAQs |

---

## Payroll (`/payroll`)

| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| GET | `/payroll/faqs` | Bearer | Payroll FAQs (filter: language, search) |

---

## Admin (`/admin`)

| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| GET | `/admin/stats` | Admin | Dashboard statistics |
| GET | `/admin/users` | Admin | List users |

---

## Health

| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| GET | `/health` | No | Health check |
