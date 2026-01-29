from database import engine, Base
from models import User, Profile, JobDescription, Question, JDQuestion, PracticeSession

def init_database():
    """Create all tables in the database"""
    print(" Creating database tables...")
    
    try:
        Base.metadata.create_all(bind=engine)
        print(" All tables created successfully!")
        
        # Show created tables
        print("\n Tables created:")
        for table in Base.metadata.sorted_tables:
            print(f"  ✓ {table.name}")
            
    except Exception as e:
        print(f" Error creating tables: {e}")
        raise

if __name__ == "__main__":
    init_database()