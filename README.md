AI-powered mental health chatbot backend built with FastAPI, CrewAI, OpenRouter, and Dockerized PostgreSQL.

## Features

- 🤖 **CrewAI Agents**: Specialized AI agents for mental health support
- 🧠 **OpenRouter Integration**: Access to multiple LLM providers
- 🗄️ **Supabase Database**: PostgreSQL database with real-time capabilities
- 🔐 **JWT Authentication**: Secure user authentication
- 📱 **REST API**: Clean RESTful API for mobile app integration
- 📊 **Conversation History**: Persistent chat history and context
- 🛡️ **Error Handling**: Comprehensive error handling and logging

## Tech Stack

- **Backend**: FastAPI (Python)
- **AI Framework**: CrewAI
- **LLM Provider**: OpenRouter
- **Database**: Dockerized PostgreSQL
- **Authentication**: JWT
- **Frontend**: Flutter (planned)

## Project Structure

```
backend/
├── app/
│   ├── agents/          # CrewAI agents
│   ├── api/            # API routes and endpoints
│   ├── core/           # Configuration, database, logging
│   ├── models/         # Database models
│   └── services/       # Business logic services
├── tests/              # Unit and integration tests
├── venv/               # Python virtual environment
├── requirements.txt    # Python dependencies
├── .env                # Environment variables
└── .gitignore         # Git ignore rules

mobile/                 # Flutter mobile app (planned)
```

## Setup Instructions

### Prerequisites

- Python 3.9+
- Supabase account
- OpenRouter API key

### Backend Setup

1. **Clone and navigate to backend directory:**
   ```bash
   cd backend
   ```

2. **Create virtual environment:**
   ```bash
   python3 -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Environment configuration:**
   ```bash
   cp .env.example .env
   ```

   Edit `.env` file with your credentials:
   ```env
   # Database
   SUPABASE_URL=your_supabase_project_url
   SUPABASE_ANON_KEY=your_supabase_anon_key
   DATABASE_URL=postgresql://user:password@host:port/database

   # AI Services
   OPENROUTER_API_KEY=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
   OPENROUTER_MODEL=openai/microsoft/wizardlm-2-8x22b

   # JWT
   SECRET_KEY=your-super-secret-key-change-this

   # App Settings
   DEBUG=true
   ```

5. **Run the application:**
   ```bash
   python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
   ```

6. **Access API documentation:**
   - Swagger UI: http://localhost:8000/docs
   - ReDoc: http://localhost:8000/redoc

### Database Setup

1. **Create Supabase project**
2. **Run database migrations** (if using Alembic):
   ```bash
   alembic upgrade head
   ```

## API Endpoints

### Authentication
- `POST /api/v1/auth/register` - User registration
- `POST /api/v1/auth/token` - Login and get access token
- `GET /api/v1/auth/me` - Get current user info

### Chat
- `POST /api/v1/chat/` - Send chat message
- `GET /api/v1/chat/conversations` - Get user conversations
- `GET /api/v1/chat/conversations/{id}` - Get specific conversation
- `DELETE /api/v1/chat/conversations/{id}` - Delete conversation
- `POST /api/v1/chat/conversations/{id}/feedback` - Submit feedback

## Testing

Run tests:
```bash
pytest tests/ -v
```

## AI Agents

The system uses two specialized CrewAI agents:

1. **Mental Health Support Agent**: Handles serious mental health concerns with empathy and appropriate boundaries
2. **Supportive Companion Agent**: Provides light emotional support and companionship

## Development

### Code Quality

```bash
# Format code
black .

# Sort imports
isort .

# Lint code
flake8 .
```

### Logging

Logs are saved to `backend/logs/` directory:
- `app.log` - All application logs
- `error.log` - Error logs only

## Deployment

### Environment Variables

Make sure to set these environment variables in production:

```env
DEBUG=false
SECRET_KEY=your-production-secret-key
SUPABASE_URL=your-production-supabase-url
OPENROUTER_API_KEY=your-production-api-key
```

### Production Server

Use a production ASGI server:
```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 4
```

## Security Notes

- Change the default `SECRET_KEY` in production
- Use HTTPS in production
- Implement rate limiting for API endpoints
- Regular security audits and dependency updates

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Run tests
5. Submit a pull request

## License

This project is licensed under the MIT License.

## Disclaimer

This AI chatbot is not a replacement for professional mental health treatment. It provides general support and should direct users to seek professional help when needed.
