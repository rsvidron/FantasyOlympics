# Fantasy Olympics FastAPI Backend

This is the Python FastAPI backend for the Fantasy Olympics application.

## Quick Start

The easiest way to get started is using the provided shell script that handles everything automatically:

```bash
./start.sh
```

This script will:
- ✅ Check for Python 3 installation
- 📦 Create a virtual environment if it doesn't exist
- 🔄 Activate the virtual environment
- 📥 Install/update all dependencies
- 🚀 Start the FastAPI server with auto-reload

## Manual Setup

If you prefer to set up manually:

1. Make sure you have Python 3.7+ installed
2. Create a virtual environment:
   ```bash
   python3 -m venv venv
   ```
3. Activate the virtual environment:
   ```bash
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```
4. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

## Running the Server

### Option 1: Using the start script (Recommended)
```bash
./start.sh
```

### Option 2: Using the run script
```bash
python3 run.py
```

### Option 3: Using uvicorn directly
```bash
uvicorn main:app --host 0.0.0.0 --port 3001 --reload
```

### Option 4: Running the main module
```bash
python3 main.py
```

The server will start on `http://localhost:3001`

## API Documentation

Once the server is running, you can access:
- Interactive API docs (Swagger UI): `http://localhost:3001/docs`
- Alternative API docs (ReDoc): `http://localhost:3001/redoc`

## Default Admin User

The application creates a default admin user on startup:
- Email: `svidron.robert@gmail.com`
- Password: `Plexpass`
- Role: `admin`

## Database

The application uses SQLite with SQLAlchemy ORM. The database file (`fantasy_olympics.db`) will be created automatically in the server directory on first run.

## Project Structure

```
server/
├── main.py              # FastAPI application and routes
├── database.py          # SQLAlchemy models and database setup
├── models.py            # Pydantic models for request/response
├── auth.py              # Authentication utilities
├── requirements.txt     # Python dependencies
├── start.sh            # Setup and run script
├── run.py              # Alternative run script
└── README.md           # This file
```

## Features

- JWT Authentication
- User management (admin/user roles)
- Tournament creation and management
- Tournament bracket generation
- Match tracking and winner updates
- Game rules management
- CORS enabled for frontend integration
- Automatic API documentation generation
- Database migrations handled automatically 