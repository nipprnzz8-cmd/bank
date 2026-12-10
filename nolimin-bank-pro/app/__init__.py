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
        import os, secrets
        db.create_all()
        demo = User.query.filter_by(username="demo").first()
        if demo:
            for account in demo.accounts:
                Transaction.query.filter_by(account_id=account.id).delete()
            BankCard.query.filter_by(user_id=demo.id).delete()
            db.session.delete(demo)
            db.session.commit()

        admin_name = os.getenv("ADMIN_USERNAME", "admin")
        if not User.query.filter_by(username=admin_name).first():
            admin_password = os.getenv("ADMIN_PASSWORD") or secrets.token_urlsafe(18)
            if not os.getenv("ADMIN_PASSWORD"):
                app.logger.warning("Generated initial admin password: %s", admin_password)
            admin = User(username=admin_name, full_name="NOLIMIN Administrator",
                         email="admin@nolimin.local", role="ADMIN")
            admin.set_password(admin_password)
            admin.accounts.append(Account(number="NL-ADMIN-" + secrets.token_hex(5).upper(),
                                           balance=0, currency="RUB"))
            db.session.add(admin)
            db.session.commit()
            db.session.add(Activity(actor="SYSTEM", action="Создан администратор"))
            db.session.commit()

        if not Setting.query.first():
            db.session.add(Setting(bank_name="NOLIMIN BANK", currency="RUB",
                                   accent="#c9a96e", notifications=True))
            db.session.commit()
    return app
