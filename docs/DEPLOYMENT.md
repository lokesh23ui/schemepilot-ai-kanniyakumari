# Deployment Guide — SchemePilot AI

SchemePilot AI is structured for independent production hosting across **Neon (PostgreSQL)**, **Render (FastAPI Backend)**, and **Netlify (React/Vite Frontend)**.

## 1. Neon PostgreSQL Setup
1. Create a Neon project and database `schemepilot`.
2. Copy the **pooled** connection string for `DATABASE_URL` and **direct** connection string for `DIRECT_DATABASE_URL` (for Alembic migrations).
3. Ensure `sslmode=require` is included.

## 2. Render Backend Setup (`render.yaml`)
- **Root Directory:** `backend`
- **Runtime:** Python 3
- **Build Command:** `pip install -r requirements.txt`
- **Start Command:** `alembic upgrade head && python -m app.db.seed && uvicorn app.main:app --host 0.0.0.0 --port $PORT`
- **Health Check Path:** `/health`
- **Environment Variables:**
  - `APP_ENV=production`
  - `DEMO_MODE=true`
  - `DATABASE_URL=<Neon Pooled URL>`
  - `DIRECT_DATABASE_URL=<Neon Direct URL>`
  - `JWT_SECRET=<Random 32+ char secret>`
  - `FRONTEND_ORIGIN=<Netlify HTTPS URL>`
  - `GEMINI_API_KEY=<Optional Gemini Key>`
  - `GEMINI_MODEL=gemini-2.5-flash`

## 3. Netlify Frontend Setup (`netlify.toml`)
- **Base Directory:** `frontend`
- **Build Command:** `npm run build`
- **Publish Directory:** `dist`
- **SPA Redirects:** Configured in `netlify.toml` (`/* -> /index.html 200`) so all 17 routes survive direct browser refresh.
- **Environment Variable:**
  - `VITE_API_BASE_URL=<Render HTTPS API URL>`
