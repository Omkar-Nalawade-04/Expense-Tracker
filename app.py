import os
from flask import Flask, render_template, request, flash, redirect, url_for
from flask_login import LoginManager
from flask_wtf.csrf import CSRFProtect, CSRFError
from datetime import date, datetime

from config import Config
from models import db, User
from routes import register_blueprints
from utils.demo_data import seed_demo_user

def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)

    # Initialize extensions
    db.init_app(app)
    
    csrf = CSRFProtect(app)
    
    login_manager = LoginManager()
    login_manager.login_view = 'auth.login'
    login_manager.login_message = 'Please log in to access this page.'
    login_manager.login_message_category = 'warning'
    login_manager.init_app(app)

    @login_manager.user_loader
    def load_user(user_id):
        return User.query.get(int(user_id))

    # Register all application route blueprints
    register_blueprints(app)

    # Inject global context variables into templates
    @app.context_processor
    def inject_globals():
        return {
            'app_name': app.config.get('APP_NAME', 'Spendr'),
            'currency_symbol': '₹',
            'today_date': date.today(),
            'current_year': datetime.now().year
        }

    # Error Handlers
    @app.errorhandler(404)
    def page_not_found(e):
        return render_template('404.html'), 404

    @app.errorhandler(CSRFError)
    def handle_csrf_error(e):
        flash('Session security token expired or missing. Please submit again.', 'danger')
        return redirect(request.referrer or url_for('auth.login'))

    @app.errorhandler(500)
    def internal_server_error(e):
        return render_template('404.html', error_code=500, error_message="Internal Server Error"), 500

    # Auto-create tables and verify demo data
    with app.app_context():
        db.create_all()
        try:
            seed_demo_user()
        except Exception as ex:
            print(f"Demo seeding notice: {ex}")

    return app

app = create_app()

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)

