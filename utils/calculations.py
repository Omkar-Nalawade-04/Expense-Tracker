from datetime import date, datetime, timedelta
import calendar
from sqlalchemy import func, extract
from models import db, Transaction, Budget, Goal, RecurringBill, PocketMoneyConfig, PocketMoneyEntry, User
from .helpers import get_category_meta, format_currency

def get_dashboard_summary(user_id):
    """Calculates all key statistics for the dashboard."""
    today = date.today()
    current_year = today.year
    current_month = today.month

    # Total Balance: All-time Income - All-time Expense
    total_income = db.session.query(func.coalesce(func.sum(Transaction.amount), 0.0))\
        .filter(Transaction.user_id == user_id, Transaction.type == 'income').scalar()
    
    total_expense = db.session.query(func.coalesce(func.sum(Transaction.amount), 0.0))\
        .filter(Transaction.user_id == user_id, Transaction.type == 'expense').scalar()
    
    total_balance = total_income - total_expense

    # Current Month Income and Expense
    month_income = db.session.query(func.coalesce(func.sum(Transaction.amount), 0.0))\
        .filter(
            Transaction.user_id == user_id,
            Transaction.type == 'income',
            extract('year', Transaction.date) == current_year,
            extract('month', Transaction.date) == current_month
        ).scalar()

    month_expense = db.session.query(func.coalesce(func.sum(Transaction.amount), 0.0))\
        .filter(
            Transaction.user_id == user_id,
            Transaction.type == 'expense',
            extract('year', Transaction.date) == current_year,
            extract('month', Transaction.date) == current_month
        ).scalar()

    # User Budget Info
    user = User.query.get(user_id)
    # Check if there is an explicit Overall budget for this month
    overall_budget_obj = Budget.query.filter_by(
        user_id=user_id,
        category='Overall',
        month=current_month,
        year=current_year
    ).first()

    if overall_budget_obj and overall_budget_obj.amount > 0:
        monthly_budget = overall_budget_obj.amount
    elif user and user.monthly_budget > 0:
        monthly_budget = user.monthly_budget
    else:
        # Sum of category budgets for this month
        cat_budgets_sum = db.session.query(func.coalesce(func.sum(Budget.amount), 0.0))\
            .filter(
                Budget.user_id == user_id,
                Budget.category != 'Overall',
                Budget.month == current_month,
                Budget.year == current_year
            ).scalar()
        monthly_budget = cat_budgets_sum if cat_budgets_sum > 0 else 0.0

    remaining_budget = max(0.0, monthly_budget - month_expense) if monthly_budget > 0 else 0.0
    budget_pct = min(100.0, round((month_expense / monthly_budget) * 100, 1)) if monthly_budget > 0 else 0.0

    # Top Spending Category this month
    top_cat_query = db.session.query(
        Transaction.category,
        func.sum(Transaction.amount).label('total')
    ).filter(
        Transaction.user_id == user_id,
        Transaction.type == 'expense',
        extract('year', Transaction.date) == current_year,
        extract('month', Transaction.date) == current_month
    ).group_by(Transaction.category)\
     .order_by(func.sum(Transaction.amount).desc())\
     .first()

    top_category = {
        'name': top_cat_query[0] if top_cat_query else "None",
        'amount': top_cat_query[1] if top_cat_query else 0.0
    }

    # Recent Transactions (last 6)
    recent_transactions = Transaction.query.filter_by(user_id=user_id)\
        .order_by(Transaction.date.desc(), Transaction.id.desc())\
        .limit(6).all()

    # Process recent transactions with meta
    recent_list = []
    for tx in recent_transactions:
        meta = get_category_meta(tx.category, tx.type)
        recent_list.append({
            'id': tx.id,
            'title': tx.title,
            'amount': tx.amount,
            'formatted_amount': format_currency(tx.amount),
            'type': tx.type,
            'category': tx.category,
            'date': tx.date.strftime('%d %b, %Y'),
            'icon': meta['icon'],
            'color': meta['color'],
            'bg': meta['bg']
        })

    # Active savings goals (up to 3)
    active_goals = Goal.query.filter_by(user_id=user_id, is_completed=False)\
        .order_by(Goal.target_date.asc()).limit(3).all()

    # Upcoming bills (next 7-30 days)
    upcoming_bills = RecurringBill.query.filter(
        RecurringBill.user_id == user_id,
        RecurringBill.status != 'Paid'
    ).order_by(RecurringBill.next_due_date.asc()).limit(3).all()

    return {
        'total_balance': total_balance,
        'formatted_total_balance': format_currency(total_balance),
        'month_income': month_income,
        'formatted_month_income': format_currency(month_income),
        'month_expense': month_expense,
        'formatted_month_expense': format_currency(month_expense),
        'monthly_budget': monthly_budget,
        'formatted_monthly_budget': format_currency(monthly_budget),
        'remaining_budget': remaining_budget,
        'formatted_remaining_budget': format_currency(remaining_budget),
        'budget_pct': budget_pct,
        'top_category': top_category,
        'recent_transactions': recent_list,
        'active_goals': active_goals,
        'upcoming_bills': upcoming_bills,
        'month_name': today.strftime('%B %Y')
    }

def get_charts_data(user_id):
    """Prepares structured JSON datasets for Chart.js on the dashboard and insights."""
    today = date.today()

    # 1. Six-Month Trend (Income vs Expense)
    six_month_labels = []
    six_month_income = []
    six_month_expense = []

    # Generate list of past 6 months from oldest to current
    for i in range(5, -1, -1):
        # Calculate year and month offset
        month_offset = today.month - i
        year_offset = today.year
        while month_offset <= 0:
            month_offset += 12
            year_offset -= 1
        
        month_name = calendar.month_abbr[month_offset]
        label = f"{month_name} '{str(year_offset)[2:]}"
        six_month_labels.append(label)

        inc = db.session.query(func.coalesce(func.sum(Transaction.amount), 0.0))\
            .filter(
                Transaction.user_id == user_id,
                Transaction.type == 'income',
                extract('year', Transaction.date) == year_offset,
                extract('month', Transaction.date) == month_offset
            ).scalar()

        exp = db.session.query(func.coalesce(func.sum(Transaction.amount), 0.0))\
            .filter(
                Transaction.user_id == user_id,
                Transaction.type == 'expense',
                extract('year', Transaction.date) == year_offset,
                extract('month', Transaction.date) == month_offset
            ).scalar()

        six_month_income.append(float(inc))
        six_month_expense.append(float(exp))

    # 2. Current Month Expense by Category (Doughnut Chart)
    current_year = today.year
    current_month = today.month

    cat_breakdown = db.session.query(
        Transaction.category,
        func.sum(Transaction.amount).label('total')
    ).filter(
        Transaction.user_id == user_id,
        Transaction.type == 'expense',
        extract('year', Transaction.date) == current_year,
        extract('month', Transaction.date) == current_month
    ).group_by(Transaction.category)\
     .order_by(func.sum(Transaction.amount).desc()).all()

    doughnut_labels = []
    doughnut_data = []
    doughnut_colors = []

    for item in cat_breakdown:
        doughnut_labels.append(item[0])
        doughnut_data.append(float(item[1]))
        meta = get_category_meta(item[0], "expense")
        doughnut_colors.append(meta['color'])

    # If empty, provide placeholder for chart rendering
    if not doughnut_data:
        doughnut_labels = ["No Expenses Yet"]
        doughnut_data = [1]
        doughnut_colors = ["#475569"]

    # 3. Monthly Cumulative Expense Trend Line (Days 1 to today/end of month)
    days_in_month = calendar.monthrange(current_year, current_month)[1]
    last_day_to_show = today.day  # up to today for current month

    line_labels = [f"{d} {calendar.month_abbr[current_month]}" for d in range(1, last_day_to_show + 1)]
    
    # Query all expenses for current month grouped by day
    daily_expenses_query = db.session.query(
        extract('day', Transaction.date).label('day'),
        func.sum(Transaction.amount).label('total')
    ).filter(
        Transaction.user_id == user_id,
        Transaction.type == 'expense',
        extract('year', Transaction.date) == current_year,
        extract('month', Transaction.date) == current_month
    ).group_by(extract('day', Transaction.date)).all()

    daily_dict = {int(item.day): float(item.total) for item in daily_expenses_query}

    cumulative_expense_data = []
    daily_expense_data = []
    running_total = 0.0

    for d in range(1, last_day_to_show + 1):
        day_amt = daily_dict.get(d, 0.0)
        daily_expense_data.append(day_amt)
        running_total += day_amt
        cumulative_expense_data.append(running_total)

    return {
        'bar': {
            'labels': six_month_labels,
            'income': six_month_income,
            'expense': six_month_expense
        },
        'doughnut': {
            'labels': doughnut_labels,
            'data': doughnut_data,
            'colors': doughnut_colors
        },
        'line': {
            'labels': line_labels,
            'cumulative': cumulative_expense_data,
            'daily': daily_expense_data
        }
    }

def get_budget_overview(user_id, month=None, year=None):
    """Calculates budget progress for all categories for a selected month & year."""
    today = date.today()
    month = int(month) if month else today.month
    year = int(year) if year else today.year

    # Get all budget records for user and month/year
    budgets = Budget.query.filter_by(user_id=user_id, month=month, year=year).all()
    user = User.query.get(user_id)

    # Get spending per category for this month
    expenses_by_cat = db.session.query(
        Transaction.category,
        func.sum(Transaction.amount).label('total')
    ).filter(
        Transaction.user_id == user_id,
        Transaction.type == 'expense',
        extract('year', Transaction.date) == year,
        extract('month', Transaction.date) == month
    ).group_by(Transaction.category).all()

    spending_map = {item.category: float(item.total) for item in expenses_by_cat}
    total_spent_month = sum(spending_map.values())

    budget_items = []
    overall_budget_amount = 0.0

    for b in budgets:
        if b.category == 'Overall':
            overall_budget_amount = b.amount
            continue
        
        spent = spending_map.get(b.category, 0.0)
        remaining = max(0.0, b.amount - spent)
        pct = round((spent / b.amount) * 100, 1) if b.amount > 0 else 0.0

        if pct < 80:
            status = 'Safe'
            badge_class = 'badge-safe'
            bar_color = 'var(--safe-green)'
        elif 80 <= pct < 100:
            status = 'Warning'
            badge_class = 'badge-warning'
            bar_color = 'var(--warning-amber)'
        else:
            status = 'Exceeded'
            badge_class = 'badge-exceeded'
            bar_color = 'var(--expense-red)'

        meta = get_category_meta(b.category, 'expense')

        budget_items.append({
            'id': b.id,
            'category': b.category,
            'budget_amount': b.amount,
            'formatted_budget': format_currency(b.amount),
            'spent_amount': spent,
            'formatted_spent': format_currency(spent),
            'remaining_amount': remaining,
            'formatted_remaining': format_currency(remaining),
            'percentage': min(100.0, pct),
            'raw_percentage': pct,
            'status': status,
            'badge_class': badge_class,
            'bar_color': bar_color,
            'icon': meta['icon'],
            'color': meta['color']
        })

    # If no Overall budget was found in table, fallback to user.monthly_budget
    if overall_budget_amount == 0.0 and user and user.monthly_budget > 0:
        overall_budget_amount = user.monthly_budget

    overall_remaining = max(0.0, overall_budget_amount - total_spent_month)
    overall_pct = round((total_spent_month / overall_budget_amount) * 100, 1) if overall_budget_amount > 0 else 0.0

    if overall_pct < 80:
        overall_status = 'Safe'
        overall_badge = 'badge-safe'
    elif 80 <= overall_pct < 100:
        overall_status = 'Warning'
        overall_badge = 'badge-warning'
    else:
        overall_status = 'Exceeded'
        overall_badge = 'badge-exceeded'

    return {
        'items': budget_items,
        'budget_items': budget_items,
        'overall_amount': overall_budget_amount,
        'formatted_overall': format_currency(overall_budget_amount),
        'total_spent': total_spent_month,
        'formatted_total_spent': format_currency(total_spent_month),
        'overall_remaining': overall_remaining,
        'formatted_remaining': format_currency(overall_remaining),
        'overall_pct': min(100.0, overall_pct),
        'raw_pct': overall_pct,
        'overall_status': overall_status,
        'overall_badge': overall_badge,
        'selected_month': month,
        'selected_year': year,
        'month_name': f"{calendar.month_name[month]} {year}"
    }

def get_pocket_money_stats(user_id):
    """Calculates student pocket money statistics and daily safe-to-spend limit."""
    today = date.today()
    config = PocketMoneyConfig.query.filter_by(user_id=user_id).first()

    period_type = config.period_type if config else 'Monthly'
    base_allowance = config.base_allowance if config else 0.0

    if period_type == 'Weekly':
        # Current week (Monday to Sunday)
        start_date = today - timedelta(days=today.weekday())
        end_date = start_date + timedelta(days=6)
        total_days = 7
        days_passed = (today - start_date).days + 1
        days_left = max(1, (end_date - today).days + 1)
    else:
        # Current month (1st to last day of month)
        start_date = date(today.year, today.month, 1)
        last_day = calendar.monthrange(today.year, today.month)[1]
        end_date = date(today.year, today.month, last_day)
        total_days = last_day
        days_left = max(1, (end_date - today).days + 1)

    # Pocket money received entries in this period
    entries = PocketMoneyEntry.query.filter(
        PocketMoneyEntry.user_id == user_id,
        PocketMoneyEntry.date >= start_date,
        PocketMoneyEntry.date <= end_date
    ).order_by(PocketMoneyEntry.date.desc()).all()

    allowance_received = sum(e.amount for e in entries)

    # If no specific entries logged, use base_allowance
    total_allowance = allowance_received if allowance_received > 0 else base_allowance

    # Total expenses in this period
    period_expense = db.session.query(func.coalesce(func.sum(Transaction.amount), 0.0))\
        .filter(
            Transaction.user_id == user_id,
            Transaction.type == 'expense',
            Transaction.date >= start_date,
            Transaction.date <= end_date
        ).scalar()
    period_expense = float(period_expense)

    remaining_allowance = max(0.0, total_allowance - period_expense)
    
    # Safe to spend daily
    daily_safe_spend = round(remaining_allowance / days_left, 2) if days_left > 0 and remaining_allowance > 0 else 0.0

    spent_percentage = min(100.0, round((period_expense / total_allowance) * 100, 1)) if total_allowance > 0 else 0.0

    # History entries (last 15 entries)
    history_entries = PocketMoneyEntry.query.filter_by(user_id=user_id)\
        .order_by(PocketMoneyEntry.date.desc(), PocketMoneyEntry.id.desc()).limit(15).all()

    return {
        'config': config,
        'period_type': period_type,
        'base_allowance': base_allowance,
        'total_allowance': total_allowance,
        'formatted_total_allowance': format_currency(total_allowance),
        'period_expense': period_expense,
        'formatted_period_expense': format_currency(period_expense),
        'remaining_allowance': remaining_allowance,
        'formatted_remaining_allowance': format_currency(remaining_allowance),
        'daily_safe_spend': daily_safe_spend,
        'formatted_daily_safe_spend': format_currency(daily_safe_spend),
        'days_left': days_left,
        'start_date': start_date.strftime('%d %b, %Y'),
        'end_date': end_date.strftime('%d %b, %Y'),
        'spent_percentage': spent_percentage,
        'history_entries': history_entries
    }

def get_financial_insights(user_id):
    """Generates dynamic rule-based insights and financial metrics."""
    today = date.today()
    current_year = today.year
    current_month = today.month

    # Current month data
    current_income = db.session.query(func.coalesce(func.sum(Transaction.amount), 0.0))\
        .filter(
            Transaction.user_id == user_id,
            Transaction.type == 'income',
            extract('year', Transaction.date) == current_year,
            extract('month', Transaction.date) == current_month
        ).scalar()

    current_expense = db.session.query(func.coalesce(func.sum(Transaction.amount), 0.0))\
        .filter(
            Transaction.user_id == user_id,
            Transaction.type == 'expense',
            extract('year', Transaction.date) == current_year,
            extract('month', Transaction.date) == current_month
        ).scalar()

    current_income = float(current_income)
    current_expense = float(current_expense)

    # Previous month data
    prev_month = 12 if current_month == 1 else current_month - 1
    prev_year = current_year - 1 if current_month == 1 else current_year

    prev_expense = db.session.query(func.coalesce(func.sum(Transaction.amount), 0.0))\
        .filter(
            Transaction.user_id == user_id,
            Transaction.type == 'expense',
            extract('year', Transaction.date) == prev_year,
            extract('month', Transaction.date) == prev_month
        ).scalar()
    prev_expense = float(prev_expense)

    prev_income = db.session.query(func.coalesce(func.sum(Transaction.amount), 0.0))\
        .filter(
            Transaction.user_id == user_id,
            Transaction.type == 'income',
            extract('year', Transaction.date) == prev_year,
            extract('month', Transaction.date) == prev_month
        ).scalar()
    prev_income = float(prev_income)

    # Savings rate
    savings_amount = current_income - current_expense
    savings_rate = round((savings_amount / current_income) * 100, 1) if current_income > 0 else 0.0

    # Average daily expense this month
    days_so_far = max(1, today.day)
    avg_daily_expense = round(current_expense / days_so_far, 2)

    # Top spending category this month
    top_cat_record = db.session.query(
        Transaction.category,
        func.sum(Transaction.amount).label('total')
    ).filter(
        Transaction.user_id == user_id,
        Transaction.type == 'expense',
        extract('year', Transaction.date) == current_year,
        extract('month', Transaction.date) == current_month
    ).group_by(Transaction.category)\
     .order_by(func.sum(Transaction.amount).desc()).first()

    # Highest spending month in all history
    highest_month_record = db.session.query(
        extract('year', Transaction.date).label('year'),
        extract('month', Transaction.date).label('month'),
        func.sum(Transaction.amount).label('total')
    ).filter(
        Transaction.user_id == user_id,
        Transaction.type == 'expense'
    ).group_by(extract('year', Transaction.date), extract('month', Transaction.date))\
     .order_by(func.sum(Transaction.amount).desc()).first()

    highest_month_str = "None"
    highest_month_amt = 0.0
    if highest_month_record:
        h_yr = int(highest_month_record.year)
        h_m = int(highest_month_record.month)
        highest_month_str = f"{calendar.month_name[h_m]} {h_yr}"
        highest_month_amt = float(highest_month_record.total)

    # Generate Rule-Based Dynamic Insights List
    insights_list = []

    # 1. Top category rule
    if top_cat_record and current_expense > 0:
        top_cat_pct = round((float(top_cat_record.total) / current_expense) * 100, 1)
        insights_list.append({
            'type': 'category',
            'icon': 'bi-pie-chart-fill',
            'title': f"{top_cat_record.category} is your highest expense",
            'text': f"You spent {format_currency(top_cat_record.total)} on {top_cat_record.category} this month, making up {top_cat_pct}% of your total spending.",
            'alert_class': 'insight-primary'
        })

    # 2. Month-over-month spending comparison
    if prev_expense > 0:
        pct_change = round(((current_expense - prev_expense) / prev_expense) * 100, 1)
        if pct_change > 0:
            insights_list.append({
                'type': 'trend_up',
                'icon': 'bi-graph-up-arrow',
                'title': f"Spending increased by {abs(pct_change)}%",
                'text': f"Your expenses this month are higher compared to last month ({format_currency(prev_expense)}). Keep an eye on non-essential purchases.",
                'alert_class': 'insight-warning'
            })
        else:
            insights_list.append({
                'type': 'trend_down',
                'icon': 'bi-graph-down-arrow',
                'title': f"Spending decreased by {abs(pct_change)}%",
                'text': f"Awesome work! You spent less this month compared to last month ({format_currency(prev_expense)}). You're retaining more savings.",
                'alert_class': 'insight-success'
            })

    # 3. Savings Rate Rule
    if current_income > 0:
        if savings_rate >= 20.0:
            insights_list.append({
                'type': 'savings',
                'icon': 'bi-piggy-bank-fill',
                'title': f"Healthy savings rate: {savings_rate}%",
                'text': f"You have saved {format_currency(savings_amount)} this month. You meet the recommended 50/30/20 financial rule by saving at least 20%.",
                'alert_class': 'insight-success'
            })
        elif savings_rate > 0:
            insights_list.append({
                'type': 'savings',
                'icon': 'bi-piggy-bank',
                'title': f"Moderate savings rate: {savings_rate}%",
                'text': f"You have saved {format_currency(savings_amount)} this month. Try trimming discretionary spending to hit a 20% savings target.",
                'alert_class': 'insight-info'
            })
        else:
            insights_list.append({
                'type': 'savings',
                'icon': 'bi-exclamation-triangle-fill',
                'title': "Deficit Alert: Expenses exceed income",
                'text': f"Your spending ({format_currency(current_expense)}) exceeded your earnings ({format_currency(current_income)}) this month by {format_currency(abs(savings_amount))}.",
                'alert_class': 'insight-danger'
            })

    # 4. Budget check rule
    user = User.query.get(user_id)
    if user and user.monthly_budget > 0:
        b_pct = round((current_expense / user.monthly_budget) * 100, 1)
        if b_pct >= 100:
            insights_list.append({
                'type': 'budget',
                'icon': 'bi-exclamation-octagon-fill',
                'title': "Monthly budget limit exceeded",
                'text': f"You have spent {b_pct}% of your ₹{user.monthly_budget:,.2f} budget. Postpone optional purchases until next month.",
                'alert_class': 'insight-danger'
            })
        elif b_pct >= 80:
            insights_list.append({
                'type': 'budget',
                'icon': 'bi-speedometer2',
                'title': "Approaching budget threshold",
                'text': f"You have used {b_pct}% of your monthly budget. Only {format_currency(max(0.0, user.monthly_budget - current_expense))} remains for the rest of this month.",
                'alert_class': 'insight-warning'
            })

    # 5. Upcoming recurring bills alert
    upcoming_count = RecurringBill.query.filter(
        RecurringBill.user_id == user_id,
        RecurringBill.status != 'Paid',
        RecurringBill.next_due_date <= today + timedelta(days=7)
    ).count()

    if upcoming_count > 0:
        insights_list.append({
            'type': 'bills',
            'icon': 'bi-calendar-event-fill',
            'title': f"{upcoming_count} Recurring Bill{'s' if upcoming_count > 1 else ''} Due Soon",
            'text': "You have upcoming payments due in the next 7 days. Check the Recurring Bills section to avoid overdue penalties.",
            'alert_class': 'insight-info'
        })

    # Default fallback if insights are empty
    if not insights_list:
        insights_list.append({
            'type': 'general',
            'icon': 'bi-lightbulb-fill',
            'title': "Start tracking your daily expenses",
            'text': "Add your daily expenses and income to see personalized intelligent insights, category breakdowns, and savings advice.",
            'alert_class': 'insight-primary'
        })

    return {
        'current_income': current_income,
        'formatted_current_income': format_currency(current_income),
        'current_expense': current_expense,
        'formatted_current_expense': format_currency(current_expense),
        'savings_amount': savings_amount,
        'formatted_savings_amount': format_currency(savings_amount),
        'savings_rate': savings_rate,
        'avg_daily_expense': avg_daily_expense,
        'formatted_avg_daily': format_currency(avg_daily_expense),
        'highest_month': highest_month_str,
        'highest_month_amt': format_currency(highest_month_amt),
        'top_category': top_cat_record.category if top_cat_record else "N/A",
        'top_category_amount': format_currency(top_cat_record.total) if top_cat_record else "₹0.00",
        'insights': insights_list
    }

