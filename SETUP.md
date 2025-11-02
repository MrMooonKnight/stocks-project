# Setup Guide

This guide will help you set up the Pakistani Investment Management Platform for local development.

## Prerequisites

- Node.js 18+ and npm
- Python 3.11+
- PostgreSQL 14+
- MongoDB 6+
- Redis (for Celery)
- Docker & Docker Compose (optional, recommended)

## Quick Start with Docker

1. **Start infrastructure services:**
```bash
docker-compose up -d
```

This will start PostgreSQL, MongoDB, and Redis.

2. **Set up Backend (Portfolio Service):**

```bash
cd backend/portfolio-service
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt

# Set up environment variables
cp .env.example .env
# Edit .env with your settings

# Run migrations
python manage.py makemigrations
python manage.py migrate

# Create superuser (optional)
python manage.py createsuperuser

# Start Django server
python manage.py runserver
```

3. **Set up Frontend:**

```bash
cd frontend
npm install

# Set up environment variables
cp .env.example .env.local
# Edit .env.local with your Firebase credentials

# Start development server
npm run dev
```

4. **Set up Real-Time Service:**

```bash
cd backend/realtime-service
npm install

# Set up environment variables
cp .env.example .env
# Edit .env with your PSX API credentials

# Start WebSocket server
npm run dev
```

5. **Set up Data Ingestion Service:**

```bash
cd backend/ingestion-service
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# Set up environment variables
cp .env.example .env
# Edit .env with your API keys

# Run ingestion tasks (manual or via Celery)
python -m ingestion.tasks
```

## Firebase Setup

1. Create a Firebase project at https://console.firebase.google.com/
2. Enable Authentication (Email/Password and other providers)
3. Generate a service account key:
   - Go to Project Settings > Service Accounts
   - Click "Generate New Private Key"
   - Save the JSON file
4. Update `FIREBASE_CREDENTIALS_PATH` in backend `.env`
5. Add Firebase config to frontend `.env.local`

## Database Setup

### PostgreSQL

The platform uses PostgreSQL as the primary database. After starting Docker Compose:

```bash
# Connect to PostgreSQL
psql -h localhost -U postgres -d investment_platform

# Or use Django migrations (recommended)
cd backend/portfolio-service
python manage.py migrate
```

### MongoDB

MongoDB is used for unstructured data. It will be automatically available after Docker Compose starts.

## Data Provider Setup

### PSX Data

You need to obtain an API key from an authorized PSX data redistributor:
- Capital Stake: https://www.capitalstake.com/
- Mettis Global: https://mettisglobal.com/

Update `PSX_API_URL` and `PSX_API_KEY` in `backend/realtime-service/.env`.

### Gold Prices

Update `GOLD_API_KEY` in `backend/ingestion-service/.env` with your RapidAPI key for Gold Prices Pakistan API.

## Running the Application

1. **Start all services:**
   - Backend API: `http://localhost:8000`
   - Frontend: `http://localhost:3000`
   - WebSocket: `ws://localhost:8080`

2. **Access the application:**
   - Open `http://localhost:3000` in your browser
   - Create an account or sign in with Firebase

## Development Notes

- Frontend hot-reloads automatically on code changes
- Backend requires manual restart after changes (or use `python manage.py runserver` with auto-reload)
- WebSocket service requires manual restart
- Data ingestion runs on schedule (configure via Celery Beat or cron)

## Troubleshooting

### Database Connection Issues
- Ensure PostgreSQL is running: `docker-compose ps`
- Check connection settings in `.env`
- Verify database exists: `docker-compose exec postgres psql -U postgres -l`

### Firebase Authentication Issues
- Verify Firebase credentials path is correct
- Check that Firebase project has Authentication enabled
- Ensure frontend Firebase config matches your project

### Port Conflicts
- Change ports in `.env` files if default ports are in use
- Update `CORS_ALLOWED_ORIGINS` if frontend runs on different port

## Next Steps

- Populate database with initial asset data (stocks, mutual funds)
- Configure scheduled data ingestion tasks
- Set up production environment variables
- Configure monitoring and logging



