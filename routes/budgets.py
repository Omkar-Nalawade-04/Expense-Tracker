from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from datetime import date
from models import db, Budget, User
from utils.calculations import get_budget_overview
from routes.transactions import EXPENSE_CATEGORIES

budgets_bp = Blueprint('budgets', __name__)

@budgets_bp.route('/budgets')
@login_required
def index():
    today = date.today()
    selected_month = request.args.get('month', today.month, type=int)
    selected_year = request.args.get('year', today.year, type=int)

    overview = get_budget_overview(current_user.id, selected_month, selected_year)

    # Generate list of years for selection (past 2 years to next year)
    years = [today.year - 1, today.year, today.year + 1]

    # Available categories that haven't been budgeted yet in this month
    budgeted_cats = [item['category'] for item in overview['items']]
    available_categories = [cat for cat in EXPENSE_CATEGORIES if cat not in budgeted_cats]

    return render_template(
        'budgets.html',
        overview=overview,
        years=years,
        available_categories=available_categories,
        all_categories=EXPENSE_CATEGORIES,
        current_month=selected_month,
        current_year=selected_year
    )

@budgets_bp.route('/budgets/set-overall', methods=['POST'])
@login_required
def set_overall():
    amount_str = request.form.get('amount', '').strip()
    month = request.form.get('month', date.today().month, type=int)
    year = request.form.get('year', date.today().year, type=int)

    try:
        amount = float(amount_str)
        if amount <= 0:
            raise ValueError
    except (ValueError, TypeError):
        flash('Budget amount must be a positive number.', 'danger')
        return redirect(url_for('budgets.index', month=month, year=year))

    # Update or insert Overall budget record
    budget = Budget.query.filter_by(
        user_id=current_user.id,
        category='Overall',
        month=month,
        year=year
    ).first()

    if budget:
        budget.amount = amount
    else:
        budget = Budget(
            user_id=current_user.id,
            category='Overall',
            amount=amount,
            month=month,
            year=year
        )
        db.session.add(budget)

    # Also sync user default monthly_budget
    current_user.monthly_budget = amount
    db.session.commit()

    flash(f'Overall monthly budget of ₹{amount:,.2f} set successfully!', 'success')
    return redirect(url_for('budgets.index', month=month, year=year))

@budgets_bp.route('/budgets/add', methods=['POST'])
@login_required
def add():
    category = request.form.get('category', '').strip()
    amount_str = request.form.get('amount', '').strip()
    month = request.form.get('month', date.today().month, type=int)
    year = request.form.get('year', date.today().year, type=int)

    if not category:
        flash('Please select a valid expense category.', 'danger')
        return redirect(url_for('budgets.index', month=month, year=year))

    try:
        amount = float(amount_str)
        if amount <= 0:
            raise ValueError
    except (ValueError, TypeError):
        flash('Budget amount must be a positive number.', 'danger')
        return redirect(url_for('budgets.index', month=month, year=year))

    # Check if budget already exists for this category/month/year
    existing = Budget.query.filter_by(
        user_id=current_user.id,
        category=category,
        month=month,
        year=year
    ).first()

    if existing:
        existing.amount = amount
        flash(f'Budget for {category} updated to ₹{amount:,.2f}.', 'info')
    else:
        new_budget = Budget(
            user_id=current_user.id,
            category=category,
            amount=amount,
            month=month,
            year=year
        )
        db.session.add(new_budget)
        flash(f'Budget for {category} (₹{amount:,.2f}) created successfully.', 'success')

    db.session.commit()
    return redirect(url_for('budgets.index', month=month, year=year))

@budgets_bp.route('/budgets/edit/<int:id>', methods=['POST'])
@login_required
def edit(id):
    budget = Budget.query.filter_by(id=id, user_id=current_user.id).first_or_404()
    amount_str = request.form.get('amount', '').strip()

    try:
        amount = float(amount_str)
        if amount <= 0:
            raise ValueError
    except (ValueError, TypeError):
        flash('Budget amount must be a positive number.', 'danger')
        return redirect(url_for('budgets.index', month=budget.month, year=budget.year))

    budget.amount = amount
    db.session.commit()
    flash(f'Budget for {budget.category} updated to ₹{amount:,.2f}.', 'success')
    return redirect(url_for('budgets.index', month=budget.month, year=budget.year))

@budgets_bp.route('/budgets/delete/<int:id>', methods=['POST'])
@login_required
def delete(id):
    budget = Budget.query.filter_by(id=id, user_id=current_user.id).first_or_404()
    cat = budget.category
    m, y = budget.month, budget.year
    db.session.delete(budget)
    db.session.commit()
    flash(f'Budget for {cat} removed.', 'info')
    return redirect(url_for('budgets.index', month=m, year=y))

