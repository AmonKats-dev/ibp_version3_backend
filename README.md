# Integrated Bank of Projects (IBP) API

## How to install and run on local machine

### Installation

```bash
rm -rf .venv
virtualenv -p python3 .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### Running on local machine

```bash
source .venv/bin/activate
export FLASK_ENV=development
flask run
```

OR

```
FLASK_DEBUG=1 python -m flask run
```

OR

```
FLASK_ENV=development flask run
```

### Database Migration

To run existing migrations run

```bash
flask db upgrade
```

To create new migrations based on changes in database run

```bash
flask db migrate
```

### Task Queue

To run celery as a worker run

```bash
celery worker -A celery_worker.celery --loglevel=info
```

To monitor queue run

```bash
celery -A celery_worker.celery flower
```

and visit `http://localhost:5555`

### Connecting to the Vercel frontend

The API allows requests from **https://ibp-frontend-v3.vercel.app** (CORS is configured in `app/__init__.py`, `app/core/base_controller.py`, and `app/rest/v1/user/resource.py`).

**Production backend:** `https://ibpversion3backend-production.up.railway.app`

**API base path:** all endpoints are under `/api/v1` (e.g. login is `/api/v1/auth/login`).  
The frontend base URL must include `/api/v1` or each path must, e.g. `https://ibpversion3backend-production.up.railway.app/api/v1`.

To connect the frontend:

1. **In the Vercel project** for [ibp-frontend-v3](https://ibp-frontend-v3.vercel.app):
   - **Settings → Environment Variables**
   - Set the API base URL (e.g. `VITE_API_URL`, `REACT_APP_API_URL`, `NEXT_PUBLIC_API_URL`) to:
     ```
     https://ibpversion3backend-production.up.railway.app/api/v1
     ```
     (so that `auth/login` becomes `.../api/v1/auth/login`)
   - Redeploy the frontend so the new variable is used.

2. **Redeploy the backend** on Railway after CORS/preflight changes so OPTIONS preflight is handled.

3. **Railway environment variables** (required for production): In the Railway service, set:
   - **`DATABASE_URL`** – MySQL URL from the Railway MySQL plugin (e.g. `mysql://user:pass@host:port/db`). The app also accepts **`MYSQL_URL`**.
   - Optionally **`REDIS_URL`** or **`CELERY_BROKER_URL`** / **`CELERY_RESULT_BACKEND`** if you use Celery; otherwise defaults to `redis://localhost:6379/0` (Celery may fail at runtime if Redis is not available).
   - Optionally **`LOG_LEVEL`**, **`JWT_EXPIRATION`**, **`APP_ENV`**.

**Verify CORS from the terminal and start** (after deploy):
```bash
curl -s -D - -X OPTIONS -H "Origin: https://ibp-frontend-v3.vercel.app" -H "Access-Control-Request-Method: POST" -H "Access-Control-Request-Headers: Content-Type" "https://ibpversion3backend-production.up.railway.app/api/v1/auth/login" -o /dev/null
```
You should see `Access-Control-Allow-Origin: https://ibp-frontend-v3.vercel.app` in the response headers. If not, the OPTIONS request may not be reaching the Flask app (check Railway logs and that the service is running).
