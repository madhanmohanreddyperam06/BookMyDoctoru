"""
Script to create PostgreSQL database for Doctor Appointment System
Run this script before initializing the database with data
"""

import psycopg2
from psycopg2 import sql
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# PostgreSQL connection parameters for connecting to postgres database (to create new database)
DB_HOST = os.environ.get('POSTGRES_HOST', 'localhost')
DB_PORT = os.environ.get('POSTGRES_PORT', '5432')
DB_USER = os.environ.get('POSTGRES_USER', 'postgres')
DB_PASSWORD = os.environ.get('POSTGRES_PASSWORD')
DB_NAME = os.environ.get('POSTGRES_DB', 'doctor_appointment')

def create_database():
    """Create PostgreSQL database if it doesn't exist"""
    
    # Connect to PostgreSQL server (postgres database)
    try:
        # Connect to the default 'postgres' database to create a new database
        conn = psycopg2.connect(
            host=DB_HOST,
            port=DB_PORT,
            user=DB_USER,
            password=DB_PASSWORD,
            database='postgres'
        )
        conn.autocommit = True
        cursor = conn.cursor()
        
        # Check if database already exists
        cursor.execute(
            sql.SQL("SELECT 1 FROM pg_database WHERE datname = {}").format(
                sql.Literal(DB_NAME)
            )
        )
        
        if cursor.fetchone():
            print(f"✅ Database '{DB_NAME}' already exists")
            cursor.close()
            conn.close()
            return True
        
        # Create database
        cursor.execute(
            sql.SQL("CREATE DATABASE {}").format(
                sql.Identifier(DB_NAME)
            )
        )
        print(f"✅ Database '{DB_NAME}' created successfully")
        
        cursor.close()
        conn.close()
        return True
        
    except psycopg2.OperationalError as e:
        print(f"❌ Error connecting to PostgreSQL: {e}")
        print("\nPlease ensure:")
        print("1. PostgreSQL is running")
        print("2. Connection parameters in .env are correct")
        print("3. User has privileges to create databases")
        return False
    except Exception as e:
        print(f"❌ Error creating database: {e}")
        return False

if __name__ == "__main__":
    print("=" * 60)
    print("PostgreSQL Database Creation Script")
    print("=" * 60)
    print(f"\nHost: {DB_HOST}")
    print(f"Port: {DB_PORT}")
    print(f"User: {DB_USER}")
    print(f"Database: {DB_NAME}")
    print()
    
    if create_database():
        print("\n✅ Database setup complete!")
        print("Next step: Run 'python scripts/init_postgres_data.py' to initialize with sample data")
    else:
        print("\n❌ Database setup failed!")
