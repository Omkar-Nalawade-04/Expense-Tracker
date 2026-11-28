from .auth import auth_bp
from .dashboard import dashboard_bp
from .transactions import transactions_bp
from .budgets import budgets_bp
from .goals import goals_bp
from .insights import insights_bp
from .recurring import recurring_bp
from .pocket_money import pocket_money_bp
from .reports import reports_bp
from .settings import settings_bp

def register_blueprints(app):
    app.register_blueprint(auth_bp)
    app.register_blueprint(dashboard_bp)
    app.register_blueprint(transactions_bp)
    app.register_blueprint(budgets_bp)
    app.register_blueprint(goals_bp)
    app.register_blueprint(insights_bp)
    app.register_blueprint(recurring_bp)
    app.register_blueprint(pocket_money_bp)
    app.register_blueprint(reports_bp)
    app.register_blueprint(settings_bp)

