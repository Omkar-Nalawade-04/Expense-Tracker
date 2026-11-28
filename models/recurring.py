from datetime import datetime, date, timedelta
from dateutil.relativedelta import relativedelta
from . import db

class RecurringBill(db.Model):
    __tablename__ = 'recurring_bills'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    name = db.Column(db.String(150), nullable=False)
    amount = db.Column(db.Float, nullable=False)
    category = db.Column(db.String(50), nullable=False)
    frequency = db.Column(db.String(20), nullable=False)  # 'Weekly', 'Monthly', 'Yearly'
    next_due_date = db.Column(db.Date, nullable=False)
    last_paid_date = db.Column(db.Date, nullable=True)
    status = db.Column(db.String(20), default='Unpaid')  # 'Unpaid', 'Paid', 'Overdue'
    notes = db.Column(db.String(255), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    @property
    def is_overdue(self):
        return self.next_due_date < date.today()

    @property
    def days_until_due(self):
        return (self.next_due_date - date.today()).days

    def advance_due_date(self):
        """Advances next_due_date based on frequency after payment."""
        today = date.today()
        base_date = self.next_due_date if self.next_due_date >= today else today
        
        freq = self.frequency.strip().capitalize()
        if freq == 'Weekly':
            self.next_due_date = base_date + timedelta(weeks=1)
        elif freq == 'Yearly':
            self.next_due_date = base_date + relativedelta(years=1)
        else:  # Default to Monthly
            self.next_due_date = base_date + relativedelta(months=1)
        
        self.last_paid_date = today
        self.status = 'Paid'

    def __repr__(self):
        return f'<RecurringBill {self.name}: ₹{self.amount} ({self.frequency})>'

