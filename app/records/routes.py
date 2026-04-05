from flask import Blueprint, request, jsonify
from flask_jwt_extended import get_jwt_identity
from app import db
from app.models import FinancialRecord, User
from app.middleware.role_required import role_required
from datetime import datetime

records_bp = Blueprint("records", __name__)

# Admin/Analyst: create a record
@records_bp.route("/", methods=["POST"])
@role_required("admin", "analyst")
def create_record():
    data = request.get_json()
    user_id = get_jwt_identity()

    required = ("amount", "type", "category", "date")
    if not data or not all(k in data for k in required):
        return jsonify({"error": "amount, type, category and date are required"}), 400

    if data["type"] not in ("income", "expense"):
        return jsonify({"error": "type must be income or expense"}), 400

    if data["amount"] <= 0:
        return jsonify({"error": "amount must be greater than 0"}), 400

    try:
        record_date = datetime.strptime(data["date"], "%Y-%m-%d").date()
    except ValueError:
        return jsonify({"error": "date format must be YYYY-MM-DD"}), 400

    record = FinancialRecord(
        user_id=user_id,
        amount=data["amount"],
        type=data["type"],
        category=data["category"],
        date=record_date,
        notes=data.get("notes", "")
    )
    db.session.add(record)
    db.session.commit()

    return jsonify({"message": "Record created", "record": record.to_dict()}), 201


# All roles: view records with optional filters
@records_bp.route("/", methods=["GET"])
@role_required("viewer", "analyst", "admin")
def get_records():
    query = FinancialRecord.query.filter_by(is_deleted=False)

    # Optional filters via query params
    record_type = request.args.get("type")
    category    = request.args.get("category")
    start_date  = request.args.get("start_date")
    end_date    = request.args.get("end_date")
    page        = request.args.get("page", 1, type=int)
    per_page    = request.args.get("per_page", 10, type=int)

    if record_type:
        query = query.filter_by(type=record_type)
    if category:
        query = query.filter_by(category=category)
    if start_date:
        query = query.filter(FinancialRecord.date >= datetime.strptime(start_date, "%Y-%m-%d").date())
    if end_date:
        query = query.filter(FinancialRecord.date <= datetime.strptime(end_date, "%Y-%m-%d").date())

    paginated = query.order_by(FinancialRecord.date.desc()).paginate(page=page, per_page=per_page, error_out=False)

    return jsonify({
        "records":     [r.to_dict() for r in paginated.items],
        "total":       paginated.total,
        "page":        paginated.page,
        "total_pages": paginated.pages
    }), 200


# All roles: get one record
@records_bp.route("/<int:record_id>", methods=["GET"])
@role_required("viewer", "analyst", "admin")
def get_record(record_id):
    record = FinancialRecord.query.filter_by(id=record_id, is_deleted=False).first_or_404()
    return jsonify(record.to_dict()), 200


# Admin/Analyst: update a record
@records_bp.route("/<int:record_id>", methods=["PUT"])
@role_required("admin", "analyst")
def update_record(record_id):
    record = FinancialRecord.query.filter_by(id=record_id, is_deleted=False).first_or_404()
    data = request.get_json()

    if "amount" in data:
        if data["amount"] <= 0:
            return jsonify({"error": "amount must be greater than 0"}), 400
        record.amount = data["amount"]

    if "type" in data:
        if data["type"] not in ("income", "expense"):
            return jsonify({"error": "type must be income or expense"}), 400
        record.type = data["type"]

    if "category" in data:
        record.category = data["category"]

    if "date" in data:
        try:
            record.date = datetime.strptime(data["date"], "%Y-%m-%d").date()
        except ValueError:
            return jsonify({"error": "date format must be YYYY-MM-DD"}), 400

    if "notes" in data:
        record.notes = data["notes"]

    db.session.commit()
    return jsonify({"message": "Record updated", "record": record.to_dict()}), 200


# Admin only: soft delete a record
@records_bp.route("/<int:record_id>", methods=["DELETE"])
@role_required("admin")
def delete_record(record_id):
    record = FinancialRecord.query.filter_by(id=record_id, is_deleted=False).first_or_404()
    record.is_deleted = True
    db.session.commit()
    return jsonify({"message": "Record deleted successfully"}), 200