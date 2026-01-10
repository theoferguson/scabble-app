# SCABBLE - The Definitive Dictionary for Words That Don't Exist

A humorous Scrabble-style dictionary app that uses AI to generate believable but absurd definitions for any word or phrase you enter, even (and especially) complete nonsense.

## Features

- Generate fake Scrabble definitions for any word
- Beautiful, clean UI with gradient design
- Cost-first LLM integration (gpt-4o-mini)
- 7-day response caching to minimize API costs
- Rate limiting (50 requests/day per IP)
- Usage tracking and admin dashboard
- Production-ready with Fly.io deployment config

## Tech Stack

- **Backend**: Django 5.2
- **LLM**: OpenAI API (gpt-4o-mini)
- **Static Files**: WhiteNoise
- **Server**: Gunicorn
- **Deploy**: Fly.io
- **Database**: SQLite (upgrade to Postgres later if needed)

## Quick Start

See [DEPLOYMENT.md](DEPLOYMENT.md) for detailed setup instructions.

```bash
# 1. Setup
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# 2. Configure
cp .env.example .env
# Edit .env and add your OPENAI_API_KEY

# 3. Initialize database
python manage.py migrate
python manage.py createcachetable

# 4. Run
python manage.py runserver
```

Visit http://localhost:8000

## Project Structure

```
scabble-app/
├── frontpage/              # Main Django app
│   ├── llm_client.py      # OpenAI API wrapper
│   ├── prompts.py         # Prompt templates
│   ├── services.py        # Business logic
│   ├── middleware.py      # Rate limiting
│   ├── models.py          # Usage tracking models
│   ├── views.py           # Request handlers
│   ├── forms.py           # Django forms
│   └── templates/         # HTML templates
├── scabble/               # Django project config
│   └── settings.py        # Settings with env vars
├── requirements.txt       # Python dependencies
├── Dockerfile            # Docker config
├── fly.toml              # Fly.io config
└── .env.example          # Environment template
```

## Cost Controls

This app is designed to be **extremely cheap** to run:

### 1. LLM Costs
- Uses gpt-4o-mini (cheapest model)
- Max 300 tokens per response
- 7-day caching (reduces repeat calls by ~80%)
- Estimated: $0.10-0.50/month for 1000 requests

### 2. Rate Limiting
- 50 requests per day per IP
- Prevents abuse and runaway costs
- Configurable in `frontpage/middleware.py`

### 3. Monitoring
- Tracks every LLM call (tokens, cost, timing)
- Admin dashboard at `/admin/`
- Set hard limits in OpenAI dashboard

### 4. Hosting
- Fly.io free tier eligible
- Auto-stop when idle
- 256MB RAM, shared CPU
- Estimated: $0-5/month

## Architecture Highlights

### Cost-First Design
- Server-side LLM calls only (no keys in frontend)
- Hard token limits enforced
- Caching at service layer
- Rate limiting at middleware layer

### Separation of Concerns
- `llm_client.py`: Thin API wrapper
- `prompts.py`: Prompt templates
- `services.py`: Business logic
- `views.py`: Request handling (thin)

### Security
- Environment-based config
- IP hashing for privacy
- HTTPS enforcement in production
- CSRF protection
- Rate limiting

## Admin Dashboard

Create a superuser to access usage metrics:

```bash
python manage.py createsuperuser
```

Then visit `/admin/` to:
- View all LLM API calls
- Monitor token usage
- Check cache hit rate
- Review rate limit stats

## Deployment

Deploy to Fly.io in minutes:

```bash
fly launch
fly secrets set OPENAI_API_KEY=sk-your-key
fly secrets set DJANGO_SECRET_KEY=your-secret
fly deploy
```

See [DEPLOYMENT.md](DEPLOYMENT.md) for complete instructions.

## Future Enhancements (v2+)

- [ ] HTMX for partial page updates
- [ ] User accounts (optional)
- [ ] Multiple LLM models (cheap default + premium)
- [ ] Postgres for multi-instance scaling
- [ ] Redis for faster caching
- [ ] Background job processing
- [ ] API endpoints (JSON responses)
- [ ] "Favorite" definitions feature

## Contributing

This is a hobby project, but PRs welcome! Keep the cost-first philosophy.

## License

MIT
