from flask import Blueprint, render_template, jsonify, redirect, url_for
from flask_login import login_required, current_user
from utils.calculations import get_dashboard_summary, get_charts_data
from models import Category

dashboard_bp = Blueprint('dashboard', __name__)

@dashboard_bp.route('/')
def home():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard.index'))
    return redirect(url_for('auth.login'))

@dashboard_bp.route('/dashboard')
@login_required
def index():
    if not current_user.is_setup_completed:
        return redirect(url_for('auth.welcome'))

    summary = get_dashboard_summary(current_user.id)
    charts_data = get_charts_data(current_user.id)

    # Categories for quick modals
    expense_categories = [
        "Food", "Transport", "Shopping", "Bills", "Entertainment",
        "Education", "Health", "Rent", "Subscriptions", "Other"
    ]
    income_categories = ["Pocket Money", "Salary", "Freelance", "Gift", "Other"]

    return render_template(
        'dashboard.html',
        summary=summary,
        charts_data=charts_data,
        expense_categories=expense_categories,
        income_categories=income_categories
    )

@dashboard_bp.route('/api/charts')
@login_required
def api_charts():
    charts_data = get_charts_data(current_user.id)
    return jsonify(charts_data)

