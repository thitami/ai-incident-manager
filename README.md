# AI Incident Manager

An intelligent incident management system with AI-powered summaries using FastAPI and OpenAI.

## Features
- 🚀 Create and track incidents with severity levels
- 🤖 AI-generated incident summaries (OpenAI GPT)
- 📊 RESTful API with async support
- ✅ Comprehensive test suite
- 🗄️ PostgreSQL database with SQLAlchemy

## Tech Stack
- **Backend**: FastAPI, Python 3.9+
- **Database**: PostgreSQL with asyncpg
- **AI**: OpenAI API
- **Testing**: pytest, pytest-asyncio

## Quick Start

### Prerequisites
- Python 3.9+
- PostgreSQL
- OpenAI API Key

### Installation

1. Clone the repository:
```bash
git clone https://github.com/yourusername/ai-incident-manager.git
cd ai-incident-manager
```

2. Create virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Set up environment variables:
```bash
cp .env.example .env
# Edit .env with your credentials
```

5. Run migrations:
```bash
# Add your migration command here
```

6. Start the server:
```bash
uvicorn app.main:app --reload
```

Visit `http://localhost:8000/docs` for API documentation.

## API Endpoints

- `POST /incidents/` - Create new incident
- `GET /incidents/` - List all incidents
- `GET /incidents/{id}` - Get specific incident

## Testing
```bash
pytest
```

## Environment Variables

- `DATABASE_URL` - PostgreSQL connection string
- `OPENAI_API_KEY` - Your OpenAI API key

## License

MIT

## Contributing

Pull requests welcome! Please run tests before submitting.

![Tests](https://github.com/yourusername/ai-incident-manager/workflows/Tests/badge.svg)
![Python](https://img.shields.io/badge/python-3.9+-blue.svg)
![License](https://img.shields.io/badge/license-MIT-green.svg)