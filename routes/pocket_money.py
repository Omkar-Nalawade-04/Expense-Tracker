from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from datetime import date
from models import db, PocketMoneyConfig, PocketMoneyEntry, Transaction
from utils.calculations import get_pocket_money_stats
from utils.helpers import parse_date

pocket_money_bp = Blueprint('pocket_money', __name__)

@pocket_money_bp.route('/pocket-money')
@login_required
def index():
    stats = get_pocket_money_stats(current_user.id)
    return render_template('pocket_money.html', stats=stats, today=date.today().strftime('%Y-%m-%d'))

@pocket_money_bp.route('/pocket-money/config', methods=['POST'])
@login_required
def update_config():
    period_type = request.form.get('period_type', 'Monthly').strip()
    base_allowance_str = request.form.get('base_allowance', '0').strip()

    try:
        base_allowance = float(base_allowance_str)
        if base_allowance < 0:
            raise ValueError
    except ValueError:
        flash('Base allowance must be a valid positive number.', 'danger')
        return redirect(url_for('pocket_money.index'))

    if period_type not in ['Weekly', 'Monthly']:
        period_type = 'Monthly'

    config = PocketMoneyConfig.query.filter_by(user_id=current_user.id).first()
    if not config:
        config = PocketMoneyConfig(
            user_id=current_user.id,
            period_type=period_type,
            base_allowance=base_allowance
        )
        db.session.add(config)
    else:
        config.period_type = period_type
        config.base_allowance = base_allowance

    db.session.commit()
    flash('Pocket money settings updated successfully!', 'success')
    return redirect(url_for('pocket_money.index'))

@pocket_money_bp.route('/pocket-money/add', methods=['POST'])
@login_required
def add_entry():
    amount_str = request.form.get('amount', '').strip()
    source = request.form.get('source', 'Parents').strip()
    date_str = request.form.get('date', '').strip()
    notes = request.form.get('notes', '').strip()
    sync_transaction = bool(request.form.get('sync_transaction'))

    try:
        amount = float(amount_str)
        if amount <= 0:
            raise ValueError
    except (ValueError, TypeError):
        flash('Amount must be greater than zero.', 'danger')
        return redirect(url_for('pocket_money.index'))

    entry_date = parse_date(date_str)

    entry = PocketMoneyEntry(
        user_id=current_user.id,
        amount=amount,
        source=source if source else "Parents",
        date=entry_date,
        notes=notes if notes else None
    )
    db.session.add(entry)

    # If synced, also record in transactions as an income
    if sync_transaction:
        tx = Transaction(
            user_id=current_user.id,
            title=f"Pocket Money ({source})",
            amount=amount,
            type="income",
            category="Pocket Money",
            date=entry_date,
            description=notes if notes else f"Received from {source}"
        )
        db.session.add(tx)

    db.session.commit()
    flash(f'Logged pocket money of ₹{amount:,.2f} from {source}!', 'success')
    return redirect(url_for('pocket_money.index'))

@pocket_money_bp.route('/pocket-money/delete/<int:id>', methods=['POST'])
@login_required
def delete_entry(id):
    entry = PocketMoneyEntry.query.filter_by(id=id, user_id=current_user.id).first_or_404()
    db.session.delete(entry)
    db.session.commit()
    flash('Allowance record removed.', 'info')
    return redirect(url_for('pocket_money.index'))

