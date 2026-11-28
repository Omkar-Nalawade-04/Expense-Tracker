from datetime import datetime
from . import db

class Category(db.Model):
    __tablename__ = 'categories'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True) # None = default system category
    name = db.Column(db.String(50), nullable=False)
    type = db.Column(db.String(10), nullable=False) # 'income' or 'expense'
    icon = db.Column(db.String(50), default='bi-tag')
    color = db.Column(db.String(20), default='#3b82f6')
    is_default = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f'<Category {self.name} ({self.type})>'

    @staticmethod
    def get_default_categories():
        return [
            # Expense Categories
            {"name": "Food", "type": "expense", "icon": "bi-cup-hot", "color": "#f97316"},
            {"name": "Transport", "type": "expense", "icon": "bi-bus-front", "color": "#06b6d4"},
            {"name": "Shopping", "type": "expense", "icon": "bi-bag", "color": "#ec4899"},
            {"name": "Bills", "type": "expense", "icon": "bi-receipt", "color": "#eab308"},
            {"name": "Entertainment", "type": "expense", "icon": "bi-controller", "color": "#a855f7"},
            {"name": "Education", "type": "expense", "icon": "bi-book", "color": "#3b82f6"},
            {"name": "Health", "type": "expense", "icon": "bi-heart-pulse", "color": "#ef4444"},
            {"name": "Rent", "type": "expense", "icon": "bi-house-door", "color": "#6366f1"},
            {"name": "Subscriptions", "type": "expense", "icon": "bi-play-circle", "color": "#14b8a6"},
            {"name": "Other", "type": "expense", "icon": "bi-three-dots", "color": "#64748b"},

            # Income Categories
            {"name": "Pocket Money", "type": "income", "icon": "bi-wallet2", "color": "#10b981"},
            {"name": "Salary", "type": "income", "icon": "bi-cash-stack", "color": "#059669"},
            {"name": "Freelance", "type": "income", "icon": "bi-laptop", "color": "#0284c7"},
            {"name": "Gift", "type": "income", "icon": "bi-gift", "color": "#8b5cf6"},
            {"name": "Other", "type": "income", "icon": "bi-plus-circle", "color": "#64748b"},
        ]

