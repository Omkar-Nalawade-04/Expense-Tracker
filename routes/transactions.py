from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from flask_login import login_required, current_user
from datetime import date, datetime
from models import db, Transaction
from utils.helpers import parse_date, get_category_meta, format_currency

transactions_bp = Blueprint('transactions', __name__)

EXPENSE_CATEGORIES = [
    "Food", "Transport", "Shopping", "Bills", "Entertainment",
    "Education", "Health", "Rent", "Subscriptions", "Other"
]

INCOME_CATEGORIES = [
    "Pocket Money", "Salary", "Freelance", "Gift", "Other"
]

@transactions_bp.route('/transactions')
@login_required
def index():
    # Filtering parameters
    search_query = request.args.get('q', '').strip()
    category_filter = request.args.get('category', '').strip()
    type_filter = request.args.get('type', '').strip().lower()
    start_date_str = request.args.get('start_date', '').strip()
    end_date_str = request.args.get('end_date', '').strip()
    sort_by = request.args.get('sort', 'date_desc')

    query = Transaction.query.filter_by(user_id=current_user.id)

    # Search filter
    if search_query:
        query = query.filter(
            (Transaction.title.ilike(f'%{search_query}%')) |
            (Transaction.description.ilike(f'%{search_query}%'))
        )

    # Category filter
    if category_filter and category_filter != 'all':
        query = query.filter(Transaction.category == category_filter)

    # Type filter
    if type_filter in ['income', 'expense']:
        query = query.filter(Transaction.type == type_filter)

    # Date range filters
    if start_date_str:
        try:
            s_date = datetime.strptime(start_date_str, '%Y-%m-%d').date()
            query = query.filter(Transaction.date >= s_date)
        except ValueError:
            pass

    if end_date_str:
        try:
            e_date = datetime.strptime(end_date_str, '%Y-%m-%d').date()
            query = query.filter(Transaction.date <= e_date)
        except ValueError:
            pass

    # Sorting
    if sort_by == 'date_asc':
        query = query.order_by(Transaction.date.asc(), Transaction.id.asc())
    elif sort_by == 'amount_desc':
        query = query.order_by(Transaction.amount.desc())
    elif sort_by == 'amount_asc':
        query = query.order_by(Transaction.amount.asc())
    else:  # default date_desc
        query = query.order_by(Transaction.date.desc(), Transaction.id.desc())

    transactions_list = query.all()

    # Calculate filtered totals
    total_income = sum(t.amount for t in transactions_list if t.type == 'income')
    total_expense = sum(t.amount for t in transactions_list if t.type == 'expense')
    net_total = total_income - total_expense

    # Decorate with meta
    decorated_transactions = []
    for tx in transactions_list:
        meta = get_category_meta(tx.category, tx.type)
        decorated_transactions.append({
            'id': tx.id,
            'title': tx.title,
            'amount': tx.amount,
            'formatted_amount': format_currency(tx.amount),
            'type': tx.type,
            'category': tx.category,
            'date': tx.date.strftime('%Y-%m-%d'),
            'display_date': tx.date.strftime('%d %b, %Y'),
            'description': tx.description or '',
            'icon': meta['icon'],
            'color': meta['color'],
            'bg': meta['bg']
        })

    return render_template(
        'transactions.html',
        transactions=decorated_transactions,
        total_income=format_currency(total_income),
        total_expense=format_currency(total_expense),
        net_total=format_currency(net_total),
        expense_categories=EXPENSE_CATEGORIES,
        income_categories=INCOME_CATEGORIES,
        selected_category=category_filter,
        selected_type=type_filter,
        search_query=search_query,
        start_date=start_date_str,
        end_date=end_date_str,
        sort_by=sort_by
    )

@transactions_bp.route('/transactions/add', methods=['GET', 'POST'])
@login_required
def add():
    if request.method == 'POST':
        title = request.form.get('title', '').strip()
        amount_str = request.form.get('amount', '').strip()
        tx_type = request.form.get('type', 'expense').strip().lower()
        category = request.form.get('category', '').strip()
        date_str = request.form.get('date', '').strip()
        description = request.form.get('description', '').strip()

        # Validation
        if not title:
            flash('Transaction title is required.', 'danger')
            return redirect(request.referrer or url_for('transactions.index'))

        try:
            amount = float(amount_str)
            if amount <= 0:
                raise ValueError
        except (ValueError, TypeError):
            flash('Amount must be a positive number greater than zero.', 'danger')
            return redirect(request.referrer or url_for('transactions.index'))

        if tx_type not in ['income', 'expense']:
            tx_type = 'expense'

        if not category:
            category = 'Other'

        tx_date = parse_date(date_str)

        transaction = Transaction(
            user_id=current_user.id,
            title=title,
            amount=amount,
            type=tx_type,
            category=category,
            date=tx_date,
            description=description if description else None
        )
        db.session.add(transaction)
        db.session.commit()

        flash(f'Transaction "{title}" (₹{amount:,.2f}) added successfully!', 'success')
        return redirect(request.referrer or url_for('transactions.index'))

    return render_template(
        'add_transaction.html',
        expense_categories=EXPENSE_CATEGORIES,
        income_categories=INCOME_CATEGORIES,
        today=date.today().strftime('%Y-%m-%d')
    )

@transactions_bp.route('/transactions/edit/<int:id>', methods=['POST'])
@login_required
def edit(id):
    transaction = Transaction.query.filter_by(id=id, user_id=current_user.id).first_or_404()

    title = request.form.get('title', '').strip()
    amount_str = request.form.get('amount', '').strip()
    tx_type = request.form.get('type', transaction.type).strip().lower()
    category = request.form.get('category', transaction.category).strip()
    date_str = request.form.get('date', '').strip()
    description = request.form.get('description', '').strip()

    if not title:
        flash('Transaction title is required.', 'danger')
        return redirect(url_for('transactions.index'))

    try:
        amount = float(amount_str)
        if amount <= 0:
            raise ValueError
    except (ValueError, TypeError):
        flash('Amount must be a positive number.', 'danger')
        return redirect(url_for('transactions.index'))

    transaction.title = title
    transaction.amount = amount
    transaction.type = tx_type
    transaction.category = category
    transaction.date = parse_date(date_str)
    transaction.description = description if description else None

    db.session.commit()
    flash(f'Transaction "{transaction.title}" updated successfully.', 'success')
    return redirect(url_for('transactions.index'))

@transactions_bp.route('/transactions/delete/<int:id>', methods=['POST'])
@login_required
def delete(id):
    transaction = Transaction.query.filter_by(id=id, user_id=current_user.id).first_or_404()
    title = transaction.title
    db.session.delete(transaction)
    db.session.commit()
    flash(f'Transaction "{title}" deleted successfully.', 'info')
    return redirect(request.referrer or url_for('transactions.index'))

