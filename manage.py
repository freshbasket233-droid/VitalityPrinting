"""
Database Management CLI Tool
Usage: python manage.py [command]
Commands: init, migrate, upgrade, downgrade, seed, reset
"""

import os
import sys
import click
from flask_migrate import init, migrate, upgrade, downgrade, stamp
from flask.cli import FlaskGroup

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from app import create_app
from extensions import db

app = create_app()

@click.group()
def cli():
    """Database management commands"""
    pass

@cli.command()
def init_db():
    """Initialize database and migrations"""
    with app.app_context():
        print("🔧 Creating migrations directory...")
        migrations_dir = os.path.join(os.path.dirname(__file__), 'migrations')
        if not os.path.exists(migrations_dir):
            init()
            print("✅ Migrations directory created")
        else:
            print("⚠️  Migrations directory already exists")

@cli.command()
def migrate():
    """Generate new migration"""
    with app.app_context():
        print("📝 Generating migration...")
        migrate(message="Auto-generated migration")
        print("✅ Migration generated")

@cli.command()
def upgrade():
    """Apply migrations"""
    with app.app_context():
        print("⬆️  Applying migrations...")
        upgrade()
        print("✅ Database upgraded")

@cli.command()
def downgrade():
    """Rollback last migration"""
    with app.app_context():
        print("⬇️  Rolling back migration...")
        downgrade()
        print("✅ Database downgraded")

@cli.command()
def seed():
    """Seed database with sample data"""
    from seed import seed_database
    with app.app_context():
        print("🌱 Seeding database...")
        seed_database()
        print("✅ Database seeded")

@cli.command()
def reset():
    """Reset database (drop all tables and recreate)"""
    with app.app_context():
        print("⚠️  WARNING: This will delete all data!")
        confirm = input("Type 'YES' to confirm: ")
        if confirm == "YES":
            print("🗑️  Dropping all tables...")
            db.drop_all()
            print("📁 Creating tables...")
            db.create_all()
            print("✅ Database reset complete")
        else:
            print("❌ Reset cancelled")

@cli.command()
def status():
    """Show database status"""
    with app.app_context():
        from models import User, PrintProduct, Order, Category
        
        print("\n📊 Database Status")
        print("=" * 40)
        print(f"Users: {User.query.count()}")
        print(f"Products: {PrintProduct.query.count()}")
        print(f"Orders: {Order.query.count()}")
        print(f"Categories: {Category.query.count()}")
        print(f"Reviews: {Review.query.count() if 'Review' in dir() else 0}")
        print("=" * 40)

if __name__ == '__main__':
    cli()