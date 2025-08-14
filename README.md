# Fantasy Olympics

A tournament management application built with React and Python FastAPI for organizing and tracking competitive events.

## 🏗️ Architecture

- **Frontend**: React + TypeScript + Vite + Tailwind CSS
- **Backend**: Python FastAPI + SQLAlchemy + SQLite
- **Authentication**: JWT tokens + Yahoo OAuth integration
- **API Documentation**: Auto-generated with FastAPI

## 🚀 Quick Start

### Prerequisites
- Node.js 16+ (for frontend)
- Python 3.7+ (for backend)
- Yahoo Developer Account (for OAuth - optional)

### Option 1: Run Everything Together (Recommended)
```bash
# Install frontend dependencies
npm install

# Start both frontend and backend
npm run dev:full
```

### Option 2: Run Separately

**Frontend Only:**
```bash
npm install
npm run dev
```

**Backend Only:**
```bash
npm run server
# OR manually:
cd server
./start.sh
```

## 🔐 Authentication Options

### 1. Local Authentication
- Email/password registration and login
- Works out of the box, no additional setup required

### 2. Yahoo OAuth Integration
- **Same login as Yahoo Fantasy Football!** 🏈
- One-click login with existing Yahoo account
- Automatic account linking for existing users

**Setup Yahoo OAuth:**
1. See detailed setup guide: [`server/YAHOO_OAUTH_SETUP.md`](server/YAHOO_OAUTH_SETUP.md)
2. Create a Yahoo Developer app
3. Configure environment variables in `server/.env`

## 📱 Application URLs

- **Frontend**: http://localhost:5173
- **Backend API**: http://localhost:3001
- **API Documentation**: http://localhost:3001/docs
- **Alternative API Docs**: http://localhost:3001/redoc

## 🔧 Available Scripts

- `npm run dev` - Start frontend development server only
- `npm run server` - Start Python FastAPI backend only
- `npm run dev:full` - Start both frontend and backend concurrently
- `npm run build` - Build frontend for production
- `npm run preview` - Preview production build
- `npm run lint` - Run ESLint

## 🗄️ Backend Features

- **User Management**: Registration, authentication, admin roles
- **Yahoo OAuth**: Seamless login with Yahoo accounts (same as Fantasy Football)
- **Tournament System**: Create tournaments with 2-10 participants, manage participants
- **Bracket Generation**: Automatic tournament bracket creation
- **Match Tracking**: Record match results and winners with automatic advancement
- **Game Rules**: Customizable rule templates

## 🎨 Frontend Features

- **Modern UI**: Built with Tailwind CSS
- **Responsive Design**: Works on desktop and mobile
- **Real-time Updates**: Tournament brackets and match results
- **Multi-Authentication**: Local accounts or Yahoo OAuth
- **Admin Panel**: User management for administrators

## 📁 Project Structure

```
fantasy-olympics/
├── src/                    # React frontend source
│   ├── components/         # React components
│   │   ├── auth/          # Authentication components
│   │   ├── tournaments/   # Tournament management
│   │   └── users/         # User management
│   ├── contexts/          # React contexts (Auth, etc.)
│   ├── hooks/             # Custom React hooks
│   └── utils/             # Utility functions
├── server/                # Python FastAPI backend
│   ├── main.py           # FastAPI application
│   ├── database.py       # Database models
│   ├── auth.py           # Authentication utilities
│   ├── oauth.py          # Yahoo OAuth service
│   ├── config.py         # Configuration management
│   ├── models.py         # Pydantic models
│   ├── requirements.txt  # Python dependencies
│   ├── start.sh          # Backend startup script
│   └── YAHOO_OAUTH_SETUP.md  # OAuth setup guide
├── package.json          # Node.js dependencies
└── README.md            # This file
```

## 🔐 Default Admin Access

The application creates a default admin user:
- **Email**: `svidron.robert@gmail.com`
- **Password**: `Plexpass`

## 🛠️ Development

### Frontend Development
The frontend uses Vite for fast development with hot module replacement. TypeScript provides type safety and better development experience.

### Backend Development
The Python backend uses FastAPI with automatic API documentation generation. SQLAlchemy handles database operations with SQLite for local development.

### Database
The SQLite database file is created automatically in the `server/` directory. No additional database setup required.

## 📚 API Documentation

Once the backend is running, comprehensive API documentation is available at:
- Interactive Swagger UI: http://localhost:3001/docs
- ReDoc documentation: http://localhost:3001/redoc

## 🚀 Production Deployment

### Frontend
```bash
npm run build
# Deploy the dist/ folder to your web server
```

### Backend
```bash
cd server
pip install -r requirements.txt
uvicorn main:app --host 0.0.0.0 --port 3001
```

### Yahoo OAuth Production Setup
1. Update Yahoo app with production URLs
2. Set production environment variables
3. See `server/YAHOO_OAUTH_SETUP.md` for details

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test locally with `npm run dev:full`
5. Submit a pull request

## 📄 License

This project is private and confidential. 