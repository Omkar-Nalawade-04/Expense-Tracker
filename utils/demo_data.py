from datetime import date, timedelta
from dateutil.relativedelta import relativedelta
from models import db, User, Transaction, Budget, Goal, RecurringBill, PocketMoneyConfig, PocketMoneyEntry, Category

DEMO_EMAIL = "demo@spendr.com"
DEMO_PASSWORD = "Spendr@123"
DEMO_NAME = "Aarav Sharma"

def populate_user_demo_data(user):
    """Populates realistic demo financial records for a given user."""
    today = date.today()
    current_year = today.year
    current_month = today.month

    # 1. Update User Profile Settings
    user.monthly_income = 16500.0
    user.monthly_budget = 12000.0
    user.theme_preference = "dark"
    user.is_setup_completed = True
    user.currency_symbol = "₹"

    # 2. Setup Pocket Money Configuration
    pm_config = PocketMoneyConfig.query.filter_by(user_id=user.id).first()
    if not pm_config:
        pm_config = PocketMoneyConfig(
            user_id=user.id,
            period_type='Monthly',
            base_allowance=10000.0,
            cycle_start_day=1
        )
        db.session.add(pm_config)
    else:
        pm_config.period_type = 'Monthly'
        pm_config.base_allowance = 10000.0

    # 3. Pocket Money Entries across past 3 months
    m0_first = date(today.year, today.month, 1)
    m1_first = m0_first - relativedelta(months=1)
    m2_first = m0_first - relativedelta(months=2)

    pocket_entries = [
        PocketMoneyEntry(user_id=user.id, date=m2_first + timedelta(days=1), amount=10000.0, source="Parents", notes="Monthly hostel allowance via UPI"),
        PocketMoneyEntry(user_id=user.id, date=m1_first + timedelta(days=1), amount=10000.0, source="Parents", notes="Monthly allowance"),
        PocketMoneyEntry(user_id=user.id, date=m1_first + timedelta(days=15), amount=1500.0, source="Dad", notes="Extra allowance for semester reference books"),
        PocketMoneyEntry(user_id=user.id, date=m0_first + timedelta(days=1), amount=10000.0, source="Parents", notes="Current month allowance"),
        PocketMoneyEntry(user_id=user.id, date=m0_first + timedelta(days=8), amount=2000.0, source="Grandmother", notes="Festival shagun / blessing cash"),
    ]
    db.session.bulk_save_objects(pocket_entries)

    # 4. Realistic Transactions (approx 32 transactions across 3 months)
    transactions = [
        # --- Current Month (Month 0) ---
        # Incomes
        Transaction(user_id=user.id, title="Monthly Pocket Money", amount=10000.0, type="income", category="Pocket Money", date=m0_first + timedelta(days=1), description="Transfer from Dad via Google Pay"),
        Transaction(user_id=user.id, title="Freelance Frontend Bugfix", amount=4500.0, type="income", category="Freelance", date=m0_first + timedelta(days=5), description="College senior startup landing page"),
        Transaction(user_id=user.id, title="Festival Shagun", amount=2000.0, type="income", category="Gift", date=m0_first + timedelta(days=8), description="Grandparents blessing cash"),
        # Expenses
        Transaction(user_id=user.id, title="Hostel PG Rent", amount=6500.0, type="expense", category="Rent", date=m0_first + timedelta(days=2), description="Room rent including electricity and water"),
        Transaction(user_id=user.id, title="Metro Smart Card Recharge", amount=500.0, type="expense", category="Transport", date=m0_first + timedelta(days=3), description="Delhi Metro auto top-up"),
        Transaction(user_id=user.id, title="Canteen Lunch & Chai", amount=140.0, type="expense", category="Food", date=m0_first + timedelta(days=4), description="Chole bhature with friends"),
        Transaction(user_id=user.id, title="Spotify Student Subscription", amount=59.0, type="expense", category="Subscriptions", date=m0_first + timedelta(days=5), description="Auto debit music subscription"),
        Transaction(user_id=user.id, title="Data Structures Textbook", amount=650.0, type="expense", category="Education", date=m0_first + timedelta(days=7), description="Narasimha Karumanchi textbook"),
        Transaction(user_id=user.id, title="Zomato Weekend Dinner", amount=380.0, type="expense", category="Food", date=m0_first + timedelta(days=9), description="Biryani treat after lab exams"),
        Transaction(user_id=user.id, title="Jio 5G Mobile Recharge", amount=299.0, type="expense", category="Bills", date=m0_first + timedelta(days=10), description="Monthly unlimited 5G plan"),
        Transaction(user_id=user.id, title="College Fest Merch T-Shirt", amount=499.0, type="expense", category="Shopping", date=m0_first + timedelta(days=12), description="Annual tech symposium hoodie"),
        Transaction(user_id=user.id, title="Rapido Bike Taxi to Exam Center", amount=75.0, type="expense", category="Transport", date=m0_first + timedelta(days=14), description="Quick ride during rain"),
        Transaction(user_id=user.id, title="Nescafe Coffee & Sandwiches", amount=110.0, type="expense", category="Food", date=m0_first + timedelta(days=16), description="Library study group snacks"),
        Transaction(user_id=user.id, title="Gym Monthly Membership", amount=1000.0, type="expense", category="Health", date=m0_first + timedelta(days=18), description="Fitness gym campus branch"),
        Transaction(user_id=user.id, title="Movie Ticket at PVR", amount=280.0, type="expense", category="Entertainment", date=m0_first + timedelta(days=20), description="Friday night movie with hostel mates"),

        # --- Previous Month (Month -1) ---
        # Incomes
        Transaction(user_id=user.id, title="Monthly Pocket Money", amount=10000.0, type="income", category="Pocket Money", date=m1_first + timedelta(days=1), description="UPI transfer from Dad"),
        Transaction(user_id=user.id, title="Book Stipend from Dad", amount=1500.0, type="income", category="Pocket Money", date=m1_first + timedelta(days=15), description="Reference book allowance"),
        Transaction(user_id=user.id, title="Python Tutoring Junior", amount=2000.0, type="income", category="Freelance", date=m1_first + timedelta(days=22), description="Weekend coding mentorship"),
        # Expenses
        Transaction(user_id=user.id, title="Hostel PG Rent", amount=6500.0, type="expense", category="Rent", date=m1_first + timedelta(days=2), description="Monthly room rent"),
        Transaction(user_id=user.id, title="Jio Fiber Broadband", amount=707.0, type="expense", category="Bills", date=m1_first + timedelta(days=4), description="PG room Wi-Fi connection"),
        Transaction(user_id=user.id, title="Bus Monthly Pass", amount=350.0, type="expense", category="Transport", date=m1_first + timedelta(days=6), description="DTC student concession pass"),
        Transaction(user_id=user.id, title="Dominos Pizza Share", amount=450.0, type="expense", category="Food", date=m1_first + timedelta(days=11), description="Hostel birthday celebration"),
        Transaction(user_id=user.id, title="Amazon Tech Backpack", amount=1299.0, type="expense", category="Shopping", date=m1_first + timedelta(days=14), description="Water-resistant laptop bag"),
        Transaction(user_id=user.id, title="Photostat & Assignment Prints", amount=160.0, type="expense", category="Education", date=m1_first + timedelta(days=18), description="Semester project file bind"),
        Transaction(user_id=user.id, title="Medical & First Aid", amount=240.0, type="expense", category="Health", date=m1_first + timedelta(days=21), description="Cough syrup and vitamins"),
        Transaction(user_id=user.id, title="Late Night Maggi Point", amount=85.0, type="expense", category="Food", date=m1_first + timedelta(days=25), description="Hackathon midnight canteen"),

        # --- Two Months Ago (Month -2) ---
        # Incomes
        Transaction(user_id=user.id, title="Monthly Pocket Money", amount=10000.0, type="income", category="Pocket Money", date=m2_first + timedelta(days=1), description="Monthly allowance"),
        Transaction(user_id=user.id, title="College Coding Contest 2nd Prize", amount=3000.0, type="income", category="Gift", date=m2_first + timedelta(days=16), description="Inter-college hackathon award"),
        # Expenses
        Transaction(user_id=user.id, title="Hostel PG Rent", amount=6500.0, type="expense", category="Rent", date=m2_first + timedelta(days=2), description="PG rent"),
        Transaction(user_id=user.id, title="Engineering Drawing Kit", amount=850.0, type="expense", category="Education", date=m2_first + timedelta(days=5), description="Sheets, mini-drafter and tools"),
        Transaction(user_id=user.id, title="Subway Combo Meal", amount=240.0, type="expense", category="Food", date=m2_first + timedelta(days=10), description="Weekend outing with friends"),
        Transaction(user_id=user.id, title="Bowling & Snacks at Mall", amount=600.0, type="expense", category="Entertainment", date=m2_first + timedelta(days=17), description="College team gaming"),
        Transaction(user_id=user.id, title="USB Type-C Hub & Cable", amount=499.0, type="expense", category="Shopping", date=m2_first + timedelta(days=22), description="Electronics lab accessories"),
    ]
    db.session.bulk_save_objects(transactions)

    # 5. Budgets for Current Month (5 categories + overall)
    budgets = [
        Budget(user_id=user.id, category="Overall", amount=12000.0, month=current_month, year=current_year),
        Budget(user_id=user.id, category="Food", amount=4000.0, month=current_month, year=current_year),
        Budget(user_id=user.id, category="Transport", amount=1500.0, month=current_month, year=current_year),
        Budget(user_id=user.id, category="Shopping", amount=2000.0, month=current_month, year=current_year),
        Budget(user_id=user.id, category="Subscriptions", amount=800.0, month=current_month, year=current_year),
        Budget(user_id=user.id, category="Entertainment", amount=1200.0, month=current_month, year=current_year),
    ]
    db.session.bulk_save_objects(budgets)

    # 6. Savings Goals (2 realistic student goals)
    goals = [
        Goal(
            user_id=user.id,
            name="New Coding Laptop (M2/Ryzen)",
            target_amount=65000.0,
            current_amount=28500.0,
            target_date=today + relativedelta(months=6),
            description="High-performance laptop for machine learning projects and final year capstone.",
            category="Electronics",
            is_completed=False
        ),
        Goal(
            user_id=user.id,
            name="Goa Trip with College Squad",
            target_amount=12000.0,
            current_amount=8500.0,
            target_date=today + relativedelta(months=3),
            description="Semester break beach trip with hostel roommates.",
            category="Travel",
            is_completed=False
        ),
    ]
    db.session.bulk_save_objects(goals)

    # 7. Recurring Bills (3 bills with upcoming dates)
    recurring_bills = [
        RecurringBill(
            user_id=user.id,
            name="PG Room Accommodation Rent",
            amount=6500.0,
            category="Rent",
            frequency="Monthly",
            next_due_date=today + timedelta(days=5),
            status="Unpaid",
            notes="To be paid via Google Pay to PG Warden"
        ),
        RecurringBill(
            user_id=user.id,
            name="Jio Fiber High-Speed Internet",
            amount=707.0,
            category="Bills",
            frequency="Monthly",
            next_due_date=today + timedelta(days=8),
            status="Unpaid",
            notes="100 Mbps unlimited student plan"
        ),
        RecurringBill(
            user_id=user.id,
            name="Spotify Student Music",
            amount=59.0,
            category="Subscriptions",
            frequency="Monthly",
            next_due_date=today + timedelta(days=15),
            status="Unpaid",
            notes="College ID verified discount"
        ),
    ]
    db.session.bulk_save_objects(recurring_bills)

    db.session.commit()

def seed_demo_user():
    """Ensures the demo user exists and has initial data."""
    demo_user = User.query.filter_by(email=DEMO_EMAIL).first()
    if not demo_user:
        demo_user = User(
            name=DEMO_NAME,
            email=DEMO_EMAIL,
            monthly_income=16500.0,
            monthly_budget=12000.0,
            currency_symbol="₹",
            theme_preference="dark",
            is_setup_completed=True
        )
        demo_user.set_password(DEMO_PASSWORD)
        db.session.add(demo_user)
        db.session.commit()
        
        populate_user_demo_data(demo_user)
        return demo_user
    return demo_user

def reset_demo_user(user_id):
    """Resets all financial records for the given user and repopulates fresh demo data."""
    user = User.query.get(user_id)
    if not user:
        return False
    
    # Delete related records
    Transaction.query.filter_by(user_id=user.id).delete()
    Budget.query.filter_by(user_id=user.id).delete()
    Goal.query.filter_by(user_id=user.id).delete()
    RecurringBill.query.filter_by(user_id=user.id).delete()
    PocketMoneyEntry.query.filter_by(user_id=user.id).delete()
    db.session.commit()

    populate_user_demo_data(user)
    return True

