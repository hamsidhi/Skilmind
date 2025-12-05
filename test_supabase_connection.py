# test_supabase_connection.py

from backend.database_connection import db

def test_create_user():
    result = db.create_user('Test User 6', 'test6@example.com')
    if result['success']:
        print("Success! User created with ID:", result['data']['id'])
    else:
        print("Failed to create user:", result['error'])

if __name__ == '__main__':
    test_create_user()
