"""
Application factory and CLI commands.
"""
import os
from flask import Flask, render_template
from flask_migrate import Migrate
from config import Config, DevelopmentConfig, ProductionConfig
from extensions import db, login_manager, mail, cache, limiter
from models import User
import logging
from logging.handlers import RotatingFileHandler

def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)

    # Initialize extensions
    db.init_app(app)
    login_manager.init_app(app)
    mail.init_app(app)
    cache.init_app(app)
    limiter.init_app(app)
    
    # Only initialize migrate if not in quick start mode
    try:
        migrate = Migrate(app, db)
    except:
        pass

    # Login configuration
    login_manager.login_view = 'auth.login'
    login_manager.login_message_category = 'info'

    @login_manager.user_loader
    def load_user(user_id):
        return User.query.get(int(user_id))

    # Register blueprints
    try:
        from blueprints.auth import auth_bp
        from blueprints.shop import shop_bp
        from blueprints.cart import cart_bp
        from blueprints.user import user_bp
        from blueprints.admin import admin_bp
        
        app.register_blueprint(auth_bp)
        app.register_blueprint(shop_bp)
        app.register_blueprint(cart_bp, url_prefix='/cart')
        app.register_blueprint(user_bp, url_prefix='/user')
        app.register_blueprint(admin_bp, url_prefix='/admin')
    except Exception as e:
        print(f"Warning: Could not register blueprints: {e}")

    # Error handlers
    @app.errorhandler(404)
    def not_found_error(error):
        return render_template('errors/404.html'), 404

    @app.errorhandler(500)
    def internal_error(error):
        db.session.rollback()
        return render_template('errors/500.html'), 500

    return app

# Create app instance for direct execution
app = create_app()

if __name__ == '__main__':
    # Get port from environment or use default
    port = int(os.environ.get('PORT', 5000))
    
    # Run the app
    print("\n" + "="*50)
    print("💎 Vitality Printing Service")
    print("="*50)
    print(f"Server running on: http://localhost:{port}")
    print(f"Admin access: http://localhost:{port}/admin")
    print("Press CTRL+C to quit")
    print("="*50 + "\n")
    
    app.run(
        host='0.0.0.0',  # Listen on all interfaces
        port=port,
        debug=True,
        use_reloader=False  # Disable reloader for Pydroid
    )