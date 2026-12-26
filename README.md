# BingePulse

BingePulse is a full-stack web application built for tracking anime seasons, TV series, and upcoming movie releases without missing air dates.

---

## Why BingePulse Was Created

Many popular watchlist tracking platforms (such as Trakt VIP or TV Time premium) require paid monthly or yearly subscriptions to access features like release radar alerts, custom season views, and multi-source rating aggregations. BingePulse was developed as a custom, self-hosted, and 100% free solution to track media libraries without paying for external subscription services.

Key goals of BingePulse:
1. **Up Next Queue**: Instant access to released movies and freshly aired show/anime episodes ready to binge.
2. **Tracked Series & Anime Schedule**: Episode-by-episode watch progress with air date alignment and automated season mapping.
3. **Release Radar**: Real-time tracking for upcoming unreleased movies and returning seasons in production.
4. **Completed Library**: A curated showcase of fully finished movies and completed TV/anime series.
5. **Decoupled Architecture**: High-performance Next.js SPA frontend using React Query paired with a robust Django REST Framework backend on PostgreSQL with auto-updating Swagger documentation.

---

## TV Series & Anime Season Arrangement Logic

Tracking long-running TV series and anime often presents metadata challenges:
- TMDb (The Movie Database) frequently dumps all 24+, 48+, or 59+ episodes of an anime into a single monolithic Season 1 block.
- External databases sometimes list unannounced, unreleased, or placeholder future seasons (e.g., phantom Season 3 entries).

### How BingePulse Handles Episode & Season Mapping:
- **TMDb as Authoritative Source**: BingePulse uses TMDb as the master authority for valid episodes. Only episodes confirmed on TMDb are included, eliminating fake or unannounced future placeholder seasons.
- **TVMaze Season Partitioning**: BingePulse fetches TVMaze's official season and episode structures to map TMDb's episodes into their true individual seasons (Season 1, Season 2, etc.) and align accurate air dates.
- **Clean UI Navigation**: Episodes are cleanly grouped by season, enabling intuitive watch tracking and progress calculation.

---

## Key Features

- **Up Next Queue**: Automatically detects released movies and aired TV/anime episodes that you haven't watched yet.
- **Active Series & Anime Tracker**: Track episode watch state per season with built-in TVMaze season arrangement for long-running shows.
- **Release Radar**: Displays upcoming release dates for unreleased movies and upcoming TV/anime seasons.
- **Multi-Source Ratings**: Displays aggregated ratings from IMDb, Rotten Tomatoes, and Metacritic (via MDBList API).
- **Alerts & Notification Center**: In-app notifications, browser push alerts, and email digests before new episodes air.
- **Google OAuth & JWT Security**: Whitelist-based authentication with Google Sign-In and SimpleJWT access/refresh tokens.
- **Admin Whitelist Dashboard**: Admin controls to whitelist user emails, assign permissions (admin or user), and manage access.
- **Auto-Updating Swagger Documentation**: drf-spectacular generates OpenAPI 3.0 schemas dynamically every time the backend runs.

---

## Technology Stack & External APIs

### Frontend
- **Framework**: Next.js 15 (React 19, Client-Side SPA Architecture)
- **State & Data Fetching**: @tanstack/react-query (Caching, Mutations, Optimistic Updates)
- **Styling**: Vanilla CSS + Tailwind CSS with custom HSL tokenized design system (Glassmorphism, Dark Mode)
- **Icons & UI Feedback**: Lucide Icons, React Hot Toast, Custom Dialogs & Tooltips

### Backend
- **Framework**: Django 5 & Django REST Framework (DRF)
- **Database**: PostgreSQL (Production & Containerized) with auto-detection fallback to SQLite for local development
- **API Documentation**: drf-spectacular (Interactive Swagger UI & ReDoc)
- **Authentication**: djangorestframework-simplejwt + Google OAuth 2.0 Token Verification

### External APIs Integrated
- **TMDb API (The Movie Database)**: Media search, metadata, poster/backdrop/still image URLs, and episode schedules.
- **MDBList API**: Aggregated IMDb, Rotten Tomatoes, Metacritic, and Trakt ratings.
- **TVMaze API**: Air-date alignment and season structure mapping for anime and global TV shows.
- **Google OAuth 2.0 API**: User profile verification.

---

## Project Structure

```
django-bingepulse/
├── backend/
│   ├── api/
│   │   ├── models.py          # User, MediaItem, WatchState, EpisodeHistory, Notifications
│   │   ├── views.py           # DRF Views & ViewSets with OptionalJWT & Swagger decorators
│   │   ├── serializers.py     # Serializers with @extend_schema_field annotations
│   │   ├── services.py        # TMDb, MDBList & TVMaze Python service integrations
│   │   └── urls.py            # REST API Routes
│   ├── bingepulse_backend/    # Django Project Settings & Root URLs (/api/docs/)
│   ├── manage.py
│   ├── requirements.txt
│   └── Dockerfile
├── frontend/
│   ├── app/
│   │   ├── components/        # Header, SearchBar, MediaCard, SettingsDialog, etc.
│   │   ├── media/[id]/        # Detail view & MediaDetailSkeleton loader
│   │   ├── up-next/           # Up Next Queue page
│   │   ├── tracked-series/    # Active Series page
│   │   ├── completed/         # Completed titles page
│   │   ├── radar/             # Release Radar page
│   │   ├── admin/             # Admin Whitelist Dashboard
│   │   ├── notifications/     # Notification Center page
│   │   └── providers.tsx      # QueryClientProvider & AuthContext
│   ├── lib/
│   │   ├── api-client.ts      # Fetch client with JWT header injection & 401 handling
│   │   ├── hooks/             # Custom React Query hooks (useMediaList, useMediaDetail, etc.)
│   │   ├── types.ts           # TypeScript interfaces
│   │   └── date-utils.ts
│   ├── package.json
│   └── Dockerfile
├── docker-compose.yml
├── backend_api_documentation.md
└── README.md
```

---

## How to Run Locally

### Option 1: Quick Local Run (Without Docker)

#### 1. Backend Setup (Django)
```bash
# Move to backend directory
cd backend

# Create virtual environment (optional)
python -m venv venv
# On Windows: venv\Scripts\activate
# On Mac/Linux: source venv/bin/activate

# Install Python dependencies
pip install -r requirements.txt

# Run migrations
python manage.py migrate

# Start Django server
python manage.py runserver 8000
```
- **Backend URL**: [http://localhost:8000/api/](http://localhost:8000/api/)
- **Swagger Interactive UI**: [http://localhost:8000/api/docs/](http://localhost:8000/api/docs/)

#### 2. Frontend Setup (Next.js)
```bash
# Move to frontend directory
cd frontend

# Install dependencies
npm install

# Start Next.js dev server
npm run dev
```
- **Frontend App**: [http://localhost:3000](http://localhost:3000)

---

### Option 2: Docker & Docker Compose (Recommended)

Run the entire stack (PostgreSQL, Django Backend, Next.js Frontend) with a single command:

```bash
docker-compose up --build
```

- **Next.js Web App**: [http://localhost:3000](http://localhost:3000)
- **Django REST API & Swagger UI**: [http://localhost:8000/api/docs/](http://localhost:8000/api/docs/)
- **PostgreSQL Database**: Port `5432`

To stop the containers:
```bash
docker-compose down
```

---

## Environment Variables

### Backend (`backend/.env`)
Copy `backend/.env.example` to `backend/.env` and fill in your own values. Docker and Django both read it. Never commit it.
```ini
SECRET_KEY="your-django-secret-key"
DEBUG="True"
ALLOWED_HOSTS="localhost,127.0.0.1,*"

# Admin Account Configuration
ADMIN_EMAIL="admin@example.com"
ADMIN_NAME="Admin User"

# PostgreSQL Database Configuration
POSTGRES_DB="bingepulse_db"
POSTGRES_USER="postgres"
POSTGRES_PASSWORD="postgrespassword"
POSTGRES_HOST="localhost"
POSTGRES_PORT="5432"

# Google OAuth Credentials
GOOGLE_CLIENT_ID="your_google_client_id"

# External Entertainment APIs
TMDB_API_KEY="your_tmdb_api_key"
MDBLIST_API_KEY="your_mdblist_api_key"
TVMAZE_API_KEY="your_tvmaze_api_key"
```

### Frontend (`frontend/.env.local`)
```ini
NEXT_PUBLIC_API_BASE_URL="http://localhost:8000/api"

# Set to "true" to display TMDb IDs on media cards and search results for debugging
NEXT_PUBLIC_SHOW_TMDB_ID="true"

NEXT_PUBLIC_GOOGLE_CLIENT_ID="your_google_client_id"
```

---

## API Documentation & Swagger UI

BingePulse features interactive OpenAPI 3.0 documentation via `drf-spectacular`:

- **Swagger UI**: [http://localhost:8000/api/docs/](http://localhost:8000/api/docs/)
- **ReDoc UI**: [http://localhost:8000/api/redoc/](http://localhost:8000/api/redoc/)
- **Complete Endpoint Specifications**: See [backend_api_documentation.md](file:///c:/Users/MIGISHA/Documents/Projects/django-bingepulse/backend_api_documentation.md) for request/response payloads.

---

## Author

Developed by **MIGISHA Yvan**.
