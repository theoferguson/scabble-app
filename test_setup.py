#!/usr/bin/env python3
"""
Quick setup verification script.
Run this to check if everything is configured correctly.
"""
import os
import sys

def check_env_file():
    """Check if .env file exists and has required variables."""
    if not os.path.exists('.env'):
        print("❌ .env file not found. Copy .env.example to .env and configure it.")
        return False

    # Try to load .env
    try:
        from dotenv import load_dotenv
        load_dotenv()

        openai_key = os.getenv('OPENAI_API_KEY')
        if not openai_key or openai_key == 'sk-your-openai-api-key-here':
            print("❌ OPENAI_API_KEY not configured in .env")
            return False

        print("✅ .env file configured")
        return True
    except Exception as e:
        print(f"❌ Error loading .env: {e}")
        return False

def check_dependencies():
    """Check if required packages are installed."""
    try:
        import django
        import openai
        import whitenoise
        import gunicorn
        print("✅ All dependencies installed")
        return True
    except ImportError as e:
        print(f"❌ Missing dependency: {e}")
        print("Run: pip install -r requirements.txt")
        return False

def check_migrations():
    """Check if migrations have been run."""
    if not os.path.exists('db.sqlite3'):
        print("❌ Database not initialized. Run: python manage.py migrate")
        return False

    print("✅ Database initialized")
    return True

def check_cache_table():
    """Check if cache table exists."""
    import sqlite3
    try:
        conn = sqlite3.connect('db.sqlite3')
        cursor = conn.cursor()
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='cache_table'")
        result = cursor.fetchone()
        conn.close()

        if not result:
            print("❌ Cache table not created. Run: python manage.py createcachetable")
            return False

        print("✅ Cache table created")
        return True
    except Exception as e:
        print(f"❌ Error checking cache table: {e}")
        return False

def main():
    print("🔍 Checking Scabble app setup...\n")

    checks = [
        check_dependencies(),
        check_env_file(),
        check_migrations(),
        check_cache_table(),
    ]

    print("\n" + "="*50)
    if all(checks):
        print("✅ All checks passed! You're ready to run:")
        print("   python manage.py runserver")
        print("\nThen visit: http://localhost:8000")
    else:
        print("❌ Some checks failed. Fix the issues above and try again.")
        sys.exit(1)

if __name__ == '__main__':
    main()
