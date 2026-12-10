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
        if not User.query.filter_by(username="admin").first():
            admin = User(username="admin", full_name="NOLIMIN Administrator", email="admin@nolimin.local", role="ADMIN")
            admin.set_password("admin")
            admin.accounts.append(Account(number="NL-DEMO-ADMIN-001", balance=250000, currency="EUR"))
            db.session.add(admin)
            db.session.commit()
            db.session.add(Activity(actor="SYSTEM", action="Создан демонстрационный администратор"))
            db.session.commit()
        if not User.query.filter_by(username="demo").first():
            user = User(username="demo", full_name="Александр Смирнов", email="demo@nolimin.local")
            user.set_password("demo12345")
            user.accounts.append(Account(number="NL-DEMO-USER-001", balance=128450.50, currency="EUR"))
            db.session.add(user)
            db.session.commit()
            acc = user.accounts[0]
            db.session.add_all([
                BankCard(user_id=user.id, account_id=acc.id, holder=user.full_name, last4="2048", brand="VISA", status="ACTIVE"),
                Transaction(account_id=acc.id, kind="credit", amount=3500, description="Зачисление средств", status="COMPLETED"),
                Transaction(account_id=acc.id, kind="debit", amount=240, description="Premium Store", status="COMPLETED"),
                Transaction(account_id=acc.id, kind="debit", amount=85.90, description="Ресторан", status="COMPLETED"),
                Transaction(account_id=acc.id, kind="credit", amount=1200, description="Возврат средств", status="COMPLETED"),
            ])
            db.session.commit()
        if not Setting.query.first():
            db.session.add(Setting(bank_name="NOLIMIN BANK", currency="EUR", accent="#c9a96e", notifications=True))
            db.session.commit()
    return app
