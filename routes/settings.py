from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from flask_login import login_required, current_user
from models import db, User, Transaction, Budget, Goal, RecurringBill, PocketMoneyEntry, Category
from utils.demo_data import populate_user_demo_data, reset_demo_user
from routes.transactions import EXPENSE_CATEGORIES, INCOME_CATEGORIES

settings_bp = Blueprint('settings', __name__)

@settings_bp.route('/settings')
@login_required
def index():
    user_categories = Category.query.filter_by(user_id=current_user.id).all()
    return render_template(
        'settings.html',
        default_expense_cats=EXPENSE_CATEGORIES,
        default_income_cats=INCOME_CATEGORIES,
        user_categories=user_categories
    )

@settings_bp.route('/settings/profile', methods=['POST'])
@login_required
def update_profile():
    name = request.form.get('name', '').strip()
    income_str = request.form.get('monthly_income', '0').strip()
    budget_str = request.form.get('monthly_budget', '0').strip()

    if not name:
        flash('Full name cannot be blank.', 'danger')
        return redirect(url_for('settings.index'))

    try:
        monthly_income = float(income_str)
        monthly_budget = float(budget_str)
        if monthly_income < 0 or monthly_budget < 0:
            raise ValueError
    except ValueError:
        flash('Monthly income and budget must be positive numbers.', 'danger')
        return redirect(url_for('settings.index'))

    current_user.name = name
    current_user.monthly_income = monthly_income
    current_user.monthly_budget = monthly_budget
    db.session.commit()

    flash('Profile and financial preferences updated successfully!', 'success')
    return redirect(url_for('settings.index'))

@settings_bp.route('/settings/change-password', methods=['POST'])
@login_required
def change_password():
    current_password = request.form.get('current_password', '')
    new_password = request.form.get('new_password', '')
    confirm_password = request.form.get('confirm_password', '')

    if not current_user.check_password(current_password):
        flash('Current password is incorrect.', 'danger')
        return redirect(url_for('settings.index'))

    if len(new_password) < 6:
        flash('New password must be at least 6 characters long.', 'danger')
        return redirect(url_for('settings.index'))

    if new_password != confirm_password:
        flash('New passwords do not match.', 'danger')
        return redirect(url_for('settings.index'))

    current_user.set_password(new_password)
    db.session.commit()

    flash('Password changed successfully!', 'success')
    return redirect(url_for('settings.index'))

@settings_bp.route('/settings/theme', methods=['POST'])
@login_required
def set_theme():
    """Toggle or set theme preference (supports form POST and AJAX)."""
    theme = request.form.get('theme') or request.json.get('theme', 'dark')
    if theme in ['dark', 'light']:
        current_user.theme_preference = theme
        db.session.commit()
        if request.is_json:
            return jsonify({'success': True, 'theme': theme})
        flash(f'Theme switched to {theme.capitalize()} mode.', 'info')
    return redirect(url_for('settings.index'))

@settings_bp.route('/settings/category/add', methods=['POST'])
@login_required
def add_category():
    name = request.form.get('name', '').strip()
    cat_type = request.form.get('type', 'expense').strip().lower()
    color = request.form.get('color', '#3b82f6').strip()
    icon = request.form.get('icon', 'bi-tag-fill').strip()

    if not name:
        flash('Category name is required.', 'danger')
        return redirect(url_for('settings.index'))

    cat = Category(
        user_id=current_user.id,
        name=name,
        type=cat_type,
        color=color,
        icon=icon,
        is_default=False
    )
    db.session.add(cat)
    db.session.commit()

    flash(f'Custom category "{name}" added.', 'success')
    return redirect(url_for('settings.index'))

@settings_bp.route('/settings/category/delete/<int:id>', methods=['POST'])
@login_required
def delete_category(id):
    cat = Category.query.filter_by(id=id, user_id=current_user.id).first_or_404()
    name = cat.name
    db.session.delete(cat)
    db.session.commit()
    flash(f'Category "{name}" deleted.', 'info')
    return redirect(url_for('settings.index'))

@settings_bp.route('/settings/reset-demo-data', methods=['POST'])
@login_required
def reset_demo():
    """Resets user data to realistic demo data."""
    reset_demo_user(current_user.id)
    flash('Account successfully re-populated with realistic Indian college student sample data!', 'success')
    return redirect(url_for('dashboard.index'))

@settings_bp.route('/settings/reset-account-data', methods=['POST'])
@login_required
def reset_account():
    """Wipes all financial records for current user while keeping their account."""
    Transaction.query.filter_by(user_id=current_user.id).delete()
    Budget.query.filter_by(user_id=current_user.id).delete()
    Goal.query.filter_by(user_id=current_user.id).delete()
    RecurringBill.query.filter_by(user_id=current_user.id).delete()
    PocketMoneyEntry.query.filter_by(user_id=current_user.id).delete()
    Category.query.filter_by(user_id=current_user.id).delete()
    
    current_user.monthly_income = 0.0
    current_user.monthly_budget = 0.0
    db.session.commit()

    flash('All your financial records have been cleared. You have a fresh slate.', 'info')
    return redirect(url_for('dashboard.index'))

