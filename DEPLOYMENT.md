# Scabble App Deployment Guide

## Local Development Setup

1. **Create and activate virtual environment**:
```bash
python3 -m venv venv
source venv/bin/activate
```

2. **Install dependencies**:
```bash
pip install -r requirements.txt
```

3. **Create .env file**:
```bash
cp .env.example .env
```

Edit `.env` and add your OpenAI API key:
```
OPENAI_API_KEY=sk-your-actual-key-here
```

4. **Run migrations**:
```bash
python manage.py migrate
python manage.py createcachetable
```

5. **Create superuser** (optional, for admin access):
```bash
python manage.py createsuperuser
```

6. **Run development server**:
```bash
python manage.py runserver
```

Visit http://localhost:8000

## Fly.io Deployment

### Prerequisites
- Install [Fly.io CLI](https://fly.io/docs/hands-on/install-flyctl/)
- Sign up/login: `fly auth signup` or `fly auth login`

### First-time Deploy

1. **Launch the app**:
```bash
fly launch
```

When prompted:
- Use existing fly.toml: Yes
- Would you like to set up a database: No (using SQLite)
- Would you like to deploy now: No (need to set secrets first)

2. **Set environment secrets**:
```bash
# Generate a secure secret key
fly secrets set DJANGO_SECRET_KEY=$(python -c 'from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())')

# Set your OpenAI API key
fly secrets set OPENAI_API_KEY=sk-your-actual-key-here

# Set allowed hosts (replace with your actual fly.dev domain)
fly secrets set DJANGO_ALLOWED_HOSTS=your-app-name.fly.dev

# Set CSRF trusted origins
fly secrets set CSRF_TRUSTED_ORIGINS=https://your-app-name.fly.dev
```

3. **Deploy**:
```bash
fly deploy
```

4. **Open your app**:
```bash
fly open
```

### Subsequent Deploys

Just run:
```bash
fly deploy
```

### Monitoring

**View logs**:
```bash
fly logs
```

**Check app status**:
```bash
fly status
```

**View usage metrics** (in Django admin):
- Create superuser: `fly ssh console -C "python manage.py createsuperuser"`
- Visit: https://your-app-name.fly.dev/admin/

### Cost Control

The app is configured for minimal costs:

- **VM**: 256MB RAM, shared CPU (Fly.io free tier eligible)
- **Auto-stop**: VM stops when idle, starts on request
- **Rate limiting**: 50 requests/day per IP
- **Caching**: 7-day cache to minimize LLM calls
- **Token limits**: Max 300 tokens per response
- **Model**: gpt-4o-mini (cheapest OpenAI model)

### Monitor Costs

1. **Check LLM usage in admin**:
   - Go to `/admin/frontpage/llmusage/`
   - View total tokens used
   - Monitor cache hit rate

2. **Set OpenAI hard limit**:
   - Go to https://platform.openai.com/account/billing/limits
   - Set monthly spending limit (e.g., $5)

3. **Check Fly.io costs**:
```bash
fly billing
```

## Scaling (Later)

When you need to scale:

1. **Switch to Postgres**:
```bash
fly postgres create
fly postgres attach <postgres-app-name>
```

Update `scabble/settings.py` to use DATABASE_URL

2. **Add Redis for better caching**:
```bash
fly redis create
```

3. **Increase VM size** (edit fly.toml):
```toml
[[vm]]
  memory = "512mb"
  cpus = 1
```

4. **Multiple regions** (add to fly.toml):
```toml
[regions]
  primary = "ewr"
  backup = "lax"
```

## Troubleshooting

**App not starting?**
```bash
fly logs
```

**Database issues?**
```bash
fly ssh console
python manage.py migrate
```

**Clear cache**:
```bash
fly ssh console -C "python manage.py shell -c 'from django.core.cache import cache; cache.clear()'"
```

## Security Checklist

Before going live:
- [ ] Change DJANGO_SECRET_KEY in production
- [ ] Set DEBUG=False
- [ ] Add your domain to ALLOWED_HOSTS
- [ ] Add your domain to CSRF_TRUSTED_ORIGINS
- [ ] Set OpenAI spending limit
- [ ] Review rate limits in middleware.py
- [ ] Test rate limiting works
- [ ] Monitor logs for errors

## Cost Estimates

Assuming moderate usage:
- **Fly.io**: $0/month (free tier) or ~$5/month
- **OpenAI**:
  - 1000 requests/month with caching: ~$0.10-0.50
  - Without caching: ~$2-5
- **Total**: Under $10/month for hobby project

The 7-day cache is critical for keeping costs down!
