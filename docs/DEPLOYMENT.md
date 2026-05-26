# Deployment Instructions

## Backend (FastAPI)

### Option A: Render / Railway

1. Push code to GitHub
2. Create a new Web Service
3. Build command: `pip install -r backend/requirements.txt`
4. Start command: `cd backend && uvicorn app.main:app --host 0.0.0.0 --port $PORT`
5. Set environment variables:
   - `SECRET_KEY` (generate a strong random string)
   - `OPENAI_API_KEY`
   - `DATABASE_URL` (use PostgreSQL or MySQL in production)
   - `FRONTEND_URL` (your frontend domain)

### Option B: Docker

```dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY backend/requirements.txt .
RUN pip install -r requirements.txt
COPY backend/ .
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

### Option C: VPS (Ubuntu)

```bash
sudo apt update && sudo apt install python3-pip nginx
cd /var/www/hr-bot/backend
python3 -m venv venv && source venv/bin/activate
pip install -r requirements.txt
# Use gunicorn + systemd for production
gunicorn app.main:app -w 4 -k uvicorn.workers.UvicornWorker -b 0.0.0.0:8000
```

---

## Frontend (React + Vite)

### Vercel / Netlify

1. Connect GitHub repo
2. Root directory: `frontend`
3. Build command: `npm run build`
4. Output directory: `dist`
5. Environment variable: `VITE_API_URL=https://your-api.com/api`

### Static hosting (Nginx)

```bash
cd frontend && npm run build
# Copy dist/ to /var/www/html
```

---

## Database (Production)

Switch from SQLite to PostgreSQL or MySQL:

```env
# PostgreSQL
DATABASE_URL=postgresql://user:password@host:5432/hr_chatbot

# MySQL
DATABASE_URL=mysql+pymysql://user:password@host:3306/hr_chatbot
```

Install driver: `pip install psycopg2-binary` or `pip install pymysql`

---

## Security Checklist

- [ ] Change `SECRET_KEY` to a cryptographically random value
- [ ] Use HTTPS in production
- [ ] Restrict CORS `FRONTEND_URL` to your domain only
- [ ] Never commit `.env` files
- [ ] Use environment secrets in CI/CD
- [ ] Rate-limit chat endpoints in production
