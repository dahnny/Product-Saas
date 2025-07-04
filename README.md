# SaaS API with Docker, Celery, and Redis

A FastAPI-based SaaS API with OAuth authentication, email functionality using Celery and Redis, all containerized with Docker.

## Features

- **FastAPI** - Modern Python web framework
- **OAuth Authentication** - Google and Facebook login
- **Email System** - Asynchronous email sending with Celery
- **Redis** - Message broker for Celery
- **PostgreSQL** - Database
- **Docker** - Containerized application
- **Flower** - Celery task monitoring

## Prerequisites

- Docker and Docker Compose
- Python 3.10+ (for local development)

## Quick Start

### 1. Clone and Setup

```bash
git clone <repository-url>
cd saas-api
```

### 2. Environment Configuration

Copy the example environment file and update it with your credentials:

```bash
cp .env.example .env
```

Update the following in your `.env` file:
- Database credentials
- Email credentials (Gmail app password recommended)
- OAuth credentials (Google and Facebook)
- Redis connection string

### 3. Start Development Services

For local development with external database and Redis:

```bash
# Start PostgreSQL, Redis, and Flower
make dev-up

# Run FastAPI locally
make run-local

# In another terminal, run Celery worker
make worker-local
```

### 4. Start Full Production Setup

```bash
# Build and start all services
make build
make up

# Check status
make status

# View logs
make logs
```

## Available Services

- **FastAPI API**: http://localhost:8000
- **API Documentation**: http://localhost:8000/docs
- **Flower (Celery Monitor)**: http://localhost:5555
- **PostgreSQL**: localhost:5432
- **Redis**: localhost:6379

## API Endpoints

### Authentication
- `POST /api/v1/auth/login` - Login with email/password
- `GET /api/v1/auth/google` - Google OAuth login
- `GET /api/v1/auth/facebook` - Facebook OAuth login

### Users
- `POST /api/v1/users/` - Create new user
- `GET /api/v1/users/{user_id}` - Get user by ID
- `PUT /api/v1/users/{user_id}` - Update user
- `POST /api/v1/users/change-password` - Change password

## Email Features

The application sends emails for the following events:

1. **Welcome Email** - When a new user registers
2. **Password Change Confirmation** - When user changes password
3. **Password Reset** - For password reset requests (can be implemented)

All emails are sent asynchronously using Celery tasks.

## Docker Commands

### Development
```bash
make dev-up          # Start dev services (DB, Redis, Flower)
make dev-down        # Stop dev services
make dev-logs        # View dev services logs
```

### Production
```bash
make build           # Build Docker images
make up              # Start all services
make down            # Stop all services
make logs            # View all logs
make restart         # Restart all services
```

### Database
```bash
make db-migrate      # Run migrations
make db-revision MESSAGE="description"  # Create new migration
```

### Monitoring
```bash
make flower          # Open Flower dashboard
make status          # Show service status
```

### Cleanup
```bash
make clean           # Remove all containers and volumes
make clean-dev       # Remove dev containers and volumes
```

## Local Development

If you prefer to run the API locally while using Docker for services:

1. Start development services:
```bash
make dev-up
```

2. Install dependencies:
```bash
make install
```

3. Run the API:
```bash
make run-local
```

4. Run Celery worker (in another terminal):
```bash
make worker-local
```

## Environment Variables

### Required
- `DATABASE_HOSTNAME` - Database host
- `DATABASE_PORT` - Database port
- `DATABASE_PASSWORD` - Database password
- `DATABASE_NAME` - Database name
- `DATABASE_USERNAME` - Database username
- `SECRET_KEY` - JWT secret key
- `EMAIL_USERNAME` - Email username
- `EMAIL_PASSWORD` - Email password (app password for Gmail)

### OAuth (Optional)
- `GOOGLE_CLIENT_ID` - Google OAuth client ID
- `GOOGLE_CLIENT_SECRET` - Google OAuth client secret
- `FACEBOOK_APP_ID` - Facebook app ID
- `FACEBOOK_APP_SECRET` - Facebook app secret

### Default Values
- `ALGORITHM=HS256`
- `ACCESS_TOKEN_EXPIRE_MINUTES=30`
- `EMAIL_HOST=smtp.gmail.com`
- `EMAIL_PORT=587`
- `CELERY_BROKER_URL=redis://redis:6379/0`
- `CELERY_RESULT_BACKEND=redis://redis:6379/0`

## Testing Emails

To test email functionality:

1. Register a new user - should receive welcome email
2. Change password - should receive confirmation email
3. Monitor tasks in Flower dashboard at http://localhost:5555

## Troubleshooting

### Email Issues
- Ensure Gmail app password is used, not regular password
- Check firewall settings for SMTP ports
- Verify email credentials in `.env` file

### Docker Issues
- Ensure Docker daemon is running
- Check port conflicts (5432, 6379, 8000, 5555)
- Use `make clean` to remove old containers

### Database Issues
- Ensure PostgreSQL is running and accessible
- Check database credentials in `.env` file
- Run migrations with `make db-migrate`

## Project Structure

```
saas-api/
├── app/
│   ├── api/v1/routes/     # API endpoints
│   ├── core/              # Core configurations
│   ├── db/                # Database models, schemas, CRUD
│   ├── exceptions/        # Custom exceptions
│   ├── tasks/             # Celery tasks
│   └── utils/             # Utility functions
├── alembic/               # Database migrations
├── docker-compose.yml     # Production Docker setup
├── docker-compose.dev.yml # Development Docker setup
├── Dockerfile             # Application container
├── Makefile              # Management commands
└── requirements.txt       # Python dependencies
```
