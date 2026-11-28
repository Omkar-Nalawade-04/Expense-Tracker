from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from datetime import date
from models import db, Goal
from utils.helpers import parse_date, format_currency

goals_bp = Blueprint('goals', __name__)

@goals_bp.route('/goals')
@login_required
def index():
    goals = Goal.query.filter_by(user_id=current_user.id).order_by(Goal.target_date.asc()).all()

    total_target = sum(g.target_amount for g in goals)
    total_saved = sum(g.current_amount for g in goals)
    overall_progress = round((total_saved / total_target) * 100, 1) if total_target > 0 else 0.0

    return render_template(
        'goals.html',
        goals=goals,
        total_target=format_currency(total_target),
        total_saved=format_currency(total_saved),
        overall_progress=min(100.0, overall_progress),
        today=date.today().strftime('%Y-%m-%d')
    )

@goals_bp.route('/goals/add', methods=['POST'])
@login_required
def add():
    name = request.form.get('name', '').strip()
    target_amount_str = request.form.get('target_amount', '').strip()
    initial_amount_str = request.form.get('current_amount', '0').strip()
    target_date_str = request.form.get('target_date', '').strip()
    category = request.form.get('category', 'General').strip()
    description = request.form.get('description', '').strip()

    if not name:
        flash('Goal title is required.', 'danger')
        return redirect(url_for('goals.index'))

    try:
        target_amount = float(target_amount_str)
        if target_amount <= 0:
            raise ValueError
    except (ValueError, TypeError):
        flash('Target amount must be a positive number.', 'danger')
        return redirect(url_for('goals.index'))

    try:
        current_amount = float(initial_amount_str) if initial_amount_str else 0.0
        if current_amount < 0:
            raise ValueError
    except ValueError:
        current_amount = 0.0

    target_date = parse_date(target_date_str)

    goal = Goal(
        user_id=current_user.id,
        name=name,
        target_amount=target_amount,
        current_amount=current_amount,
        target_date=target_date,
        category=category,
        description=description if description else None,
        is_completed=(current_amount >= target_amount)
    )
    db.session.add(goal)
    db.session.commit()

    flash(f'Savings goal "{name}" of ₹{target_amount:,.2f} created successfully!', 'success')
    return redirect(url_for('goals.index'))

@goals_bp.route('/goals/edit/<int:id>', methods=['POST'])
@login_required
def edit(id):
    goal = Goal.query.filter_by(id=id, user_id=current_user.id).first_or_404()

    name = request.form.get('name', '').strip()
    target_amount_str = request.form.get('target_amount', '').strip()
    target_date_str = request.form.get('target_date', '').strip()
    category = request.form.get('category', goal.category).strip()
    description = request.form.get('description', '').strip()

    if not name:
        flash('Goal title is required.', 'danger')
        return redirect(url_for('goals.index'))

    try:
        target_amount = float(target_amount_str)
        if target_amount <= 0:
            raise ValueError
    except (ValueError, TypeError):
        flash('Target amount must be a positive number.', 'danger')
        return redirect(url_for('goals.index'))

    goal.name = name
    goal.target_amount = target_amount
    goal.target_date = parse_date(target_date_str)
    goal.category = category
    goal.description = description if description else None
    goal.is_completed = (goal.current_amount >= goal.target_amount)

    db.session.commit()
    flash(f'Goal "{goal.name}" updated successfully.', 'success')
    return redirect(url_for('goals.index'))

@goals_bp.route('/goals/add-money/<int:id>', methods=['POST'])
@login_required
def add_money(id):
    goal = Goal.query.filter_by(id=id, user_id=current_user.id).first_or_404()
    amount_str = request.form.get('amount', '').strip()

    try:
        amount = float(amount_str)
        if amount <= 0:
            raise ValueError
    except (ValueError, TypeError):
        flash('Amount to deposit must be greater than zero.', 'danger')
        return redirect(url_for('goals.index'))

    goal.current_amount += amount
    if goal.current_amount >= goal.target_amount:
        goal.is_completed = True
        flash(f'🎉 Congratulations! You reached your goal for "{goal.name}" by adding ₹{amount:,.2f}!', 'success')
    else:
        flash(f'Added ₹{amount:,.2f} to "{goal.name}". Progress: {goal.percentage}%.', 'success')

    db.session.commit()
    return redirect(url_for('goals.index'))

@goals_bp.route('/goals/withdraw-money/<int:id>', methods=['POST'])
@login_required
def withdraw_money(id):
    goal = Goal.query.filter_by(id=id, user_id=current_user.id).first_or_404()
    amount_str = request.form.get('amount', '').strip()

    try:
        amount = float(amount_str)
        if amount <= 0:
            raise ValueError
    except (ValueError, TypeError):
        flash('Withdrawal amount must be greater than zero.', 'danger')
        return redirect(url_for('goals.index'))

    if amount > goal.current_amount:
        flash(f'Cannot withdraw ₹{amount:,.2f}. Current balance in this goal is only ₹{goal.current_amount:,.2f}.', 'danger')
        return redirect(url_for('goals.index'))

    goal.current_amount -= amount
    if goal.current_amount < goal.target_amount:
        goal.is_completed = False

    db.session.commit()
    flash(f'Withdrew ₹{amount:,.2f} from "{goal.name}". Remaining saved: ₹{goal.current_amount:,.2f}.', 'info')
    return redirect(url_for('goals.index'))

@goals_bp.route('/goals/delete/<int:id>', methods=['POST'])
@login_required
def delete(id):
    goal = Goal.query.filter_by(id=id, user_id=current_user.id).first_or_404()
    name = goal.name
    db.session.delete(goal)
    db.session.commit()
    flash(f'Goal "{name}" has been deleted.', 'info')
    return redirect(url_for('goals.index'))

