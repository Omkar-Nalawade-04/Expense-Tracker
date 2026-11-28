import os

basedir = os.path.abspath(os.path.dirname(__file__))

class Config:
    """Base application configuration."""
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'spendr-super-secure-key-college-mini-project-2026'
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL') or \
        'sqlite:///' + os.path.join(basedir, 'database.db')
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    WTF_CSRF_ENABLED = True
    WTF_CSRF_TIME_LIMIT = None  # No strict expiration to ensure smooth presentation/evaluation
    
    # Application Defaults
    APP_NAME = "Spendr"
    CURRENCY_SYMBOL = "₹"
    DEFAULT_THEME = "dark"

