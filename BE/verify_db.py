# verify_db.py
from sqlalchemy import inspect
from database import engine

def verify_database():
    """Verify all tables exist"""
    inspector = inspect(engine)
    tables = inspector.get_table_names()
    
    if not tables:
        print("❌ No tables found!")
        return
    
    print(f"✅ Found {len(tables)} tables:\n")
    
    expected_tables = ['users', 'profiles', 'job_descriptions', 'questions', 'jd_questions', 'practice_sessions']
    
    for table in expected_tables:
        if table in tables:
            print(f"  ✓ {table}")
        else:
            print(f"  ✗ {table} (MISSING)")

if __name__ == "__main__":
    verify_database()
