from flask import Blueprint, jsonify, request
from app.models import FinancialRecord
from app.middleware.role_required import role_required
from sqlalchemy import func
from app import db
from datetime import datetime, date

dashboard_bp = Blueprint("dashboard", __name__)

# All roles: get summary totals
@dashboard_bp.route("/summary", methods=["GET"])
@role_required("viewer", "analyst", "admin")
def get_summary():
    base = FinancialRecord.query.filter_by(is_deleted=False)

    total_income  = db.session.query(func.sum(FinancialRecord.amount))\
        .filter_by(type="income",  is_deleted=False).scalar() or 0

    total_expense = db.session.query(func.sum(FinancialRecord.amount))\
        .filter_by(type="expense", is_deleted=False).scalar() or 0

    net_balance = total_income - total_expense

    return jsonify({
        "total_income":   round(total_income,  2),
        "total_expenses": round(total_expense, 2),
        "net_balance":    round(net_balance,   2)
    }), 200


# Analyst/Admin: category wise breakdown
@dashboard_bp.route("/by-category", methods=["GET"])
@role_required("analyst", "admin")
def by_category():
    results = db.session.query(
        FinancialRecord.category,
        FinancialRecord.type,
        func.sum(FinancialRecord.amount).label("total")
    ).filter_by(is_deleted=False)\
     .group_by(FinancialRecord.category, FinancialRecord.type)\
     .all()

    data = [{"category": r.category, "type": r.type, "total": round(r.total, 2)} for r in results]
    return jsonify(data), 200


# Analyst/Admin: monthly trends
@dashboard_bp.route("/monthly-trends", methods=["GET"])
@role_required("analyst", "admin")
def monthly_trends():
    results = db.session.query(
        func.year(FinancialRecord.date).label("year"),
        func.month(FinancialRecord.date).label("month"),
        FinancialRecord.type,
        func.sum(FinancialRecord.amount).label("total")
    ).filter_by(is_deleted=False)\
     .group_by("year", "month", FinancialRecord.type)\
     .order_by("year", "month")\
     .all()

    data = [{"year": r.year, "month": r.month, "type": r.type, "total": round(r.total, 2)} for r in results]
    return jsonify(data), 200


# All roles: recent 10 transactions
@dashboard_bp.route("/recent-activity", methods=["GET"])
@role_required("viewer", "analyst", "admin")
def recent_activity():
    records = FinancialRecord.query\
        .filter_by(is_deleted=False)\
        .order_by(FinancialRecord.created_at.desc())\
        .limit(10).all()

    return jsonify([r.to_dict() for r in records]), 200