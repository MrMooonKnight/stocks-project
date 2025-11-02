# Contributing Guide

## Development Setup

Please refer to [SETUP.md](./SETUP.md) for detailed setup instructions.

## Code Style

### Python (Backend)
- Follow PEP 8 style guide
- Use Black for code formatting (future)
- Maximum line length: 100 characters
- Type hints encouraged

### TypeScript/JavaScript (Frontend)
- Follow ESLint rules
- Use Prettier for formatting (future)
- Use functional components with hooks
- TypeScript strict mode enabled

## Git Workflow

1. Create a feature branch from `main`
2. Make your changes
3. Write/update tests
4. Ensure all tests pass
5. Create a pull request

## Testing

### Backend
```bash
cd backend/portfolio-service
python manage.py test
```

### Frontend
```bash
cd frontend
npm test
```

## Code Review Process

1. All PRs require at least one approval
2. CI must pass
3. Code coverage should not decrease
4. Documentation should be updated for new features

## Adding New Features

1. Update relevant documentation
2. Add API documentation (if adding endpoints)
3. Include error handling
4. Add logging for debugging
5. Consider backward compatibility

## Database Migrations

Always create migrations for model changes:
```bash
python manage.py makemigrations
python manage.py migrate
```

## Environment Variables

Never commit actual `.env` files. Only `.env.example` files should be committed.

## Questions?

Please open an issue for any questions or clarifications.



