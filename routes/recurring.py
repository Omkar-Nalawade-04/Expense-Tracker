from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from datetime import date
from models import db, RecurringBill, Transaction
from utils.helpers import parse_date, format_currency
from routes.transactions import EXPENSE_CATEGORIES

recurring_bp = Blueprint('recurring', __name__)

@recurring_bp.route('/recurring')
@login_required
def index():
    bills = RecurringBill.query.filter_by(user_id=current_user.id)\
        .order_by(RecurringBill.next_due_date.asc()).all()

    today = date.today()
    overdue_bills = [b for b in bills if b.next_due_date < today and b.status != 'Paid']
    upcoming_bills = [b for b in bills if b.next_due_date >= today]

    total_monthly_committed = sum(
        b.amount if b.frequency == 'Monthly' else (b.amount * 4 if b.frequency == 'Weekly' else b.amount / 12)
        for b in bills
    )

    return render_template(
        'recurring.html',
        bills=bills,
        overdue_bills=overdue_bills,
        upcoming_bills=upcoming_bills,
        total_monthly_committed=format_currency(total_monthly_committed),
        categories=EXPENSE_CATEGORIES,
        today=today.strftime('%Y-%m-%d')
    )

@recurring_bp.route('/recurring/add', methods=['POST'])
@login_required
def add():
    name = request.form.get('name', '').strip()
    amount_str = request.form.get('amount', '').strip()
    category = request.form.get('category', 'Bills').strip()
    frequency = request.form.get('frequency', 'Monthly').strip()
    next_due_date_str = request.form.get('next_due_date', '').strip()
    notes = request.form.get('notes', '').strip()

    if not name:
        flash('Bill name is required.', 'danger')
        return redirect(url_for('recurring.index'))

    try:
        amount = float(amount_str)
        if amount <= 0:
            raise ValueError
    except (ValueError, TypeError):
        flash('Amount must be a positive number.', 'danger')
        return redirect(url_for('recurring.index'))

    due_date = parse_date(next_due_date_str)

    bill = RecurringBill(
        user_id=current_user.id,
        name=name,
        amount=amount,
        category=category,
        frequency=frequency,
        next_due_date=due_date,
        status='Unpaid',
        notes=notes if notes else None
    )
    db.session.add(bill)
    db.session.commit()

    flash(f'Recurring bill "{name}" (₹{amount:,.2f}) added.', 'success')
    return redirect(url_for('recurring.index'))

@recurring_bp.route('/recurring/pay/<int:id>', methods=['POST'])
@login_required
def pay(id):
    bill = RecurringBill.query.filter_by(id=id, user_id=current_user.id).first_or_404()
    today = date.today()

    # Prevent accidental duplicate payment on the same day if already paid today
    if bill.last_paid_date == today:
        flash(f'Bill "{bill.name}" was already marked as paid today.', 'warning')
        return redirect(url_for('recurring.index'))

    # Automatically create a corresponding expense transaction
    tx = Transaction(
        user_id=current_user.id,
        title=f"Paid Bill: {bill.name}",
        amount=bill.amount,
        type="expense",
        category=bill.category,
        date=today,
        description=f"Automated recurring bill payment for {bill.frequency} {bill.name}",
        recurring_bill_id=bill.id
    )
    db.session.add(tx)

    # Advance next due date automatically
    bill.advance_due_date()
    db.session.commit()

    flash(f'Payment of ₹{bill.amount:,.2f} for "{bill.name}" recorded as expense! Next due date updated to {bill.next_due_date.strftime("%d %b, %Y")}.', 'success')
    return redirect(url_for('recurring.index'))

@recurring_bp.route('/recurring/edit/<int:id>', methods=['POST'])
@login_required
def edit(id):
    bill = RecurringBill.query.filter_by(id=id, user_id=current_user.id).first_or_404()

    name = request.form.get('name', '').strip()
    amount_str = request.form.get('amount', '').strip()
    category = request.form.get('category', bill.category).strip()
    frequency = request.form.get('frequency', bill.frequency).strip()
    next_due_date_str = request.form.get('next_due_date', '').strip()
    notes = request.form.get('notes', '').strip()

    if not name:
        flash('Bill name is required.', 'danger')
        return redirect(url_for('recurring.index'))

    try:
        amount = float(amount_str)
        if amount <= 0:
            raise ValueError
    except (ValueError, TypeError):
        flash('Amount must be a positive number.', 'danger')
        return redirect(url_for('recurring.index'))

    bill.name = name
    bill.amount = amount
    bill.category = category
    bill.frequency = frequency
    bill.next_due_date = parse_date(next_due_date_str)
    bill.notes = notes if notes else None

    # Reset status if future date
    if bill.next_due_date >= date.today():
        bill.status = 'Unpaid'

    db.session.commit()
    flash(f'Bill "{bill.name}" updated successfully.', 'success')
    return redirect(url_for('recurring.index'))

@recurring_bp.route('/recurring/delete/<int:id>', methods=['POST'])
@login_required
def delete(id):
    bill = RecurringBill.query.filter_by(id=id, user_id=current_user.id).first_or_404()
    name = bill.name
    db.session.delete(bill)
    db.session.commit()
    flash(f'Recurring bill "{name}" removed.', 'info')
    return redirect(url_for('recurring.index'))

