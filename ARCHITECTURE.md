# Architecture Documentation

## System Overview

The Pakistani Investment Management Platform is built as a modern, microservices-based application designed to provide unified portfolio tracking for Pakistani investors across multiple asset classes (PSX stocks, mutual funds, and gold).

## Technology Stack

### Frontend
- **Framework**: Next.js 14+ with TypeScript
- **UI Components**: ShadCN/UI + Tailwind CSS
- **State Management**: 
  - Zustand (client-side state)
  - React Query / TanStack Query (server state)
- **Real-time**: WebSocket client for live market data
- **Charts**: TradingView Lightweight Charts, Recharts
- **Authentication**: Firebase Authentication SDK

### Backend

#### Portfolio Service (Django)
- **Framework**: Django 5.0 + Django REST Framework
- **Database**: PostgreSQL 14+
- **Authentication**: Firebase Admin SDK (JWT verification)
- **Tasks**: Celery + Redis

#### Real-Time Service (Node.js)
- **Runtime**: Node.js
- **WebSocket**: ws library
- **Purpose**: Live market data streaming

#### Data Ingestion Service (Python)
- **Language**: Python 3.11+
- **Libraries**: Requests, BeautifulSoup, Pandas
- **Purpose**: ETL pipelines for external data sources

### Infrastructure
- **Databases**: 
  - PostgreSQL (primary, relational data)
  - MongoDB (secondary, unstructured data)
- **Cache/Queue**: Redis
- **Containerization**: Docker
- **CI/CD**: GitHub Actions

## Architecture Patterns

### Microservices
The backend is split into specialized services:
1. **Portfolio Service**: Core business logic, user management, portfolio operations
2. **Real-Time Service**: WebSocket connections for live data
3. **Data Ingestion Service**: Scheduled ETL jobs
4. **Reporting Service**: PDF/Excel generation (future)

### Data Flow

```
Client (Next.js)
    ↓
API Gateway / Load Balancer
    ↓
├── Portfolio Service (Django) ───> PostgreSQL
├── Real-Time Service (Node.js) ───> WebSocket ───> Clients
└── Data Ingestion ───> External APIs/Scrapers ───> PostgreSQL
```

### Authentication Flow

1. User authenticates via Firebase Auth (client-side)
2. Client receives Firebase ID Token (JWT)
3. Client sends token in `Authorization: Bearer <token>` header
4. Backend verifies token using Firebase Admin SDK
5. Backend extracts user info and creates/updates Django User record
6. Request proceeds with authenticated user context

## Database Schema

### Core Models

#### User
- Stores user profile and Firebase UID mapping
- Tracks tax filer status for CGT calculations

#### Portfolio
- Multiple portfolios per user
- Supports strategy categorization

#### Asset
- Master catalog of all trackable instruments
- Supports: stocks, mutual funds, gold (physical/ETF)

#### Transaction
- Immutable log of buy/sell transactions
- Used for FIFO-based CGT calculations

#### AssetPriceHistory
- Historical price data (OHLCV)
- Daily snapshots for performance analytics

#### Dividend
- Tracks dividend payments
- Includes tax withholding information

## Key Features Implementation

### 1. Multi-Portfolio Management
- Users can create multiple portfolios
- Each portfolio tracks separate holdings
- Aggregated views across all portfolios

### 2. Advanced Analytics

#### Volatility Calculation
- Annualized standard deviation of returns
- Based on daily portfolio value history
- Formula: `σ_annual = σ_daily * √252`

#### Sharpe Ratio
- Risk-adjusted return metric
- Uses Pakistan MTB yield as risk-free rate
- Formula: `(R_portfolio - R_risk_free) / σ_portfolio`

### 3. Taxation Module

#### Capital Gains Tax (CGT)
- Pakistan-specific tax rules (FY 2025-26)
- FIFO lot matching for accurate calculations
- Supports multiple tax regimes (pre/post 2024)
- Different rates based on:
  - Asset type
  - Holding period
  - Acquisition date
  - Tax filer status

#### Zakat Calculation
- Two methods:
  1. **Market Value**: 2.5% of total current value (short-term traders)
  2. **Zakatable Assets**: 25% proxy for long-term holdings
- Nisab threshold checking
- Shariah-compliant calculations

### 4. Real-Time Data

#### WebSocket Architecture
- Persistent connections per client
- Channel-based subscriptions
- Automatic reconnection
- Efficient broadcasting to subscribed clients

#### Data Sources
- PSX: Authorized data redistributor API
- Gold: Multi-source aggregation (API + scrapers)
- Forex: SBP official rates + open market APIs

### 5. Data Ingestion

#### MUFAP Scraper
- Daily NAV fetching from MUFAP website
- HTML parsing with BeautifulSoup
- Robust error handling and logging
- Scheduled execution (Celery Beat)

#### SBP Scraper
- Exchange rate fetching
- MTB yield extraction (for risk-free rate)

#### Gold Price Aggregator
- Primary: Gold Prices Pakistan API
- Fallback: Website scrapers (Sarmaaya, Abbasi)

## API Endpoints

### Portfolio Management
- `GET /api/v1/portfolios` - List user portfolios
- `POST /api/v1/portfolios` - Create portfolio
- `GET /api/v1/portfolios/{id}/holdings` - Get holdings
- `GET /api/v1/portfolios/{id}/transactions` - Get transactions

### User Summary
- `GET /api/v1/user/summary` - Total portfolio summary
- `GET /api/v1/user/asset-allocation` - Asset allocation percentages

### Analytics
- `GET /api/v1/analytics/volatility?portfolio_id={id}` - Calculate volatility
- `GET /api/v1/analytics/sharpe_ratio?portfolio_id={id}` - Calculate Sharpe Ratio

### Taxation
- `GET /api/v1/taxation/cgt?portfolio_id={id}` - Calculate CGT
- `GET /api/v1/taxation/zakat_market_value?portfolio_id={id}` - Zakat (Market Value)
- `GET /api/v1/taxation/zakat_zakatable_assets?portfolio_id={id}` - Zakat (Zakatable Assets)

### Assets
- `GET /api/v1/assets` - List all assets
- `GET /api/v1/assets/{symbol}` - Get asset details

### Transactions
- `POST /api/v1/transactions` - Add transaction
- `GET /api/v1/transactions` - List user transactions

## WebSocket Protocol

### Connection
```
ws://localhost:8080/live
```

### Subscribe
```json
{
  "action": "subscribe",
  "channels": ["ticker:PSX:KSE-100", "ticker:PSX:KSE-30"]
}
```

### Unsubscribe
```json
{
  "action": "unsubscribe",
  "channels": ["ticker:PSX:KSE-100"]
}
```

### Message Format
```json
{
  "channel": "ticker:PSX:KSE-100",
  "data": {
    "value": 45678.50,
    "change": 234.25,
    "changePercent": 0.52,
    "timestamp": "2025-01-15T10:30:00Z"
  }
}
```

## Security Considerations

1. **Authentication**: Firebase JWT tokens verified on every request
2. **Authorization**: Users can only access their own data
3. **Data Validation**: Input validation at API layer
4. **SQL Injection**: Django ORM provides protection
5. **CORS**: Configured for specific origins
6. **Rate Limiting**: Should be implemented at API Gateway level
7. **Encryption**: TLS for all communications

## Scalability Considerations

1. **Database Indexing**: Critical fields indexed (user_id, asset_id, transaction_date)
2. **Caching**: Redis for frequently accessed data
3. **Horizontal Scaling**: Stateless services can be replicated
4. **Database**: PostgreSQL read replicas for read-heavy operations
5. **CDN**: Vercel edge network for frontend assets

## Deployment Strategy

### Development
- Docker Compose for local infrastructure
- Hot-reload for frontend/backend
- Direct database access for debugging

### Production
- Frontend: Vercel (optimized for Next.js)
- Backend: AWS ECS/EKS or Render
- Database: AWS RDS PostgreSQL (managed)
- Redis: AWS ElastiCache or managed Redis
- Monitoring: Application logs, error tracking
- CI/CD: GitHub Actions for automated deployments

## Future Enhancements

1. **AI Advisor**: Sentiment analysis, ML-based insights
2. **Brokerage Integration**: Auto-sync holdings from brokerages
3. **Reporting Service**: PDF/Excel generation
4. **Mobile Apps**: React Native apps
5. **Social Features**: Portfolio sharing, community
6. **International Markets**: Support for US markets via RDA
7. **Crypto Tracking**: Cryptocurrency support

## Compliance & Regulatory

- **SECP Regulatory Sandbox**: For AI Advisor feature
- **Data Licensing**: Proper PSX data licensing required
- **Privacy**: GDPR-compliant data handling
- **Tax Accuracy**: CGT calculations based on latest FBR regulations
- **Audit Trail**: All transactions are immutable

## Performance Targets

- **API Response Time**: < 200ms for standard endpoints
- **Real-Time Latency**: < 100ms for market data updates
- **Dashboard Load**: < 2s first paint
- **Database Queries**: < 50ms average

## Monitoring & Observability

- **Logging**: Structured logging for all services
- **Metrics**: Application performance metrics
- **Error Tracking**: Sentry or similar
- **Health Checks**: `/health` endpoints for all services
- **Alerts**: Automated alerts for service failures



