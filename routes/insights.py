from flask import Blueprint, render_template
from flask_login import login_required, current_user
from utils.calculations import get_financial_insights, get_charts_data

insights_bp = Blueprint('insights', __name__)

@insights_bp.route('/insights')
@login_required
def index():
    insights_data = get_financial_insights(current_user.id)
    charts_data = get_charts_data(current_user.id)

    return render_template(
        'insights.html',
        data=insights_data,
        charts_data=charts_data
    )

