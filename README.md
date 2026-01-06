# Auth System – FastAPI + Firebase Authentication

A production-ready authentication system built using **FastAPI**, **Firebase Authentication**, **PostgreSQL**, **SQLAlchemy**, and **Alembic**.  
The system supports secure email/password authentication, access & refresh token flow, protected routes, and persistent user storage.

This project demonstrates a clean backend architecture with proper separation of concerns and real-world authentication practices.

---

## Features

- User signup using Firebase Authentication
- User login with email and password
- Access token (ID Token) and refresh token handling
- Token refresh API
- Protected routes using Bearer token authentication
- Get currently authenticated user
- PostgreSQL database integration
- SQLAlchemy ORM
- Alembic database migrations
- Environment-based configuration using `.env`
- Clean and scalable project structure

---

## Tech Stack

- **Backend Framework**: FastAPI
- **Authentication Provider**: Firebase Authentication
- **Database**: PostgreSQL
- **ORM**: SQLAlchemy
- **Migrations**: Alembic
- **Validation**: Pydantic
- **Token Standard**: JWT (Firebase ID Tokens)
- **Server**: Uvicorn

---

---

## Authentication Flow (High-Level)

### Signup

1. User provides email and password
2. Firebase creates the user account
3. Application stores user metadata in PostgreSQL

### Login

1. Credentials are verified via Firebase Authentication REST API
2. Firebase returns:
   - ID Token (Access Token)
   - Refresh Token
   - Expiration time
3. User is synced with PostgreSQL if not already present

### Protected Routes

1. Client sends `Authorization: Bearer <ID_TOKEN>`
2. Token is verified using Firebase Admin SDK
3. User is resolved from PostgreSQL

### Refresh Token

1. Client sends refresh token
2. New access token is generated using Firebase Secure Token API

---

## API Endpoints

### Authentication

| Method | Endpoint          | Description                    |
| ------ | ----------------- | ------------------------------ |
| POST   | `/auth/signup`    | Register a new user            |
| POST   | `/auth/login`     | Login and receive tokens       |
| POST   | `/auth/refresh`   | Refresh access token           |
| GET    | `/auth/curr_user` | Get current authenticated user |
| GET    | `/auth/protected` | Example protected route        |

---

## Example Requests

### Signup

POST /auth/signup
{
"email": "user@example.com",
"password": "strongpassword",
"confirm_password": "strongpassword"
}

### Login

POST /auth/login
{
"email": "user@example.com",
"password": "strongpassword"
}

### Protected Route Header

Authorization: Bearer <ID_TOKEN>

---

## Environment Variables

DATABASE_URL=postgresql://postgres:postgres@localhost:5432/auth_db
FIREBASE_API_KEY=your_firebase_web_api_key
FIREBASE_CRED_PATH=serviceAccountKey.json

## Database Setup

### Apply Migrations

Run the following command to apply database migrations:

```bash
alembic upgrade head
```

This creates the following tables:

- `users`
- `alembic_version`

## Running the Application

Start the FastAPI development server using:

```bash
uvicorn app.main:app --reload
```

### Access

- **Swagger UI**: http://127.0.0.1:8000/docs
- **OpenAPI JSON**: http://127.0.0.1:8000/openapi.json

## Security Considerations

- Firebase service account credentials are excluded from version control
- All sensitive data is managed via environment variables
- Token verification is handled server-side
- Database logic is isolated from authentication logic
- Alembic is decoupled from Firebase configuration to avoid migration issues

## Design Decisions

- Firebase is used as the identity provider for secure authentication
- PostgreSQL stores application-level user data
- Service layer abstracts Firebase and external API interactions
- Clean separation between API, service, and persistence layers
- Alembic uses database-only configuration for safe migrations

## Future Improvements

- Role-based access control (RBAC)
- Email verification enforcement
- Password reset functionality
- Async SQLAlchemy support
- Docker and CI/CD integration
- Rate limiting and audit logging

## Author

**Ankit Raj**  
Backend Developer – FastAPI, System Design  
GitHub: [https://github.com/ankitraj20616](https://github.com/ankitraj20616)
