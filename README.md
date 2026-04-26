# FastAPI Backend Project

## Project Setup

### Windows (PowerShell)

```powershell
# Create virtual environment
python -m venv venv

# Activate virtual environment
.\venv\Scripts\Activate.ps1

# Install dependencies
pip install -r requirements.txt
```

### Windows (Command Prompt)

```cmd
:: Create virtual environment
python -m venv venv

:: Activate virtual environment
venv\Scripts\activate.bat

:: Install dependencies
pip install -r requirements.txt
```

### Mac/Linux

```bash
# Create virtual environment
python3 -m venv venv

# Activate virtual environment
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

## Run the Server

```bash
uvicorn app.main:app --reload
```

The server will start at http://127.0.0.1:8000

## API Documentation

Once running, visit:
- Swagger UI: http://127.0.0.1:8000/docs
- ReDoc: http://127.0.0.1:8000/redoc

## Project Structure

```
app/
├── main.py          # FastAPI app entry point
├── database.py     # SQLite database setup
├── models.py      # SQLAlchemy models
├── schemas.py     # Pydantic schemas
├── routes/
│   ├── user.py    # User routes
│   ├── news.py    # News routes
│   └── comment.py # Comment routes
└── utils/
    └── auth.py    # Password hashing utilities
```

## Database

SQLite database `app.db` will be created automatically in the project root.