# HR FAQ Chatbot – AI-Powered Employee Support

An intelligent HR chatbot that lets employees ask HR-related questions in natural language (English & Hindi) and receive AI-generated answers grounded in your company HR knowledge base.

![Tech Stack](https://img.shields.io/badge/React-18-blue) ![FastAPI](https://img.shields.io/badge/FastAPI-0.115-green) ![OpenAI](https://img.shields.io/badge/OpenAI-RAG-orange)

## Features

- **Conversational Chat** – Real-time AI chat with typing animation and session history
- **HR Knowledge Base** – CRUD FAQ management for admins (6 categories)
- **RAG AI Engine** – Retrieval-augmented generation with OpenAI embeddings + GPT
- **Leave & Benefits** – Leave balance display and policy FAQs
- **Payroll FAQ** – Salary, payslip, and tax guidance
- **Multi-language** – English + Hindi with language switcher
- **Admin Dashboard** – Stats, FAQ management, user list
- **Dark/Light Mode** – Theme toggle
- **JWT Authentication** – Role-based access (employee / admin)

## Project Structure

```
HR-BOT/
├── backend/
│   ├── app/
│   │   ├── main.py           # FastAPI entry point
│   │   ├── config.py         # Settings
│   │   ├── database.py       # SQLAlchemy setup
│   │   ├── models/           # DB models
│   │   ├── schemas/          # Pydantic schemas
│   │   ├── routes/           # API endpoints
│   │   ├── services/         # AI engine & retrieval
│   │   └── utils/            # Auth helpers
│   ├── seed_data.py          # Sample data seeder
│   ├── requirements.txt
│   └── .env.example
├── frontend/
│   ├── src/
│   │   ├── components/       # Reusable UI
│   │   ├── pages/            # Route pages
│   │   ├── context/          # Auth & theme
│   │   └── services/         # API client
│   └── package.json
├── docs/
│   ├── ER_DIAGRAM.md
│   ├── API_ROUTES.md
│   ├── DEPLOYMENT.md
│   └── SAMPLE_QUERIES.md
└── README.md
```

## Prerequisites

- **Python 3.10+**
- **Node.js 18+**
- **OpenAI API key** (optional – app works with keyword fallback without it)

---

## Quick Start (VS Code / Cursor)

### Step 1: Clone / Open Project

Open the `HR-BOT` folder in VS Code or Cursor.

### Step 2: Backend Setup

Open a terminal in the project root:

```powershell
# Navigate to backend
cd backend

# Create virtual environment
python -m venv venv

# Activate (Windows PowerShell)
.\venv\Scripts\Activate.ps1

# Install dependencies
pip install -r requirements.txt

# Copy environment file
copy .env.example .env

# Edit .env and add your OPENAI_API_KEY (optional but recommended)
# notepad .env

# Seed database with sample users & FAQs
python seed_data.py

# Start backend server
uvicorn app.main:app --reload --port 8000
```

Backend runs at: **http://localhost:8000**  
API docs: **http://localhost:8000/docs**

### Step 3: Frontend Setup

Open a **second terminal**:

```powershell
# Navigate to frontend
cd frontend

# Install dependencies
npm install

# Copy environment file
copy .env.example .env

# Start dev server
npm run dev
```

Frontend runs at: **http://localhost:5173**

### Step 4: Login

| Role | Email | Password |
|------|-------|----------|
| Employee | employee@company.com | employee123 |
| Admin | admin@company.com | admin123 |

---

## Environment Variables

### Backend (`backend/.env`)

| Variable | Description | Default |
|----------|-------------|---------|
| `SECRET_KEY` | JWT signing key | (change in production) |
| `DATABASE_URL` | SQLite or MySQL URL | `sqlite:///./hr_chatbot.db` |
| `OPENAI_API_KEY` | OpenAI API key | (empty = keyword fallback) |
| `OPENAI_MODEL` | Chat model | `gpt-4o-mini` |
| `FRONTEND_URL` | CORS origin | `http://localhost:5173` |

### Frontend (`frontend/.env`)

| Variable | Description |
|----------|-------------|
| `VITE_API_URL` | Backend API base URL |

---

## API Overview

See [docs/API_ROUTES.md](docs/API_ROUTES.md) for full documentation.

| Module | Prefix | Description |
|--------|--------|-------------|
| Auth | `/api/auth` | Login, register, profile |
| Chat | `/api/chat` | Send messages, sessions |
| FAQ | `/api/faqs` | Knowledge base CRUD |
| Leave | `/api/leave` | Balance & policies |
| Payroll | `/api/payroll` | Payroll FAQs |
| Admin | `/api/admin` | Dashboard stats |

---

## AI Integration

The app uses **Retrieval-Augmented Generation (RAG)**:

1. User question is embedded via OpenAI `text-embedding-3-small`
2. Top matching FAQs are retrieved by cosine similarity
3. Context + conversation history is sent to GPT for a grounded answer
4. If no API key is set, keyword matching + direct FAQ answers are used as fallback

---

## Database

- **Default**: SQLite (`hr_chatbot.db` in backend folder)
- **Production**: Switch `DATABASE_URL` to MySQL or PostgreSQL

ER diagram: [docs/ER_DIAGRAM.md](docs/ER_DIAGRAM.md)

---

## Sample Data

Running `python seed_data.py` creates:

- 17 HR FAQs across 6 categories (English + Hindi)
- Demo employee with leave balances (annual: 13 remaining, sick: 8, casual: 4)
- Admin and employee accounts

Sample chat queries: [docs/SAMPLE_QUERIES.md](docs/SAMPLE_QUERIES.md)

---

## Deployment

See [docs/DEPLOYMENT.md](docs/DEPLOYMENT.md) for production deployment on Render, Vercel, Docker, or VPS.

---

## Troubleshooting

| Issue | Solution |
|-------|----------|
| `ModuleNotFoundError: app` | Run uvicorn from `backend/` folder |
| CORS errors | Check `FRONTEND_URL` in backend `.env` |
| AI not responding smartly | Add `OPENAI_API_KEY` to `.env` and re-run seed |
| Login fails | Run `python seed_data.py` again |
| Port 8000 in use | Use `--port 8001` and update `VITE_API_URL` |

---

## License

MIT – Free for educational and commercial use.
