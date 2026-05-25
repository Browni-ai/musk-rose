# Musk & Rose

Pre-marriage question sessions for two — FastAPI backend, MongoDB (`musk&rose` database, `muskrose` collection), single-page frontend served from the same Render service.

## Local setup

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
# Edit .env with your MongoDB URI and optional ANTHROPIC_API_KEY
uvicorn app.main:app --reload --port 8000
```

Open http://localhost:8000

## Render deploy

1. Push this repo to GitHub.
2. Create a **Web Service** on Render (Docker) or connect `render.yaml`.
3. Set environment variables:
   - `MONGODB_URI` — Atlas connection string (rotate credentials; never commit)
   - `MONGODB_DBNAME` — `musk&rose`
   - `MONGODB_COLLECTION` — `muskrose`
   - `ANTHROPIC_API_KEY` — optional, for AI follow-up questions
   - `CORS_ORIGINS` — `*` or your Render URL
4. In Atlas → **Network Access**, allow `0.0.0.0/0` (or Render’s IPs) so the app can reach MongoDB.
5. Set `CORS_ORIGINS` to `https://musk-rose.onrender.com` (or `*` for testing). CORS does **not** fix 502 errors — same-origin deploy does not need it for normal use.

### 502 Bad Gateway on Render

Usually **not** CORS. Check:

1. **`MONGODB_URI`** is set in Render Environment (correct Atlas user/password).
2. **Atlas Network Access** allows connections from anywhere (`0.0.0.0/0`) while testing.
3. Redeploy after env changes. Logs should show `Uvicorn running on http://0.0.0.0:10000` (Render sets `PORT` automatically).
4. Health check: `https://musk-rose.onrender.com/api/v1/health` should return JSON (not 502).

## API (v1)

| Method | Path | Description |
|--------|------|-------------|
| GET | `/api/v1/health` | Health + DB ping |
| POST | `/api/v1/sessions` | Create session |
| POST | `/api/v1/sessions/{code}/join` | Partner joins (separate device) |
| GET | `/api/v1/sessions/{code}` | Poll session state |
| PATCH | `/api/v1/sessions/{code}` | Update phase, idx, sdPhase, etc. |
| PUT | `/api/v1/sessions/{code}/answers/{idx}` | Submit answers |
| PUT | `/api/v1/sessions/{code}/notes/{idx}` | Discussion note |
| PUT | `/api/v1/sessions/{code}/bookmarks/{idx}` | Bookmark |
| POST | `/api/v1/sessions/{code}/history` | Append history entry |
| PUT | `/api/v1/sessions/{code}/history` | Replace full history |
| POST | `/api/v1/sessions/{code}/ai/{idx}` | AI follow-up (server-side key) |
| POST | `/api/v1/sessions/{code}/leave` | Leave room (`{ "role": "A" \| "B" }`) |
| GET | `/api/v1/sessions/{code}?role=A` | Poll + update `lastSeen` heartbeat |

Frontend is served at `/` from `Musk&Rose.html`.
