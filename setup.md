# AI Patient Recovery & Follow-Up Automation System - Setup Guide

## 🚀 Quick Start (5 minutes)

### Prerequisites
- Python 3.9+
- PostgreSQL 12+ (or Docker)
- Git

---

## 📋 Step 1: Clone & Install

```bash
# Clone the repository (if not already cloned)
cd medical-ai-assistant-master

# Create Python virtual environment
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

---

## 🔑 Step 2: Get Groq API Key (FREE)

1. Go to: **https://console.groq.com/keys**
2. Sign up for free (takes 2 minutes)
3. Copy your API key
4. Create a `.env` file in the project root:

```bash
cp .env.example .env
```

5. Open `.env` and paste your key:

```env
GROQ_API_KEY=your_api_key_here
```

> **Why Groq?** Free API with high-quality models (Llama3, Mixtral). No credit card required for development.

---

## 🗄️ Step 3: Configure Database

### Option A: Local PostgreSQL (Development)

**Windows:**
```bash
# Download PostgreSQL installer from: https://www.postgresql.org/download/windows/
# During installation, set:
# - Username: postgres
# - Password: password (or your choice)
# - Port: 5432

# After installation, create the database:
psql -U postgres -c "CREATE DATABASE medical_ai_db;"

# Update .env:
DATABASE_URL=postgresql+asyncpg://postgres:password@localhost:5432/medical_ai_db
```

**macOS:**
```bash
# Install PostgreSQL via Homebrew
brew install postgresql@15

# Start PostgreSQL
brew services start postgresql@15

# Create database
createdb medical_ai_db

# Update .env with default settings
```

**Linux (Ubuntu/Debian):**
```bash
sudo apt-get install postgresql postgresql-contrib

sudo -u postgres createdb medical_ai_db

# Update .env:
DATABASE_URL=postgresql+asyncpg://postgres:password@localhost:5432/medical_ai_db
```

### Option B: Docker Compose (Recommended)

```bash
# Build and start PostgreSQL + Backend
docker-compose up -d

# The database will be automatically created
# Update .env:
DATABASE_URL=postgresql+asyncpg://medical_user:medical_password@postgres:5432/medical_ai_db
```

See `docker-compose.yml` for details.

---

## 🔧 Step 4: Environment Configuration

Edit `.env` file with your settings:

```env
# CRITICAL
GROQ_API_KEY=your_groq_api_key_here
DATABASE_URL=postgresql+asyncpg://user:password@localhost:5432/medical_ai_db

# Application
ENVIRONMENT=development
DEBUG=True
LOG_LEVEL=INFO

# Clinic Info
CLINIC_NAME=Your Clinic Name
CLINIC_TIMEZONE=America/New_York

# Healthcare Workflow
EMERGENCY_ESCALATION_ENABLED=True
APPOINTMENT_REMINDER_HOURS=24
```

---

## 🚀 Step 5: Run Database Migrations

```bash
# Apply Alembic migrations (when available)
# For now, tables will be created automatically on first run

# Test database connection:
python -c "from app.core.config import settings; print(f'DB URL: {settings.DATABASE_URL}')"
```

---

## 🎯 Step 6: Run the FastAPI Server

```bash
# Start the FastAPI development server
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# Or using Python directly:
python -m uvicorn app.main:app --reload
```

Expected output:
```
INFO:     Uvicorn running on http://127.0.0.1:8000
INFO:     Application startup complete
✅ Groq LLM Service initialized with model: llama3-70b-versatile
```

---

## 📚 Step 7: Access API Documentation

- **Swagger UI**: http://localhost:8000/api/docs
- **ReDoc**: http://localhost:8000/api/redoc
- **OpenAPI JSON**: http://localhost:8000/api/openapi.json

---

## 🧪 Step 8: Test the API (Optional)

### Using cURL

```bash
# Health check
curl http://localhost:8000/api/health

# Example: Create a conversation
curl -X POST http://localhost:8000/api/conversations \
  -H "Content-Type: application/json" \
  -d '{
    "patient_id": "P001",
    "type": "follow_up",
    "initial_message": "How are you feeling today?"
  }'
```

### Using Python

```python
import httpx
import asyncio

async def test_api():
    async with httpx.AsyncClient() as client:
        response = await client.post(
            "http://localhost:8000/api/conversations",
            json={
                "patient_id": "P001",
                "type": "follow_up",
                "initial_message": "How are you feeling?"
            }
        )
        print(response.json())

asyncio.run(test_api())
```

### Using Postman

1. Import the Postman collection: `postman_collection.json` (coming soon)
2. Set the base URL to `http://localhost:8000`
3. Start testing endpoints

---

## 📁 Project Structure

```
medical-ai-assistant-master/
├── app/
│   ├── main.py                 # FastAPI entry point
│   ├── core/
│   │   ├── config.py          # Configuration management
│   │   ├── logger.py          # Logging setup
│   │   └── constants.py       # App constants & enums
│   ├── services/
│   │   └── llm_service.py     # Groq LLM integration
│   ├── api/
│   │   └── routes/            # REST endpoints (coming)
│   ├── models/                # DB & Pydantic models (coming)
│   ├── agents/                # LangChain agents (coming)
│   ├── db/                    # Database setup (coming)
│   ├── prompts/               # System prompts (coming)
│   └── utils/                 # Helper utilities (coming)
├── .env.example               # Environment template
├── requirements.txt           # Python dependencies
├── docker-compose.yml         # Docker Compose setup
├── Dockerfile                 # Container definition
└── setup.md                   # This file
```

---

## 🐛 Troubleshooting

### 1. "GROQ_API_KEY not configured"

```bash
# Check if .env exists and has the key:
grep GROQ_API_KEY .env

# Get a free API key from:
# https://console.groq.com/keys
```

### 2. "Connection refused" (Database)

```bash
# Check PostgreSQL is running:
psql -U postgres -c "SELECT version();"

# Or check Docker:
docker-compose ps

# Restart PostgreSQL:
# Windows: net start postgresql-x64-15
# macOS: brew services restart postgresql@15
# Linux: sudo systemctl restart postgresql
```

### 3. "ModuleNotFoundError: No module named 'app'"

```bash
# Ensure you're in the project root and venv is activated:
python -c "import sys; print(sys.path)"

# Reinstall dependencies:
pip install -e .
```

### 4. "Port 8000 already in use"

```bash
# Kill the process on port 8000:
# Windows: netstat -ano | findstr :8000
# macOS/Linux: lsof -i :8000 | kill -9 <PID>

# Or use a different port:
uvicorn app.main:app --port 8001
```

---

## 🔐 Production Setup

### Before deploying to production:

1. **Change SECRET_KEY**:
   ```bash
   python -c "import secrets; print(secrets.token_urlsafe(32))"
   # Copy the output to .env as SECRET_KEY
   ```

2. **Set ENVIRONMENT=production**:
   ```env
   ENVIRONMENT=production
   DEBUG=False
   ```

3. **Use a managed PostgreSQL**:
   - Azure Database for PostgreSQL
   - AWS RDS
   - DigitalOcean Managed Database

4. **Enable HTTPS/SSL**:
   - Use a reverse proxy (nginx, Caddy)
   - Get SSL certificate (Let's Encrypt)

5. **Deploy with Docker**:
   ```bash
   docker build -t medical-ai .
   docker run -e GROQ_API_KEY=xxx -p 8000:8000 medical-ai
   ```

---

## 📖 Next Steps

1. **Explore the API** at http://localhost:8000/api/docs
2. **Check the code** in `app/` directory
3. **Read Task 3** for architecture refactoring details
4. **Run tests**: `pytest tests/`

---

## 💡 Tips

- Keep `.env` out of version control (it's in `.gitignore`)
- Always use `venv` to avoid dependency conflicts
- Use `DEBUG=True` only in development
- Check logs in `logs/medical_ai.log` for errors

---

## ❓ Need Help?

- **Groq Docs**: https://console.groq.com/docs
- **FastAPI Docs**: https://fastapi.tiangolo.com/
- **LangChain Docs**: https://python.langchain.com/docs/
- **PostgreSQL Docs**: https://www.postgresql.org/docs/

---

**Last Updated**: May 2026 | Version 1.0
