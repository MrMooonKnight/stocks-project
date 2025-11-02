# Pakistani Investment Management Platform

A comprehensive, unified investment management platform for Pakistani retail and institutional investors to track and analyze diverse investment portfolios including PSX equities, mutual funds, and gold.

## Architecture Overview

### Frontend
- **Framework**: Next.js 14+ with TypeScript
- **UI Library**: ShadCN/UI with Tailwind CSS
- **State Management**: Zustand (client state), React Query (server state)
- **Charts**: TradingView Lightweight Charts
- **Animations**: Framer Motion

### Backend Microservices
- **Auth Service**: Django REST Framework + Firebase Authentication
- **Portfolio Service**: Django REST Framework (core business logic)
- **Real-Time Service**: Node.js + WebSocket (live market data)
- **Data Ingestion Service**: Python/Django (ETL pipelines)
- **Reporting Service**: Django (PDF/Excel generation)

### Databases
- **PostgreSQL**: Primary relational database
- **MongoDB**: Secondary database for unstructured data (news, social media)

## Project Structure

```
.
├── frontend/              # Next.js application
├── backend/
│   ├── auth-service/      # Django authentication service
│   ├── portfolio-service/ # Django portfolio & analytics service
│   ├── realtime-service/  # Node.js WebSocket service
│   ├── ingestion-service/ # Python data ingestion pipelines
│   └── reporting-service/ # Django reporting service
├── shared/                # Shared utilities and types
└── docker-compose.yml     # Local development setup
```

## Getting Started

### Prerequisites
- Node.js 18+
- Python 3.11+
- PostgreSQL 14+
- MongoDB 6+
- Docker & Docker Compose (optional)

### Installation

1. Clone the repository
2. Install frontend dependencies:
```bash
cd frontend
npm install
```

3. Install backend dependencies:
```bash
cd backend/portfolio-service
pip install -r requirements.txt
```

4. Set up environment variables (see `.env.example` files)

5. Run database migrations:
```bash
cd backend/portfolio-service
python manage.py migrate
```

6. Start development servers:
```bash
# Frontend
cd frontend
npm run dev

# Backend (each service separately)
cd backend/portfolio-service
python manage.py runserver
```

## Key Features

- ✅ Multi-Portfolio Management
- ✅ Real-time PSX Stock Tracking
- ✅ Mutual Fund Tracking (MUFAP data)
- ✅ Gold Price Tracking
- ✅ Advanced Analytics (Volatility, Sharpe Ratio)
- ✅ Pakistan-specific Capital Gains Tax Calculator
- ✅ Zakat Calculation Module
- 🚧 AI Advisor & Sentiment Analysis (Future)

## Data Sources

- **PSX Data**: Authorized redistributor API (Capital Stake / Mettis Global)
- **Mutual Funds**: MUFAP website (custom ETL pipeline)
- **Gold Prices**: Gold Prices Pakistan API + fallback scrapers
- **Forex**: State Bank of Pakistan + Open Exchange Rates API

## License

Proprietary - All rights reserved



