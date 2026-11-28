from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_user, logout_user, login_required, current_user
from models import db, User, PocketMoneyConfig
from utils.demo_data import seed_demo_user, DEMO_EMAIL, DEMO_PASSWORD

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard.index'))

    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')
        confirm_password = request.form.get('confirm_password', '')

        # Server-side validations
        if not name or not email or not password:
            flash('Please fill in all required fields.', 'danger')
            return render_template('register.html', name=name, email=email)

        if len(password) < 6:
            flash('Password must be at least 6 characters long.', 'danger')
            return render_template('register.html', name=name, email=email)

        if password != confirm_password:
            flash('Passwords do not match.', 'danger')
            return render_template('register.html', name=name, email=email)

        existing_user = User.query.filter_by(email=email).first()
        if existing_user:
            flash('An account with this email already exists. Please log in.', 'warning')
            return redirect(url_for('auth.login'))

        # Create new user
        new_user = User(
            name=name,
            email=email,
            is_setup_completed=False,
            theme_preference='dark'
        )
        new_user.set_password(password)
        db.session.add(new_user)
        db.session.commit()

        login_user(new_user)
        flash('Account created successfully! Welcome to Spendr.', 'success')
        return redirect(url_for('auth.welcome'))

    return render_template('register.html')


@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard.index'))

    if request.method == 'POST':
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')
        remember = bool(request.form.get('remember'))

        if not email or not password:
            flash('Please enter both email and password.', 'danger')
            return render_template('login.html', email=email, demo_email=DEMO_EMAIL, demo_password=DEMO_PASSWORD)

        user = User.query.filter_by(email=email).first()

        if user and user.check_password(password):
            login_user(user, remember=remember)
            flash(f'Welcome back, {user.name}!', 'success')
            
            # Check setup completion
            if not user.is_setup_completed:
                return redirect(url_for('auth.welcome'))
            
            next_page = request.args.get('next')
            return redirect(next_page) if next_page else redirect(url_for('dashboard.index'))
        else:
            flash('Invalid email or password. Please try again.', 'danger')
            return render_template('login.html', email=email, demo_email=DEMO_EMAIL, demo_password=DEMO_PASSWORD)

    return render_template('login.html', demo_email=DEMO_EMAIL, demo_password=DEMO_PASSWORD)


@auth_bp.route('/demo-login', methods=['GET', 'POST'])
def demo_login():
    """One-click instant login with the verified demo account."""
    demo_user = seed_demo_user()
    login_user(demo_user, remember=True)
    flash('Logged in successfully as Demo User (Aarav Sharma)! Feel free to explore all modules.', 'success')
    return redirect(url_for('dashboard.index'))


@auth_bp.route('/welcome', methods=['GET', 'POST'])
@login_required
def welcome():
    """First-time onboarding setup screen."""
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        monthly_income = request.form.get('monthly_income', 0)
        monthly_budget = request.form.get('monthly_budget', 0)
        period_type = request.form.get('period_type', 'Monthly')

        try:
            monthly_income = float(monthly_income)
            monthly_budget = float(monthly_budget)
            if monthly_income < 0 or monthly_budget < 0:
                raise ValueError
        except ValueError:
            flash('Please enter valid positive numbers for income and budget.', 'danger')
            return render_template('welcome.html')

        if name:
            current_user.name = name
        current_user.monthly_income = monthly_income
        current_user.monthly_budget = monthly_budget
        current_user.is_setup_completed = True

        # Ensure pocket money config exists
        pm_config = PocketMoneyConfig.query.filter_by(user_id=current_user.id).first()
        if not pm_config:
            pm_config = PocketMoneyConfig(
                user_id=current_user.id,
                period_type=period_type,
                base_allowance=monthly_income
            )
            db.session.add(pm_config)
        else:
            pm_config.period_type = period_type
            pm_config.base_allowance = monthly_income

        db.session.commit()
        flash('Setup completed! Welcome to your personal Spendr dashboard.', 'success')
        return redirect(url_for('dashboard.index'))

    return render_template('welcome.html')


@auth_bp.route('/logout')
@login_required
def logout():
    logout_user()
    flash('You have been safely logged out. See you soon!', 'info')
    return redirect(url_for('auth.login'))

