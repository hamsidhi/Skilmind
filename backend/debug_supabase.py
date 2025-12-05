# debug_supabase.py
import os
from dotenv import load_dotenv

load_dotenv()

print("=" * 60)
print("SUPABASE CONFIGURATION DEBUG")
print("=" * 60)

url = os.getenv("SUPABASE_URL")
key = os.getenv("SUPABASE_SERVICE_ROLE_KEY") or os.getenv("SUPABASE_KEY")

if not url:
    raise ValueError("Environment variable SUPABASE_URL is not set")

if not key:
    raise ValueError("Neither SUPABASE_SERVICE_ROLE_KEY nor SUPABASE_KEY is set")


print(f"URL: {url}")
print(f"Key exists: {bool(key)}")
print(f"Key starts with: {key[:20] if key else 'NONE'}...")

from supabase import create_client
try:
    supabase = create_client(url, key)
    print("✅ Supabase client created successfully")
    
    response = supabase.from_('user_profiles').select('*').execute()
    print(f"✅ Query successful: {len(response.data)} records")
except Exception as e:
    print(f"❌ Error: {e}")
