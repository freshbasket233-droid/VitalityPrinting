"""
Extensions initialization.
"""
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
from flask_mail import Mail
from flask_caching import Cache
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
import warnings

db = SQLAlchemy()
login_manager = LoginManager()
mail = Mail()
cache = Cache()

# Suppress the in-memory storage warning for development
with warnings.catch_warnings():
    warnings.filterwarnings("ignore", category=UserWarning, module="flask_limiter")
    limiter = Limiter(key_func=get_remote_address, default_limits=["200 per day", "50 per hour"])