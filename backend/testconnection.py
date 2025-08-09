# test_connection.py
from sqlalchemy import create_engine, text
from database import DATABASE_URL, SessionLocal
import sys

def test_database_connection():
    """Test if we can connect to the PostgreSQL database"""
    try:
        # Test engine connection
        engine = create_engine(DATABASE_URL)
        with engine.connect() as connection:
            result = connection.execute(text("SELECT version();"))
            version = result.fetchone()
            print("✅ Database connection successful!")
            print(f"📊 PostgreSQL version: {version[0]}")
            
        # Test session
        db = SessionLocal()
        try:
            result = db.execute(text("SELECT current_database();"))
            db_name = result.fetchone()
            print(f"📂 Connected to database: {db_name[0]}")
            
            # Check if tables exist
            result = db.execute(text("""
                SELECT table_name 
                FROM information_schema.tables 
                WHERE table_schema = 'public';
            """))
            tables = result.fetchall()
            
            if tables:
                print("📋 Existing tables:")
                for table in tables:
                    print(f"  - {table[0]}")
            else:
                print("⚠️  No tables found in the database")
                
        finally:
            db.close()
            
    except Exception as e:
        print(f"❌ Database connection failed: {e}")
        print("\n🔧 Troubleshooting tips:")
        print("1. Check if PostgreSQL is running")
        print("2. Verify database 'sacemcalc' exists")
        print("3. Check username/password: postgres/root")
        print("4. Ensure PostgreSQL is listening on port 5432")
        return False
    
    return True

def check_database_exists():
    """Check if the database exists, create if it doesn't"""
    try:
        # Connect to postgres database (default) to check/create our database
        admin_url = "postgresql://postgres:root@localhost:5432/postgres"
        engine = create_engine(admin_url)
        
        with engine.connect() as connection:
            # Check if database exists
            result = connection.execute(text("""
                SELECT 1 FROM pg_database WHERE datname = 'sacemcalc';
            """))
            
            if result.fetchone():
                print("✅ Database 'sacemcalc' exists")
                return True
            else:
                print("⚠️  Database 'sacemcalc' does not exist")
                print("🔧 You need to create it manually or run:")
                print("   CREATE DATABASE sacemcalc;")
                return False
                
    except Exception as e:
        print(f"❌ Error checking database existence: {e}")
        return False

if __name__ == "__main__":
    print("🔍 Testing database connection...\n")
    
    # First check if database exists
    if not check_database_exists():
        sys.exit(1)
    
    # Then test connection
    if test_database_connection():
        print("\n✅ All database checks passed!")
    else:
        print("\n❌ Database connection issues detected")
        sys.exit(1)