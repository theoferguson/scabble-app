# Getting Started with Scabble

## 🚀 You're Almost Ready!

Your Scabble app is fully implemented and ready to run. Just a few quick steps to get it working.

## Step 1: Set Up Your Environment

Copy the example environment file and add your OpenAI API key:

```bash
cp .env.example .env
```

Then edit `.env` and replace the placeholder with your real OpenAI API key:

```bash
OPENAI_API_KEY=sk-your-actual-openai-key-here
```

**Don't have an OpenAI API key?**
1. Go to https://platform.openai.com/api-keys
2. Sign up or log in
3. Create a new API key
4. Copy it into your `.env` file

**Set a spending limit!**
1. Go to https://platform.openai.com/account/billing/limits
2. Set a hard limit (e.g., $5/month)
3. This prevents surprise bills

## Step 2: Verify Setup

Run the automated setup checker:

```bash
python3 test_setup.py
```

This will verify:
- ✅ All dependencies installed
- ✅ .env file configured
- ✅ Database migrations run
- ✅ Cache table created

If everything passes, you're ready to go!

## Step 3: Start the Server

```bash
python3 manage.py runserver
```

Visit: http://localhost:8000

## Step 4: Try It Out

1. Enter any word (real or nonsense) in the search box
2. Click "DEFINE IT"
3. Get a hilarious fake Scrabble definition!

Try these for fun:
- "blorfnuggle"
- "spork"
- "yeet"
- "fjdkslajf" (pure gibberish)

## Step 5: Check the Admin (Optional)

Create a superuser to access the admin dashboard:

```bash
python3 manage.py createsuperuser
```

Then visit: http://localhost:8000/admin/

Here you can:
- View all LLM API calls
- Monitor token usage
- Check cache hit rate
- See rate limit stats

## 📊 What to Monitor

### Cache Hit Rate
- Check `/admin/frontpage/llmusage/`
- Look for "cached" column
- Goal: 50-80% cached after some usage
- This is where you save money!

### Token Usage
- Total tokens = input_tokens + output_tokens
- Should be ~100-400 per request
- If higher, check prompts are optimized

### Rate Limits
- Check `/admin/frontpage/ratelimit/`
- See which IPs are hitting limits
- Adjust `daily_limit` in `middleware.py` if needed

## 🧪 Testing the Cost Controls

### Test Caching
1. Search for "blorp"
2. Note the response time (~2-3 seconds)
3. Search for "blorp" again
4. Should be instant (cached!)
5. Look for green "CACHED" badge

### Test Rate Limiting
1. Make 51 requests from same IP in one day
2. 51st request should return "Rate limit exceeded"
3. Wait 24 hours or clear database to reset

### Clear Cache (if needed)
```bash
python3 manage.py shell
>>> from django.core.cache import cache
>>> cache.clear()
>>> exit()
```

## 🚢 Ready to Deploy?

See [DEPLOYMENT.md](DEPLOYMENT.md) for Fly.io deployment instructions.

Quick version:
```bash
fly launch
fly secrets set OPENAI_API_KEY=sk-your-key
fly secrets set DJANGO_SECRET_KEY=$(python -c 'from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())')
fly deploy
fly open
```

## 🐛 Troubleshooting

### "Error: OPENAI_API_KEY not set"
- Make sure `.env` file exists
- Check that `OPENAI_API_KEY` is set correctly
- Restart the dev server

### "Invalid API key"
- Verify your OpenAI key is correct
- Check it hasn't been revoked
- Make sure you have credits in your OpenAI account

### "Rate limit exceeded" (even on first request)
- Check database for old entries: `/admin/frontpage/ratelimit/`
- Delete old entries or reset database
- Adjust `daily_limit` in `frontpage/middleware.py`

### Styles not loading
- Run: `python3 manage.py collectstatic`
- Check `STATIC_URL` in settings.py
- Styles are inline in templates (should work automatically)

### Database errors
- Delete `db.sqlite3`
- Run: `python3 manage.py migrate`
- Run: `python3 manage.py createcachetable`

## 📝 Quick Reference

### Essential Commands
```bash
# Start dev server
python3 manage.py runserver

# Create superuser
python3 manage.py createsuperuser

# Run migrations
python3 manage.py migrate

# Create cache table
python3 manage.py createcachetable

# Django shell
python3 manage.py shell

# Check setup
python3 test_setup.py
```

### Key Files to Know
- `.env` - Your API keys and config
- `frontpage/prompts.py` - Edit prompt templates
- `frontpage/middleware.py` - Adjust rate limits
- `frontpage/services.py` - Cache duration, token limits

### URLs
- Home: http://localhost:8000
- Admin: http://localhost:8000/admin/
- Define: http://localhost:8000/define/ (POST only)

## 🎉 You're Ready!

Your Scabble app is fully functional and cost-optimized. Have fun generating ridiculous definitions!

Questions? Check:
- [README.md](README.md) - Overview and features
- [DEPLOYMENT.md](DEPLOYMENT.md) - Production deployment
- [IMPLEMENTATION_SUMMARY.md](IMPLEMENTATION_SUMMARY.md) - Technical details

Enjoy your spoof Scrabble dictionary! 🎲
