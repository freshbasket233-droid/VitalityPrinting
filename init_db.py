"""
Database Initialization Script
Run this script to create the database and apply all migrations
"""

import os
import sys
from flask_migrate import init, migrate, upgrade

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app import create_app
from extensions import db

def initialize_database():
    """Initialize the database with migrations"""
    app = create_app()
    
    with app.app_context():
        print("🔧 Initializing database...")
        
        # Create migrations directory if it doesn't exist
        migrations_dir = os.path.join(os.path.dirname(__file__), 'migrations')
        if not os.path.exists(migrations_dir):
            print("📁 Creating migrations directory...")
            init()
        
        print("📝 Generating migration script...")
        try:
            migrate(message="Initial migration")
        except Exception as e:
            print(f"⚠️  Migration generation warning: {e}")
        
        print("⬆️  Applying migrations...")
        upgrade()
        
        print("✅ Database initialized successfully!")

if __name__ == "__main__":
    initialize_database()