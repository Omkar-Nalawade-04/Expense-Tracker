import datetime

def format_currency(amount):
    """Formats a float or int into Indian Rupee format, e.g. ₹12,345.00"""
    try:
        val = float(amount)
    except (ValueError, TypeError):
        return "₹0.00"
    
    is_negative = val < 0
    val = abs(val)
    
    parts = f"{val:.2f}".split(".")
    integer_part = parts[0]
    decimal_part = parts[1]
    
    # Indian numbering format: 3 digits, then groups of 2 digits
    if len(integer_part) > 3:
        last3 = integer_part[-3:]
        remaining = integer_part[:-3]
        result = ""
        while len(remaining) > 2:
            result = "," + remaining[-2:] + result
            remaining = remaining[:-2]
        if remaining:
            result = remaining + result
        formatted = result + "," + last3
    else:
        formatted = integer_part

    prefix = "-₹" if is_negative else "₹"
    return f"{prefix}{formatted}.{decimal_part}"

def get_category_meta(category_name, cat_type="expense"):
    """Returns the icon and color class for a category."""
    meta_map = {
        # Expense
        "Food": {"icon": "bi-cup-hot-fill", "color": "#f97316", "bg": "rgba(249, 115, 22, 0.15)"},
        "Transport": {"icon": "bi-bus-front-fill", "color": "#06b6d4", "bg": "rgba(6, 182, 212, 0.15)"},
        "Shopping": {"icon": "bi-bag-fill", "color": "#ec4899", "bg": "rgba(236, 72, 153, 0.15)"},
        "Bills": {"icon": "bi-receipt-cutoff", "color": "#eab308", "bg": "rgba(234, 179, 8, 0.15)"},
        "Entertainment": {"icon": "bi-controller", "color": "#a855f7", "bg": "rgba(168, 85, 247, 0.15)"},
        "Education": {"icon": "bi-book-half", "color": "#3b82f6", "bg": "rgba(59, 130, 246, 0.15)"},
        "Health": {"icon": "bi-heart-pulse-fill", "color": "#ef4444", "bg": "rgba(239, 68, 68, 0.15)"},
        "Rent": {"icon": "bi-house-door-fill", "color": "#6366f1", "bg": "rgba(99, 102, 241, 0.15)"},
        "Subscriptions": {"icon": "bi-play-circle-fill", "color": "#14b8a6", "bg": "rgba(20, 184, 166, 0.15)"},
        "Other": {"icon": "bi-three-dots", "color": "#94a3b8", "bg": "rgba(148, 163, 184, 0.15)"},
        
        # Income
        "Pocket Money": {"icon": "bi-wallet2", "color": "#10b981", "bg": "rgba(16, 185, 129, 0.15)"},
        "Salary": {"icon": "bi-cash-stack", "color": "#059669", "bg": "rgba(5, 150, 105, 0.15)"},
        "Freelance": {"icon": "bi-laptop", "color": "#0284c7", "bg": "rgba(2, 132, 199, 0.15)"},
        "Gift": {"icon": "bi-gift-fill", "color": "#8b5cf6", "bg": "rgba(139, 92, 246, 0.15)"},
    }
    
    if category_name in meta_map:
        return meta_map[category_name]
    
    # Default fallback
    if cat_type == "income":
        return {"icon": "bi-arrow-down-left-circle-fill", "color": "#10b981", "bg": "rgba(16, 185, 129, 0.15)"}
    return {"icon": "bi-arrow-up-right-circle-fill", "color": "#ef4444", "bg": "rgba(239, 68, 68, 0.15)"}

def parse_date(date_str):
    """Safely parses YYYY-MM-DD string to datetime.date object."""
    if not date_str:
        return datetime.date.today()
    try:
        return datetime.datetime.strptime(date_str, "%Y-%m-%d").date()
    except ValueError:
        return datetime.date.today()

