# 🎯 LearnTrack — Learning Goals Tracker (Django + PostgreSQL)

A small Django application where every user tracks the **topics they want to learn**.
Each goal has a **topic, description, target date and progress status**. Users sign up,
log in and manage **only their own** goals. Changes are audited with signals, a
per-user progress summary is cached, and everything is backed by PostgreSQL.

> Written to be **simple and easy to explain**. Every design decision is described in
> plain language, and an analogy is used where it helps.

---

## 1. What was built (requirement → where it lives)

| Requirement | Where it lives |
|---|---|
| Goal with topic, description, target date, status | [models.py](file:///c:/Users/Parvej/Desktop/django_project/goals/models.py) (`Goal`) |
| Sign up / log in / log out | [views.py](file:///c:/Users/Parvej/Desktop/django_project/goals/views.py), [core/urls.py](file:///c:/Users/Parvej/Desktop/django_project/core/urls.py) |
| Create / view / edit / delete **own** goals only | [views.py](file:///c:/Users/Parvej/Desktop/django_project/goals/views.py) (`_get_user_goal_or_404`) |
| Topic name validation | [validators.py](file:///c:/Users/Parvej/Desktop/django_project/goals/validators.py) |
| Success / error messages | Django `messages` framework + [base.html](file:///c:/Users/Parvej/Desktop/django_project/templates/base.html) |
| Shared templates, loops, conditions, status counts, overdue labels, empty states | [templates/](file:///c:/Users/Parvej/Desktop/django_project/templates) |
| Record goal changes with **signals** | [signals.py](file:///c:/Users/Parvej/Desktop/django_project/goals/signals.py) |
| Cache a **user-specific** progress summary with refresh | [cache_utils.py](file:///c:/Users/Parvej/Desktop/django_project/goals/cache_utils.py) |
| PostgreSQL + migrations + ORM | [settings.py](file:///c:/Users/Parvej/Desktop/django_project/core/settings.py), [migrations/](file:///c:/Users/Parvej/Desktop/django_project/goals/migrations) |
| Models registered in Django admin | [admin.py](file:///c:/Users/Parvej/Desktop/django_project/goals/admin.py) |
| Simple JSON summary endpoint | `GET /summary/` → [views.py](file:///c:/Users/Parvej/Desktop/django_project/goals/views.py) |
| CSRF protection on POST forms | `{% csrf_token %}` in every template form |
| Secrets outside source code | `.env` (git-ignored) + `.env.example` |
| Dockerfile + deploy Compose with persistent DB volume | [Dockerfile](file:///c:/Users/Parvej/Desktop/django_project/Dockerfile), [docker-compose.yml](file:///c:/Users/Parvej/Desktop/django_project/docker-compose.yml), [docker-compose.deploy.yml](file:///c:/Users/Parvej/Desktop/django_project/docker-compose.deploy.yml) |
| Git | repository initialised in the project root |
| Setup docs + flow / HTTP / DB / SQL explanations | this README |

---

## 2. Tech stack

- **Python 3.13**, **Django 5.1**
- **PostgreSQL 16** (via `psycopg` 3)
- **python-dotenv** for secrets, **WhiteNoise** to serve static files, **Gunicorn** as the app server
- **Docker** + **Docker Compose** for packaging and deployment

---

## 3. Project structure

```
django_project/
├── manage.py
├── requirements.txt
├── .env / .env.example          # secrets live here, .env is NOT committed
├── Dockerfile
├── docker-compose.yml           # dev stack (build + Postgres volume)
├── docker-compose.deploy.yml    # deploy stack (uses the published image)
├── core/                        # project configuration
│   ├── settings.py              # reads everything from .env
│   └── urls.py                  # admin + auth + includes goals.urls
├── goals/                       # the application
│   ├── models.py                # Goal, GoalChangeLog
│   ├── validators.py            # validate_topic_name
│   ├── forms.py                 # SignUpForm, GoalForm
│   ├── views.py                 # auth + CRUD + JSON summary
│   ├── urls.py
│   ├── signals.py               # audit log + cache refresh
│   ├── cache_utils.py           # per-user progress summary cache
│   ├── admin.py
│   ├── tests.py                 # 12 tests
│   └── migrations/
└── templates/                   # shared templates
    ├── base.html
    ├── registration/{login,signup}.html
    └── goals/{goal_list,goal_form,goal_detail,goal_delete_confirm}.html
```

---

## 4. Quick start

### Option A — Docker Compose (recommended, nothing to install but Docker)

```bash
# 1. Create your env file from the template
copy .env.example .env        # Windows
#    cp .env.example .env    # macOS / Linux

# 2. Build and start PostgreSQL + the app
docker compose up --build

# 3. (first time) create an admin account
docker compose exec web python manage.py createsuperuser

# 4. Open the app
#    http://localhost:8000
```

The database is stored in the **named volume `postgres_data`**, so your data
survives `docker compose down` / `up` and image rebuilds.

### Option B — Local virtual environment + PostgreSQL

```bash
# 1. Virtual environment
python -m venv venv
venv\Scripts\activate            # Windows
# source venv/bin/activate       # macOS / Linux

# 2. Dependencies
pip install -r requirements.txt

# 3. Environment
copy .env.example .env           # then edit POSTGRES_* to match your DB

# 4. Create the database + user in PostgreSQL (once)
#    psql -U postgres -c "CREATE USER goalsuser WITH PASSWORD 'goalspass';"
#    psql -U postgres -c "CREATE DATABASE goalsdb OWNER goalsuser;"

# 5. Migrate, create admin, run
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

> **Note on ports / a pre-existing PostgreSQL:** if you already have PostgreSQL on
> port `5432`, the dev compose file maps its own database to host port **5433**
> (`docker-compose.yml`). The web container still reaches it internally, so the app
> is unaffected. Change the mapping if you prefer another port.

---

## 5. Environment variables (`.env`)

Secrets are **never** hard-coded. `settings.py` reads them with `os.getenv(...)` and
falling back to safe development defaults.

| Variable | Purpose |
|---|---|
| `DJANGO_SECRET_KEY` | Django cryptographic key (signing, CSRF) |
| `DJANGO_DEBUG` | `True` for dev, `False` for production |
| `DJANGO_ALLOWED_HOSTS` | Comma-separated hostnames |
| `POSTGRES_DB` / `POSTGRES_USER` / `POSTGRES_PASSWORD` | Database name + credentials |
| `POSTGRES_HOST` / `POSTGRES_PORT` | `localhost` when running Django directly, `db` inside compose |
| `PROGRESS_SUMMARY_CACHE_TIMEOUT` | Seconds a cached summary lives (default 300) |
| `DJANGO_CSRF_TRUSTED_ORIGINS`, `DJANGO_SESSION_COOKIE_SECURE`, `DJANGO_CSRF_COOKIE_SECURE` | Production HTTPS hardening |
| `DOCKERHUB_USERNAME` | Namespace used when tagging/pushing the image |

`.env` is listed in `.gitignore`; only `.env.example` is committed.

---

## 6. URLs

| Method(s) | URL | View | What it does |
|---|---|---|---|
| GET | `/` | `goal-list` | Dashboard: your goals + progress summary |
| GET, POST | `/signup/` | `signup` | Register and auto-login |
| GET, POST | `/login/` | `LoginView` | Log in |
| POST | `/logout/` | `LogoutView` | Log out (POST only, CSRF-protected) |
| GET, POST | `/goals/new/` | `goal-create` | Create a goal |
| GET | `/goals/<id>/` | `goal-detail` | View one goal + change history |
| GET, POST | `/goals/<id>/edit/` | `goal-update` | Edit a goal |
| GET, POST | `/goals/<id>/delete/` | `goal-delete` | Confirm (GET) then delete (POST) |
| GET | `/summary/` | `summary_json` | JSON progress summary (login required) |
| GET | `/admin/` | Django admin | Manage data as staff |

---

## 7. How a request flows (browser ↔ server)

Think of the app as a **restaurant**:

- The **browser (frontend)** is the customer: it only *asks* and *shows*. It has no
  database access.
- **Django (backend)** is the kitchen: it owns the recipes (business logic) and the
  pantry (PostgreSQL). Nothing leaves the kitchen unless a view says so.
- The **URL router** is the waiter: it takes the request and finds the right view.

Step-by-step for `GET /goals/5/`:

```
Browser                Django (server)                          PostgreSQL
   │  GET /goals/5/          │                                      │
   ├────────────────────────►│ 1. URL router picks goal_detail      │
   │                         │ 2. AuthenticationMiddleware: who am I?│
   │                         │ 3. @login_required: logged in?       │
   │                         │    no → 302 redirect to /login/       │
   │                         │ 4. view runs a query ───────────────►│
   │                         │    SELECT ... WHERE id=5 AND user_id=?│
   │                         │◄──────────────── rows ───────────────┤
   │                         │ 5. render template with data          │
   │◄──── 200 HTML ──────────┤                                      │
   │   (browser draws page)  │                                      │
```

**Frontend vs backend roles**

- *Frontend* (templates + HTML/CSS): layout, loops, conditions, forms, showing
  messages. It receives already-prepared data and renders it. No secrets, no DB.
- *Backend* (Django): routing, authentication, permission checks (your goals only),
  validation, database queries, caching signals, and JSON APIs.

**Why this split matters:** the browser can never be trusted with the database, so
every rule (ownership, validation) is enforced on the server.

---

## 8. HTTP methods and status codes used

| Situation | Method | Status |
|---|---|---|
| Load the dashboard / a page | GET | **200 OK** |
| Follow "New goal" and open the form | GET | 200 |
| Submit a valid form | POST | **302 Found** (redirect, so refresh doesn't resubmit) |
| Submit an invalid form (e.g. bad topic) | POST | 200 (re-render form with errors) |
| Log out | POST | 302 → `/login/` |
| Not logged in but visiting a protected page | any | **302** → `/login/` |
| View/edit/delete **someone else's** goal id | any | **404 Not Found** |
| Missing CSRF token on a POST | POST | **403 Forbidden** |

> **Why 404 and not 403 for other people's goals?** Returning 404 avoids revealing that
> a goal with that id even exists. It is the safer, standard choice.

---

## 9. Authentication and ownership

- **Sign up:** `SignUpForm` (extends Django's `UserCreationForm`) validates the
  username, a unique email and the password rules, then logs the user straight in.
- **Log in / out:** Django's built-in `LoginView` / `LogoutView`. Since Django 5,
  logout must be a **POST** request — the button in `base.html` is a POST form with a
  CSRF token.
- **Ownership:** the helper `_get_user_goal_or_404(request, pk)` always filters by
  `user=request.user`. Because of that, a user physically cannot read or edit a goal
  that isn't theirs (it simply 404s). This is covered by tests.

---

## 10. Validation and messages

- **Topic validation** ([validators.py](file:///c:/Users/Parvej/Desktop/django_project/goals/validators.py)):
  at least 3 characters, must contain a letter/number, and only "reasonable"
  characters are allowed. The rule is attached to the model field, so it runs
  automatically in forms **and** in the admin.
- **Messages:** after each action the view calls `messages.success(...)` or
  `messages.error(...)`. `base.html` loops over `messages` and renders a coloured
  banner. Invalid submissions also re-render the form with per-field error lists.

---

## 11. Signals and the audit trail

Two receivers in [signals.py](file:///c:/Users/Parvej/Desktop/django_project/goals/signals.py):

- `post_save` on `Goal` → writes a `GoalChangeLog` row (`created` or `updated`)
  and **invalidates the owner's cached summary**.
- `post_delete` on `Goal` → writes a `deleted` row (keeping a topic snapshot so the
  log stays readable even after the goal is gone) and invalidates the cache.

The log is visible on the goal detail page and in the admin (read-only).

---

## 12. Caching the progress summary

The dashboard needs counts (total / per status / overdue / % complete). Computing
them is a few SQL aggregates — cheap, but pointless to repeat on every page load.

[cache_utils.py](file:///c:/Users/Parvej/Desktop/django_project/goals/cache_utils.py) stores
the summary under the key `progress_summary:user:<id>` (so it is **per user**).

**Refresh behaviour:**
1. **On read** — if the key is missing, compute from the DB and store it for
   `PROGRESS_SUMMARY_CACHE_TIMEOUT` seconds.
2. **On write** — every goal create/update/delete invalidates that user's key via the
   signals above, so the next request recomputes fresh numbers.

Result: read-only browsing is served from cache, yet users always see up-to-date
numbers right after they change something.

(LocMemCache is per-process and ideal for one container. To scale horizontally,
swap the `CACHES` backend for Redis — one line in `settings.py`.)

---

## 13. JSON summary endpoint

```bash
# Log in first in the browser; then (session cookie required):
curl -b cookies.txt http://localhost:8000/summary/
```

```json
{
  "user": "alice",
  "total": 5,
  "not_started": 1,
  "in_progress": 2,
  "completed": 2,
  "overdue": 1,
  "completion_percent": 40,
  "generated_at": "2026-11-28T10:00:00+00:00"
}
```

---

## 14. Django admin

`/admin/` (staff only) exposes both models:

- **Goal** — full CRUD with filters (status, date), search and an "Overdue?" column.
- **GoalChangeLog** — **read-only** (an audit trail written by signals, not by hand).

---

## 15. Database: keys, relationships and SQL

### Tables and keys

| Table | Primary key | Foreign keys | Indexes |
|---|---|---|---|
| `goals_goal` | `id` (bigint) | `user_id → auth_user(id)` (CASCADE) | `(user_id, status)` |
| `goals_goalchangelog` | `id` (bigint) | `goal_id → goals_goal(id)` (SET NULL), `user_id → auth_user(id)` (CASCADE) | — |

**Key types explained**

- **Primary key** = the unique id of each row (`id`).
- **Foreign key** = a pointer to a row in another table. `goals_goal.user_id` says
  "this goal belongs to that user".
- **ON DELETE CASCADE** = delete the user → their goals go too.
  **ON DELETE SET NULL** = delete a goal → its log rows stay, with `goal_id` set to NULL
  (the topic snapshot keeps them readable).

### The ORM vs raw SQL

The ORM builds parameterised SQL — you write Python, Django writes the SQL safely
(no string concatenation, no SQL injection).

| Task | ORM (what the code uses) | Equivalent SQL |
|---|---|---|
| Create | `Goal.objects.create(user=u, topic="Django", ...)` | `INSERT INTO goals_goal (user_id, topic, ...) VALUES (1,'Django',...) RETURNING id;` |
| Read all mine | `Goal.objects.filter(user=u)` | `SELECT * FROM goals_goal WHERE user_id = 1;` |
| Read one of mine | `get_object_or_404(Goal, pk=5, user=u)` | `SELECT * FROM goals_goal WHERE id=5 AND user_id=1;` |
| Update | `goal.status = "completed"; goal.save()` | `UPDATE goals_goal SET status='completed' WHERE id=5;` |
| Delete | `goal.delete()` | `DELETE FROM goals_goal WHERE id=5;` |
| Count by status | `Goal.objects.filter(user=u).aggregate(...)` | `SELECT status, COUNT(*) FROM goals_goal WHERE user_id=1 GROUP BY status;` |
| Overdue count | `.filter(target_date__lt=today).exclude(status='completed').count()` | `SELECT COUNT(*) FROM goals_goal WHERE user_id=1 AND target_date < CURRENT_DATE AND status <> 'completed';` |

### A few raw SQL commands to try (psql)

```sql
-- list tables
\dt
-- describe a table
\d goals_goal

-- all goals of user 1
SELECT id, topic, status, target_date FROM goals_goal WHERE user_id = 1;

-- status counts for user 1
SELECT status, COUNT(*) FROM goals_goal WHERE user_id = 1 GROUP BY status;

-- join goals with their owners
SELECT g.topic, u.username
FROM goals_goal g
JOIN auth_user u ON u.id = g.user_id;

-- overdue goals
SELECT topic, target_date
FROM goals_goal
WHERE target_date < CURRENT_DATE AND status <> 'completed';
```

---

## 16. Docker and publishing to Docker Hub

### Build & publish

```bash
# 1. Log in to Docker Hub
docker login

# 2. Build and tag (replace with your namespace)
docker build -t yourdockerhubuser/learntrack:latest .
# also tag a version if you like:
docker tag yourdockerhubuser/learntrack:latest yourdockerhubuser/learntrack:1.0

# 3. Push
docker push yourdockerhubuser/learntrack:latest
docker push yourdockerhubuser/learntrack:1.0
```

> Set `DOCKERHUB_USERNAME` in `.env` so `docker compose push` uses the right image name.
> (Publishing requires *your* Docker Hub credentials — run the three commands above.)

### Run the published image (no source, no build)

```bash
docker compose -f docker-compose.deploy.yml up -d
```

The deploy file pulls `yourdockerhubuser/learntrack:latest` and keeps the database in the
named volume `postgres_data` (**persistent storage**). The `web` command runs
`migrate` then Gunicorn on port 8000; put a reverse proxy / TLS terminator in front.

---

## 17. Tests

```bash
python manage.py test
```

12 tests cover: overdue logic, topic validation, signup/login, login-required,
ownership isolation (404 on other people's goals), signal audit logging, cache
invalidation, and the JSON endpoint. All pass.

---

## 18. Troubleshooting

| Symptom | Fix |
|---|---|
| `password authentication failed` | Check `POSTGRES_*` in `.env`; for a direct run set `POSTGRES_HOST=localhost`. |
| `connection refused` on migrate | Database not up yet — start it (`docker compose up -d db`) and retry. |
| Port 5432 already in use | A local PostgreSQL exists; the dev compose maps its DB to 5433. |
| Port 8000 already in use | Change the `web` port mapping in the compose file. |
| Static files (admin CSS) missing | Run `python manage.py collectstatic` (WhiteNoise serves them). |
| `403 CSRF verification failed` | Make sure the form includes `{% csrf_token %}`. |
