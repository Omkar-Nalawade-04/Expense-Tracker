from datetime import datetime, date
from . import db

class PocketMoneyConfig(db.Model):
    __tablename__ = 'pocket_money_configs'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, unique=True)
    period_type = db.Column(db.String(10), default='Monthly')  # 'Weekly' or 'Monthly'
    base_allowance = db.Column(db.Float, default=0.0)
    cycle_start_day = db.Column(db.Integer, default=1)  # 1st of month, or 0 (Monday) for weekly
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    def __repr__(self):
        return f'<PocketMoneyConfig User {self.user_id}: ₹{self.base_allowance}/{self.period_type}>'


class PocketMoneyEntry(db.Model):
    __tablename__ = 'pocket_money_entries'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    date = db.Column(db.Date, nullable=False, default=date.today)
    amount = db.Column(db.Float, nullable=False)
    source = db.Column(db.String(100), default='Parents')  # 'Parents', 'Grandparents', 'Stipend', 'Gift', etc.
    notes = db.Column(db.String(255), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f'<PocketMoneyEntry {self.date}: +₹{self.amount} from {self.source}>'

