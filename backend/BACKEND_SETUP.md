# FastAPI Backend Setup Guide

## Overview

This FastAPI backend provides a comprehensive API for the SIM Analytics Platform with the following key features:

- **JWT Authentication** with role-based access control
- **File Upload & Processing** for Excel/CSV data imports
- **SIM Data Analysis** with matching algorithms and discrepancy detection
- **Report Generation** with Excel export and charts
- **Admin Dashboard** with system monitoring
- **Background Tasks** using Celery for long-running operations

## Project Structure

```
backend/
├── app/
│   ├── api/
│   │   ├── api_v1/
│   │   │   └── api.py              # API router
│   │   └── endpoints/
│   │       ├── auth.py             # Authentication endpoints
│   │       ├── dashboard.py        # Dashboard data endpoints
│   │       ├── import_data.py      # Data import endpoints
│   │       ├── analysis.py         # Analysis endpoints
│   │       ├── reports.py          # Report generation endpoints
│   │       └── admin.py            # Admin endpoints
│   ├── core/
│   │   ├── config.py               # Application configuration
│   │   ├── security.py             # JWT and auth utilities
│   │   ├── exceptions.py           # Custom exceptions
│   │   └── logging.py              # Logging configuration
│   ├── database/
│   │   └── connection.py           # Database connection and session
│   ├── models/
│   │   └── __init__.py             # SQLAlchemy models (defined elsewhere)
│   ├── schemas/
│   │   └── __init__.py             # Pydantic request/response models
│   ├── services/
│   │   ├── email.py                # Email notifications
│   │   ├── file_processor.py       # File validation and processing
│   │   ├── import_service.py       # Data import business logic
│   │   ├── analysis_service.py     # SIM analysis algorithms
│   │   └── report_service.py       # Report generation
│   ├── utils/
│   │   ├── data_processing.py      # Data normalization utilities
│   │   └── helpers.py              # General utility functions
│   └── main.py                     # FastAPI application entry point
├── alembic/                        # Database migrations
├── scripts/                        # Utility scripts
├── uploads/                        # File upload directory
├── requirements.txt                # Python dependencies
├── .env.example                    # Environment variables template
└── alembic.ini                     # Alembic configuration
```

## Quick Start

### 1. Environment Setup

```bash
# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows:
venv\\Scripts\\activate
# Linux/Mac:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### 2. Environment Configuration

Copy `.env.example` to `.env` and configure:

```env
# Database
DATABASE_URL=postgresql://user:password@localhost:5432/sim_analytics

# Security
SECRET_KEY=your-secret-key-here
ACCESS_TOKEN_EXPIRE_MINUTES=30
REFRESH_TOKEN_EXPIRE_DAYS=7

# CORS
BACKEND_CORS_ORIGINS=["http://localhost:3000", "http://localhost:5173"]

# Redis
REDIS_URL=redis://localhost:6379

# File Upload
MAX_UPLOAD_SIZE=52428800  # 50MB
UPLOAD_DIR=uploads

# Email (optional)
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=your-email@gmail.com
SMTP_PASSWORD=your-app-password
EMAILS_FROM_EMAIL=your-email@gmail.com
```

### 3. Database Setup

```bash
# Ensure PostgreSQL is running and database exists
# Run migrations
alembic upgrade head

# Seed database with initial data
python scripts/seed_database.py
```

### 4. Start the Server

```bash
# Development server
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# Production server
uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 4
```

## API Endpoints

### Authentication (`/api/v1/auth`)

- `POST /register` - Register new user
- `POST /login` - User login
- `POST /refresh` - Refresh access token
- `GET /me` - Get current user info
- `POST /logout` - User logout
- `POST /forgot-password` - Request password reset
- `POST /reset-password` - Reset password with token

### Dashboard (`/api/v1/dashboard`)

- `GET /metrics` - Get dashboard metrics and trends
- `GET /recent-activity` - Get recent system activity
- `GET /system-stats` - Get system statistics

### Data Import (`/api/v1/import`)

- `POST /upload` - Upload file for import
- `POST /import` - Start data import process
- `GET /batches` - List import batches
- `GET /batches/{batch_id}` - Get import batch details
- `GET /batches/{batch_id}/progress` - Get import progress
- `POST /validate` - Validate file format
- `GET /templates/{provider}` - Download template files

### Analysis (`/api/v1/analysis`)

- `POST /start` - Start new analysis
- `GET /results` - List analysis results
- `GET /results/{analysis_id}` - Get analysis details
- `GET /results/{analysis_id}/progress` - Get analysis progress
- `GET /results/{analysis_id}/discrepancies` - Get analysis discrepancies
- `DELETE /results/{analysis_id}` - Delete analysis
- `POST /results/{analysis_id}/rerun` - Rerun analysis

### Reports (`/api/v1/reports`)

- `POST /generate` - Generate new report
- `GET /list` - List reports
- `GET /{report_id}` - Get report details
- `GET /{report_id}/download` - Download report file
- `GET /{report_id}/progress` - Get report generation progress
- `DELETE /{report_id}` - Delete report
- `GET /templates/types` - Get available report types

### Administration (`/api/v1/admin`)

- `GET /users` - List users (admin only)
- `GET /users/{user_id}` - Get user details
- `PUT /users/{user_id}` - Update user
- `DELETE /users/{user_id}` - Deactivate user
- `GET /roles` - List roles
- `POST /roles` - Create role
- `GET /permissions` - List permissions
- `GET /system/health` - System health check
- `GET /system/stats` - System statistics
- `GET /audit-logs` - Audit logs

## Key Features

### 1. Authentication & Authorization

- JWT-based authentication with refresh tokens
- Role-based access control (RBAC)
- Password hashing with bcrypt
- Permission-based endpoint protection

### 2. File Processing

- Support for CSV, XLS, XLSX files
- Automatic column mapping and validation
- Provider-specific data processing (CellHire vs TechTool)
- Data quality reporting

### 3. SIM Analysis Engine

- Exact and fuzzy SIM number matching
- Status discrepancy detection
- Multi-provider data reconciliation
- Configurable matching thresholds

### 4. Report Generation

- Excel reports with multiple sheets
- Charts and visualizations
- Summary, detailed, and discrepancy reports
- Background processing for large reports

### 5. Background Tasks

- Celery integration for long-running operations
- Import processing
- Analysis execution
- Report generation
- Email notifications

### 6. Data Validation

- Pydantic models for request/response validation
- File format validation
- Data quality checks
- Error handling and reporting

## Configuration Options

### Security Settings

```python
SECRET_KEY = "your-secret-key"           # JWT signing key
ALGORITHM = "HS256"                      # JWT algorithm
ACCESS_TOKEN_EXPIRE_MINUTES = 30         # Access token expiry
REFRESH_TOKEN_EXPIRE_DAYS = 7            # Refresh token expiry
```

### File Upload Settings

```python
MAX_UPLOAD_SIZE = 50 * 1024 * 1024      # 50MB max file size
ALLOWED_EXTENSIONS = [".csv", ".xlsx", ".xls"]
UPLOAD_DIR = "uploads"                   # Upload directory
```

### Analysis Settings

```python
SIM_MATCH_THRESHOLD = 0.95               # Fuzzy match threshold
BATCH_PROCESSING_SIZE = 1000             # Records per batch
```

### Database Settings

```python
DATABASE_POOL_SIZE = 5                   # Connection pool size
DATABASE_MAX_OVERFLOW = 10               # Max overflow connections
DATABASE_POOL_TIMEOUT = 30               # Connection timeout
DATABASE_POOL_RECYCLE = 3600             # Connection recycle time
```

## Development

### Running Tests

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=app tests/

# Run specific test file
pytest tests/test_auth.py
```

### Code Quality

```bash
# Format code
black app/

# Sort imports
isort app/

# Lint code
flake8 app/
```

### Database Migrations

```bash
# Create new migration
alembic revision --autogenerate -m "Description"

# Apply migrations
alembic upgrade head

# Downgrade migration
alembic downgrade -1
```

## Production Deployment

### Environment Variables

Set all required environment variables in production:

- `DATABASE_URL` - PostgreSQL connection string
- `SECRET_KEY` - Strong secret key for JWT
- `REDIS_URL` - Redis connection string
- `SMTP_*` - Email configuration

### Docker Deployment

```dockerfile
FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .

EXPOSE 8000

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

### Performance Considerations

- Use connection pooling for database
- Enable Redis caching
- Configure proper logging levels
- Use background tasks for heavy operations
- Monitor memory usage for large file processing

## Troubleshooting

### Common Issues

1. **Database Connection Errors**
   - Check PostgreSQL is running
   - Verify DATABASE_URL format
   - Ensure database exists

2. **Import/Upload Failures**
   - Check file permissions in upload directory
   - Verify file size limits
   - Check available disk space

3. **Authentication Issues**
   - Verify SECRET_KEY is set
   - Check token expiration settings
   - Ensure user roles are properly assigned

4. **Background Task Failures**
   - Check Redis connection
   - Verify Celery worker is running
   - Check task queue status

### Logging

Logs are configured to output to console by default. In production, consider:

- File-based logging
- Log rotation
- Centralized logging (ELK stack)
- Error tracking (Sentry)

### Monitoring

The API includes health check endpoints and system metrics:

- `/health` - Basic health check
- `/api/v1/admin/system/health` - Detailed system health
- `/api/v1/admin/system/stats` - System statistics

## API Documentation

Once the server is running, visit:

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc
- **OpenAPI JSON**: http://localhost:8000/openapi.json

This provides interactive API documentation with request/response examples and testing capabilities.
