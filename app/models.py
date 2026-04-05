from app import db
from datetime import datetime

class User(db.Model):
    __tablename__ = "users"

    id         = db.Column(db.Integer, primary_key=True)
    name       = db.Column(db.String(100), nullable=False)
    email      = db.Column(db.String(120), unique=True, nullable=False)
    password   = db.Column(db.String(200), nullable=False)
    role       = db.Column(db.Enum("viewer", "analyst", "admin"), default="viewer", nullable=False)
    is_active  = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    records = db.relationship("FinancialRecord", backref="owner", lazy=True)

    def to_dict(self):
        return {
            "id":         self.id,
            "name":       self.name,
            "email":      self.email,
            "role":       self.role,
            "is_active":  self.is_active,
            "created_at": self.created_at.strftime("%Y-%m-%d %H:%M:%S")
        }


class FinancialRecord(db.Model):
    __tablename__ = "financial_records"

    id          = db.Column(db.Integer, primary_key=True)
    user_id     = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    amount      = db.Column(db.Float, nullable=False)
    type        = db.Column(db.Enum("income", "expense"), nullable=False)
    category    = db.Column(db.String(100), nullable=False)
    date        = db.Column(db.Date, nullable=False)
    notes       = db.Column(db.String(300))
    is_deleted  = db.Column(db.Boolean, default=False)
    created_at  = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            "id":         self.id,
            "user_id":    self.user_id,
            "amount":     self.amount,
            "type":       self.type,
            "category":   self.category,
            "date":       self.date.strftime("%Y-%m-%d"),
            "notes":      self.notes,
            "created_at": self.created_at.strftime("%Y-%m-%d %H:%M:%S")
        }