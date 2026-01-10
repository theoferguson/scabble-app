# Scabble Architecture

## Request Flow

```
User Browser
     ↓
[1] GET / → Django View (index)
     ↓
[2] Render form (index.html)
     ↓
     User enters word "blorf"
     ↓
[3] POST /define/ → RateLimitMiddleware
     ↓
[4] Check rate limit (50/day per IP)
     ↓
[5] Django View (define_word)
     ↓
[6] ScrabbleDictionaryService.get_definition()
     ↓
[7] Check cache (MD5 hash of word)
     ↓
     Cache HIT? → Return cached response [FAST]
     ↓
     Cache MISS? → Continue to LLM
     ↓
[8] LLMClient.generate()
     ↓
[9] OpenAI API call (gpt-4o-mini)
     ↓ (max 300 tokens enforced)
     ↓
[10] Save to LLMUsage table (token tracking)
     ↓
[11] Cache response (7 days)
     ↓
[12] Return definition
     ↓
[13] Render result.html
     ↓
Display to user
```

## Layer Diagram

```
┌─────────────────────────────────────────────────┐
│              User Interface                      │
│  (HTML Templates + CSS - No JavaScript)         │
│                                                  │
│  • base.html (layout + gradient design)         │
│  • index.html (search form)                     │
│  • result.html (definition display)             │
└──────────────────┬──────────────────────────────┘
                   │ HTTP Request/Response
┌──────────────────▼──────────────────────────────┐
│              Views Layer                         │
│  (Thin controllers - no business logic)         │
│                                                  │
│  • index() - Show form                          │
│  • define_word() - Handle POST                  │
│  • Extract IP, validate form                    │
└──────────────────┬──────────────────────────────┘
                   │ Call service methods
┌──────────────────▼──────────────────────────────┐
│           Service Layer                          │
│  (Business logic & orchestration)               │
│                                                  │
│  ScrabbleDictionaryService                      │
│  • Input validation (max 100 chars)             │
│  • Cache checking (MD5 key)                     │
│  • LLM client coordination                      │
│  • Usage logging                                │
│  • Response caching (7 days)                    │
└──────────────────┬──────────────────────────────┘
                   │ Generate definition
┌──────────────────▼──────────────────────────────┐
│           LLM Integration                        │
│  (Thin wrapper with cost controls)              │
│                                                  │
│  LLMClient                                      │
│  • OpenAI API wrapper                           │
│  • Hard token limits (300 max)                  │
│  • Token counting                               │
│  • Model: gpt-4o-mini                           │
│                                                  │
│  Prompts                                        │
│  • Short system prompt (<100 words)             │
│  • Simple user prompt                           │
└──────────────────┬──────────────────────────────┘
                   │ API call
┌──────────────────▼──────────────────────────────┐
│           OpenAI API                             │
│  (gpt-4o-mini - cheapest model)                 │
└──────────────────┬──────────────────────────────┘
                   │ Response
┌──────────────────▼──────────────────────────────┐
│           Data Layer                             │
│  (SQLite - upgrade to Postgres later)           │
│                                                  │
│  Models:                                        │
│  • LLMUsage (tracking every call)               │
│  • RateLimit (IP rate limiting)                 │
│  • cache_table (Django cache)                   │
└──────────────────────────────────────────────────┘
```

## Middleware Stack

```
Request →
  [1] SecurityMiddleware (Django)
  [2] WhiteNoiseMiddleware (static files)
  [3] SessionMiddleware (Django)
  [4] CommonMiddleware (Django)
  [5] CsrfViewMiddleware (Django)
  [6] AuthenticationMiddleware (Django)
  [7] MessageMiddleware (Django)
  [8] ClickjackingMiddleware (Django)
  [9] RateLimitMiddleware (custom)
       ↓
       Check IP-based rate limit
       50 requests/day/IP
       Return 429 if exceeded
       ↓
  → Django View
```

## Cost Control Layers

```
┌─────────────────────────────────────────────────┐
│         Layer 1: Rate Limiting                   │
│  • 50 requests/day per IP                       │
│  • Prevents abuse                               │
│  • Middleware-level enforcement                 │
└─────────────────────────────────────────────────┘
                   ↓
┌─────────────────────────────────────────────────┐
│         Layer 2: Caching                         │
│  • 7-day cache duration                         │
│  • MD5 hash keys (lowercase normalized)         │
│  • Database-backed cache                        │
│  • ~80% cache hit rate expected                 │
└─────────────────────────────────────────────────┘
                   ↓
┌─────────────────────────────────────────────────┐
│         Layer 3: Input Limits                    │
│  • Max 100 characters input                     │
│  • Form validation                              │
│  • Service-level validation                     │
└─────────────────────────────────────────────────┘
                   ↓
┌─────────────────────────────────────────────────┐
│         Layer 4: Token Limits                    │
│  • Max 300 output tokens                        │
│  • Short system prompt                          │
│  • Simple user prompt                           │
│  • Enforced at LLM client level                 │
└─────────────────────────────────────────────────┘
                   ↓
┌─────────────────────────────────────────────────┐
│         Layer 5: Usage Tracking                  │
│  • Log every API call                           │
│  • Track input/output tokens                    │
│  • Monitor cache hits                           │
│  • IP hashing for privacy                       │
│  • Admin dashboard for monitoring               │
└─────────────────────────────────────────────────┘
                   ↓
┌─────────────────────────────────────────────────┐
│         Layer 6: External Limits                 │
│  • OpenAI account spending limits               │
│  • Set monthly budget cap                       │
│  • Usage alerts                                 │
└─────────────────────────────────────────────────┘
```

## Caching Strategy

```
Cache Key Generation:
  word = "Blorf"
  normalized = "blorf" (lowercase, trimmed)
  cache_key = "scrabble_def:" + md5(normalized)
  cache_key = "scrabble_def:a1b2c3d4..."

Cache Lookup:
  [1] Check cache for key
      ↓
      HIT? Return immediately (0 tokens used)
      ↓
      MISS? Continue to LLM
      ↓
  [2] Call OpenAI API
      ↓
  [3] Log usage to database
      ↓
  [4] Store in cache (TTL: 7 days)
      ↓
  [5] Return to user

Cache Benefits:
  • Same word searched multiple times → 1 API call
  • Popular words cached for 7 days
  • Reduces costs by 50-80%
  • Faster response times
  • Lower OpenAI bill
```

## Data Models

```
LLMUsage
┌────────────────┬──────────┬─────────────────────┐
│ Field          │ Type     │ Purpose             │
├────────────────┼──────────┼─────────────────────┤
│ id             │ int      │ Primary key         │
│ ip_address     │ char(64) │ Hashed IP (privacy) │
│ feature        │ char(50) │ "scrabble_def"      │
│ word           │ char(100)│ Word searched       │
│ input_tokens   │ int      │ Prompt tokens       │
│ output_tokens  │ int      │ Response tokens     │
│ cached         │ bool     │ Was it cached?      │
│ created_at     │ datetime │ Timestamp           │
└────────────────┴──────────┴─────────────────────┘
Indexes: ip_address, created_at, (ip_address, created_at)

RateLimit
┌────────────────┬──────────┬─────────────────────┐
│ Field          │ Type     │ Purpose             │
├────────────────┼──────────┼─────────────────────┤
│ id             │ int      │ Primary key         │
│ ip_address     │ char(64) │ Hashed IP (unique)  │
│ request_count  │ int      │ # requests today    │
│ window_start   │ datetime │ 24h window start    │
└────────────────┴──────────┴─────────────────────┘
Index: ip_address (unique)
```

## Security Model

```
┌─────────────────────────────────────────────────┐
│         Environment Variables                    │
│  • DJANGO_SECRET_KEY (production)               │
│  • OPENAI_API_KEY (never in repo)               │
│  • DEBUG=False in production                    │
│  • ALLOWED_HOSTS (whitelist)                    │
└─────────────────────────────────────────────────┘
                   ↓
┌─────────────────────────────────────────────────┐
│         HTTPS/SSL (Production)                   │
│  • SECURE_SSL_REDIRECT=True                     │
│  • SESSION_COOKIE_SECURE=True                   │
│  • CSRF_COOKIE_SECURE=True                      │
│  • HSTS headers                                 │
└─────────────────────────────────────────────────┘
                   ↓
┌─────────────────────────────────────────────────┐
│         CSRF Protection                          │
│  • Django CSRF middleware                       │
│  • Token validation on POST                     │
│  • Trusted origins configured                   │
└─────────────────────────────────────────────────┘
                   ↓
┌─────────────────────────────────────────────────┐
│         IP Privacy                               │
│  • SHA256 hashing of IP addresses               │
│  • Truncated to 16 chars                        │
│  • No reversible storage                        │
└─────────────────────────────────────────────────┘
                   ↓
┌─────────────────────────────────────────────────┐
│         Rate Limiting                            │
│  • IP-based limits                              │
│  • Prevents abuse/spam                          │
│  • No user accounts needed                      │
└─────────────────────────────────────────────────┘
```

## Deployment Architecture (Fly.io)

```
┌─────────────────────────────────────────────────┐
│              Fly.io Edge Proxy                   │
│  • SSL/TLS termination                          │
│  • Load balancing                               │
│  • Health checks                                │
│  • Auto-start/stop VMs                          │
└──────────────────┬──────────────────────────────┘
                   │ HTTPS
┌──────────────────▼──────────────────────────────┐
│           Docker Container (VM)                  │
│  • Single VM (256MB RAM, shared CPU)            │
│  • Region: Newark (ewr)                         │
│  • Auto-stop when idle → $0 cost                │
│  • Auto-start on request → few seconds          │
│                                                  │
│  ┌─────────────────────────────────────────┐   │
│  │      Gunicorn (2 workers)               │   │
│  │      ↓                                   │   │
│  │      Django App                          │   │
│  │      • WhiteNoise (static files)        │   │
│  │      • SQLite database                  │   │
│  │      • Cache table                      │   │
│  └─────────────────────────────────────────┘   │
└──────────────────┬──────────────────────────────┘
                   │ HTTPS
┌──────────────────▼──────────────────────────────┐
│              OpenAI API                          │
│  • gpt-4o-mini model                            │
│  • Server-to-server calls                       │
│  • API key in environment                       │
└──────────────────────────────────────────────────┘
```

## Cost Breakdown (Monthly)

```
┌──────────────────────────────────────────────────┐
│  Scenario 1: Light Usage (100 requests/month)   │
├──────────────────────────────────────────────────┤
│  OpenAI:    $0.01 - 0.05 (with caching)         │
│  Fly.io:    $0 (free tier)                      │
│  Total:     ~$0.05/month                        │
└──────────────────────────────────────────────────┘

┌──────────────────────────────────────────────────┐
│  Scenario 2: Moderate Usage (1000 requests/mo)  │
├──────────────────────────────────────────────────┤
│  OpenAI:    $0.10 - 0.50 (80% cache hit)        │
│  Fly.io:    $0 - 5 (depends on uptime)          │
│  Total:     ~$0.50 - 5/month                    │
└──────────────────────────────────────────────────┘

┌──────────────────────────────────────────────────┐
│  Scenario 3: Heavy Usage (10k requests/mo)      │
├──────────────────────────────────────────────────┤
│  OpenAI:    $1 - 5 (with caching)               │
│  Fly.io:    $5 - 10                             │
│  Total:     ~$6 - 15/month                      │
└──────────────────────────────────────────────────┘

Rate Limiting Protects Against:
  • 50 requests/day/IP = max ~1500 unique IPs/month
  • Max possible requests: ~75,000/month
  • With caching: ~15,000 actual LLM calls
  • Estimated max cost: ~$30-50/month (capped by rate limits)
```

## Scaling Path

```
Phase 0 (Current) → Phase 1 → Phase 2 → Phase 3
       ↓                ↓          ↓          ↓
    SQLite         Postgres    Redis     Multiple
    1 VM           1 VM        Cache     Regions
    256MB          512MB       Better    Load
    Free           ~$5         Speed     Balanced
                   HTMX        Celery    API
                   Accounts    Jobs      Endpoints
```

## Observability

```
┌─────────────────────────────────────────────────┐
│         Django Admin Dashboard                   │
│  /admin/frontpage/llmusage/                     │
│  • View all LLM calls                           │
│  • Filter by date, feature, cached              │
│  • Total tokens used                            │
│  • Cache hit rate                               │
│  • Cost estimation                              │
└─────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────┐
│         Fly.io Monitoring                        │
│  fly logs                                       │
│  • Real-time log streaming                      │
│  • Error tracking                               │
│  • Request logs                                 │
│  fly status                                     │
│  • VM health                                    │
│  • Memory usage                                 │
└─────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────┐
│         OpenAI Dashboard                         │
│  platform.openai.com/usage                      │
│  • Token usage graphs                           │
│  • Cost per day                                 │
│  • Request counts                               │
│  • Set spending limits                          │
└─────────────────────────────────────────────────┘
```

## Key Design Decisions

1. **Server-side only**: No frontend LLM calls = no key exposure
2. **SQLite first**: Good enough for v0, easy to upgrade
3. **Database cache**: Simple, no Redis needed yet
4. **WhiteNoise**: Serve static files without separate CDN
5. **Gunicorn**: Battle-tested WSGI server
6. **gpt-4o-mini**: Cheapest OpenAI model
7. **7-day cache**: Balance freshness vs cost
8. **50 req/day limit**: Generous but protective
9. **IP hashing**: Privacy without losing abuse prevention
10. **Docker**: Portable, works everywhere

This architecture prioritizes:
✅ Simplicity
✅ Cost control
✅ Fast iteration
✅ Easy scaling later
✅ No premature optimization
