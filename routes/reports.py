import io
import csv
from datetime import date, datetime
from flask import Blueprint, render_template, request, redirect, url_for, flash, send_file, Response
from flask_login import login_required, current_user
from sqlalchemy import func
from models import db, Transaction
from utils.helpers import parse_date, format_currency

# ReportLab imports for PDF generation
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, HRFlowable
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors

reports_bp = Blueprint('reports', __name__)

@reports_bp.route('/reports')
@login_required
def index():
    today = date.today()
    # Default to current month range
    start_date_str = request.args.get('start_date', date(today.year, today.month, 1).strftime('%Y-%m-%d'))
    end_date_str = request.args.get('end_date', today.strftime('%Y-%m-%d'))

    start_date = parse_date(start_date_str)
    end_date = parse_date(end_date_str)

    if start_date > end_date:
        start_date, end_date = end_date, start_date

    # Query transactions in this range for current user
    tx_query = Transaction.query.filter(
        Transaction.user_id == current_user.id,
        Transaction.date >= start_date,
        Transaction.date <= end_date
    ).order_by(Transaction.date.desc())

    transactions = tx_query.all()

    total_income = sum(t.amount for t in transactions if t.type == 'income')
    total_expense = sum(t.amount for t in transactions if t.type == 'expense')
    net_savings = total_income - total_expense

    # Category breakdown for expenses
    cat_breakdown = db.session.query(
        Transaction.category,
        func.sum(Transaction.amount).label('total'),
        func.count(Transaction.id).label('count')
    ).filter(
        Transaction.user_id == current_user.id,
        Transaction.type == 'expense',
        Transaction.date >= start_date,
        Transaction.date <= end_date
    ).group_by(Transaction.category)\
     .order_by(func.sum(Transaction.amount).desc()).all()

    category_summary = []
    for item in cat_breakdown:
        pct = round((item.total / total_expense) * 100, 1) if total_expense > 0 else 0.0
        category_summary.append({
            'name': item.category,
            'total': item.total,
            'formatted_total': format_currency(item.total),
            'count': item.count,
            'percentage': pct
        })

    return render_template(
        'reports.html',
        transactions=transactions,
        total_income=total_income,
        formatted_income=format_currency(total_income),
        total_expense=total_expense,
        formatted_expense=format_currency(total_expense),
        net_savings=net_savings,
        formatted_net_savings=format_currency(net_savings),
        category_summary=category_summary,
        start_date=start_date.strftime('%Y-%m-%d'),
        end_date=end_date.strftime('%Y-%m-%d'),
        tx_count=len(transactions)
    )

@reports_bp.route('/reports/export/csv')
@login_required
def export_csv():
    start_date_str = request.args.get('start_date')
    end_date_str = request.args.get('end_date')

    start_date = parse_date(start_date_str)
    end_date = parse_date(end_date_str)

    if start_date > end_date:
        start_date, end_date = end_date, start_date

    transactions = Transaction.query.filter(
        Transaction.user_id == current_user.id,
        Transaction.date >= start_date,
        Transaction.date <= end_date
    ).order_by(Transaction.date.asc()).all()

    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(['Date', 'Title', 'Type', 'Category', 'Amount (INR)', 'Description'])

    for tx in transactions:
        writer.writerow([
            tx.date.strftime('%Y-%m-%d'),
            tx.title,
            tx.type.capitalize(),
            tx.category,
            f"{tx.amount:.2f}",
            tx.description or ''
        ])

    output.seek(0)
    filename = f"Spendr_Transactions_{start_date.strftime('%Y%m%d')}_{end_date.strftime('%Y%m%d')}.csv"

    return Response(
        output.getvalue(),
        mimetype="text/csv",
        headers={"Content-Disposition": f"attachment;filename={filename}"}
    )

@reports_bp.route('/reports/export/pdf')
@login_required
def export_pdf():
    start_date_str = request.args.get('start_date')
    end_date_str = request.args.get('end_date')

    start_date = parse_date(start_date_str)
    end_date = parse_date(end_date_str)

    if start_date > end_date:
        start_date, end_date = end_date, start_date

    transactions = Transaction.query.filter(
        Transaction.user_id == current_user.id,
        Transaction.date >= start_date,
        Transaction.date <= end_date
    ).order_by(Transaction.date.asc()).all()

    total_income = sum(t.amount for t in transactions if t.type == 'income')
    total_expense = sum(t.amount for t in transactions if t.type == 'expense')
    net_savings = total_income - total_expense

    # Category breakdown for expenses
    cat_breakdown = db.session.query(
        Transaction.category,
        func.sum(Transaction.amount).label('total')
    ).filter(
        Transaction.user_id == current_user.id,
        Transaction.type == 'expense',
        Transaction.date >= start_date,
        Transaction.date <= end_date
    ).group_by(Transaction.category)\
     .order_by(func.sum(Transaction.amount).desc()).all()

    # Generate PDF in memory
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=letter,
        rightMargin=36,
        leftMargin=36,
        topMargin=36,
        bottomMargin=36
    )

    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        'DocTitle',
        parent=styles['Heading1'],
        fontName='Helvetica-Bold',
        fontSize=24,
        textColor=colors.HexColor('#0F172A'),
        spaceAfter=4
    )
    subtitle_style = ParagraphStyle(
        'DocSub',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=10,
        textColor=colors.HexColor('#64748B'),
        spaceAfter=12
    )
    heading2_style = ParagraphStyle(
        'SectionHead',
        parent=styles['Heading2'],
        fontName='Helvetica-Bold',
        fontSize=13,
        textColor=colors.HexColor('#1E293B'),
        spaceBefore=14,
        spaceAfter=8
    )
    body_style = ParagraphStyle(
        'Body',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=9,
        textColor=colors.HexColor('#334155')
    )

    story = []

    # Header / Branding
    story.append(Paragraph("SPENDR &bull; FINANCIAL STATEMENT", title_style))
    story.append(Paragraph(
        f"<b>Generated For:</b> {current_user.name} ({current_user.email}) &nbsp;|&nbsp; "
        f"<b>Period:</b> {start_date.strftime('%d %b %Y')} to {end_date.strftime('%d %b %Y')} &nbsp;|&nbsp; "
        f"<b>Date Generated:</b> {datetime.now().strftime('%d %b %Y, %I:%M %p')}",
        subtitle_style
    ))
    story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor('#CBD5E1'), spaceAfter=14))

    # Executive Financial Summary Table
    story.append(Paragraph("Financial Executive Summary", heading2_style))
    summary_data = [
        ["Metric", "Amount (INR)", "Status / Notes"],
        ["Total Income", f"Rs. {total_income:,.2f}", f"{sum(1 for t in transactions if t.type == 'income')} credits"],
        ["Total Expenses", f"Rs. {total_expense:,.2f}", f"{sum(1 for t in transactions if t.type == 'expense')} debits"],
        ["Net Savings / Balance", f"Rs. {net_savings:,.2f}", "Surplus" if net_savings >= 0 else "Deficit"]
    ]
    summary_table = Table(summary_data, colWidths=[200, 160, 180])
    summary_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#0F172A')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 10),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 6),
        ('TOPPADDING', (0, 0), (-1, 0), 6),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#E2E8F0')),
        ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
        ('FONTSIZE', (0, 1), (-1, -1), 9),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.HexColor('#F8FAFC'), colors.white]),
        ('TEXTCOLOR', (1, 1), (1, 1), colors.HexColor('#16A34A')),
        ('TEXTCOLOR', (1, 2), (1, 2), colors.HexColor('#DC2626')),
        ('TEXTCOLOR', (1, 3), (1, 3), colors.HexColor('#2563EB') if net_savings >= 0 else colors.HexColor('#DC2626')),
        ('FONTNAME', (1, 1), (1, -1), 'Helvetica-Bold'),
        ('ALIGN', (1, 0), (1, -1), 'RIGHT'),
    ]))
    story.append(summary_table)
    story.append(Spacer(1, 14))

    # Category Breakdown Table
    if cat_breakdown:
        story.append(Paragraph("Expense Breakdown by Category", heading2_style))
        cat_data = [["Category", "Amount (INR)", "Share of Total"]]
        for item in cat_breakdown:
            pct = (item.total / total_expense) * 100 if total_expense > 0 else 0.0
            cat_data.append([
                item.category,
                f"Rs. {item.total:,.2f}",
                f"{pct:.1f}%"
            ])
        cat_table = Table(cat_data, colWidths=[240, 150, 150])
        cat_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#334155')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 9),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#E2E8F0')),
            ('FONTSIZE', (0, 1), (-1, -1), 8.5),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.HexColor('#F8FAFC'), colors.white]),
            ('ALIGN', (1, 0), (-1, -1), 'RIGHT'),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
            ('TOPPADDING', (0, 0), (-1, -1), 4),
        ]))
        story.append(cat_table)
        story.append(Spacer(1, 14))

    # Itemized Transactions Table (limited to last 50 for clean PDF layout)
    story.append(Paragraph(f"Itemized Transactions ({len(transactions)} Records)", heading2_style))
    tx_data = [["Date", "Description / Title", "Category", "Type", "Amount (INR)"]]
    
    for t in transactions[:60]:  # Up to 60 items in report
        tx_data.append([
            t.date.strftime('%d/%m/%Y'),
            t.title[:28] + ('...' if len(t.title) > 28 else ''),
            t.category,
            t.type.capitalize(),
            f"Rs. {t.amount:,.2f}"
        ])

    tx_table = Table(tx_data, colWidths=[70, 200, 110, 60, 100])
    tx_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1E293B')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 8.5),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#E2E8F0')),
        ('FONTSIZE', (0, 1), (-1, -1), 8),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.HexColor('#F8FAFC'), colors.white]),
        ('ALIGN', (4, 0), (4, -1), 'RIGHT'),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 3),
        ('TOPPADDING', (0, 0), (-1, -1), 3),
    ]))
    story.append(tx_table)

    # Footer note
    story.append(Spacer(1, 18))
    footer_text = "Generated by Spendr Personal Finance Tracker &bull; Confidential &bull; All calculations verified via local database."
    story.append(Paragraph(footer_text, ParagraphStyle('Footer', parent=styles['Italic'], fontSize=8, textColor=colors.HexColor('#94A3B8'), alignment=1)))

    doc.build(story)
    buffer.seek(0)
    pdf_filename = f"Spendr_Report_{start_date.strftime('%Y%m%d')}_{end_date.strftime('%Y%m%d')}.pdf"

    return send_file(
        buffer,
        as_attachment=True,
        download_name=pdf_filename,
        mimetype='application/pdf'
    )

