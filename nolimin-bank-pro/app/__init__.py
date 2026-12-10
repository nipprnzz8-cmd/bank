import os
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
from flask_wtf.csrf import CSRFProtect
from config import Config

db = SQLAlchemy()
login_manager = LoginManager()
csrf = CSRFProtect()

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)
    db.init_app(app)
    login_manager.init_app(app)
    login_manager.login_view = "auth.login"
    csrf.init_app(app)

    from app.models import User, Account, BankCard, Transaction, Activity, Setting
    from app.auth import bp as auth_bp
    from app.views import bp as views_bp
    from app.admin import bp as admin_bp
    app.register_blueprint(auth_bp)
    app.register_blueprint(views_bp)
    app.register_blueprint(admin_bp)

    @login_manager.user_loader
    def load_user(user_id):
        return db.session.get(User, int(user_id))

    with app.app_context():
        db.create_all()
        # Remove the legacy sample account and its sample ledger entries.
        legacy = User.query.filter_by(username="demo").first()
        if legacy:
            for account in legacy.accounts:
                Transaction.query.filter_by(account_id=account.id).delete()
                BankCard.query.filter_by(account_id=account.id).delete()
            db.session.delete(legacy)
            db.session.commit()

        # Initial owner credentials are configured through Render environment variables.
        if not User.query.filter_by(username=os.getenv("ADMIN_USERNAME", "admin")).first():
            import secrets
            password = os.getenv("ADMIN_PASSWORD", "ChangeThisAdminPassword123!")
            admin = User(username=os.getenv("ADMIN_USERNAME", "admin"),
                         full_name="NOLIMIN Administrator",
                         email=os.getenv("ADMIN_EMAIL", "owner@nolimin.local"), role="ADMIN")
            admin.set_password(password)
            admin.accounts.append(Account(number="NL-" + secrets.token_hex(5).upper(), balance=0))
            db.session.add(admin)
            db.session.commit()
            db.session.add(Activity(actor="SYSTEM", action="Создан аккаунт владельца"))
            db.session.commit()
        if not Setting.query.first():
            db.session.add(Setting(bank_name="NOLIMIN BANK", currency="EUR", accent="#c9a96e", notifications=True))
            db.session.commit()
    return app
