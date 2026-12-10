from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash
from flask_login import UserMixin
from app import db

class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(40), unique=True, nullable=False, index=True)
    full_name = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(180), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(12), default="USER", nullable=False)
    active = db.Column(db.Boolean, default=True, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    accounts = db.relationship("Account", backref="owner", cascade="all,delete-orphan")
    def set_password(self, value): self.password_hash = generate_password_hash(value)
    def check_password(self, value): return check_password_hash(self.password_hash, value)
    @property
    def is_active(self): return self.active

class Account(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    number = db.Column(db.String(40), unique=True, nullable=False)
    balance = db.Column(db.Numeric(14,2), default=0, nullable=False)
    currency = db.Column(db.String(3), default="EUR")
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class BankCard(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    account_id = db.Column(db.Integer, db.ForeignKey("account.id"), nullable=False)
    holder = db.Column(db.String(120), nullable=False)
    last4 = db.Column(db.String(4), nullable=False)
    brand = db.Column(db.String(12), default="VISA")
    status = db.Column(db.String(12), default="ACTIVE")
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class Transaction(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    account_id = db.Column(db.Integer, db.ForeignKey("account.id"), nullable=False, index=True)
    kind = db.Column(db.String(12), nullable=False)
    amount = db.Column(db.Numeric(14,2), nullable=False)
    description = db.Column(db.String(180), nullable=False)
    status = db.Column(db.String(16), default="COMPLETED")
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class Activity(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    actor = db.Column(db.String(80), nullable=False)
    action = db.Column(db.String(220), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class Setting(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    bank_name = db.Column(db.String(80), default="NOLIMIN BANK")
    currency = db.Column(db.String(3), default="EUR")
    accent = db.Column(db.String(12), default="#c9a96e")
    notifications = db.Column(db.Boolean, default=True)
