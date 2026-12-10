from functools import wraps
from flask import Blueprint, render_template, request, redirect, url_for, flash, abort
from flask_login import login_required, current_user
from app import db
from app.models import User, Account, BankCard, Transaction, Activity, Setting
from decimal import Decimal
import secrets
bp=Blueprint("admin",__name__,url_prefix="/admin")

def admin_required(fn):
    @wraps(fn)
    @login_required
    def wrapped(*a,**kw):
        if current_user.role!="ADMIN": abort(403)
        return fn(*a,**kw)
    return wrapped

@bp.route("/")
@admin_required
def dashboard():
    from sqlalchemy import func
    return render_template("admin.html", users=User.query.order_by(User.created_at.desc()).all(),
      user_count=User.query.count(), active_count=User.query.filter_by(active=True).count(),
      card_count=BankCard.query.count(), tx_count=Transaction.query.count(),
      txs=Transaction.query.order_by(Transaction.created_at.desc()).limit(8).all(),
      activities=Activity.query.order_by(Activity.created_at.desc()).limit(10).all(),
      cards=BankCard.query.order_by(BankCard.created_at.desc()).all(), settings=Setting.query.first())

@bp.route("/users/create",methods=["POST"])
@admin_required
def create_user():
    username=request.form.get("username","").strip().lower()
    name=request.form.get("name","").strip()
    password=request.form.get("password","")
    if len(username)<3 or len(name)<2 or len(password)<10 or User.query.filter_by(username=username).first():
        flash("Проверьте данные пользователя.","error")
    else:
        u=User(username=username,full_name=name,email=f"{username}@demo.local")
        u.set_password(password); u.accounts.append(Account(number="NL-"+secrets.token_hex(5).upper(),balance=0))
        db.session.add(u); db.session.add(Activity(actor=current_user.username,action=f"Создан пользователь {username}")); db.session.commit()
        flash("Аккаунт участника создан.","success")
    return redirect(url_for("admin.dashboard"))

@bp.route("/users/<int:uid>/toggle",methods=["POST"])
@admin_required
def toggle_user(uid):
    u=db.get_or_404(User,uid)
    if u.id==current_user.id: flash("Нельзя отключить собственный аккаунт.","error")
    else:
        u.active=not u.active; db.session.add(Activity(actor=current_user.username,action=f"Статус {u.username}: {'active' if u.active else 'disabled'}")); db.session.commit()
        flash("Статус аккаунта изменён.","success")
    return redirect(url_for("admin.dashboard"))

@bp.route("/cards/<int:cid>/toggle",methods=["POST"])
@admin_required
def toggle_card(cid):
    c=db.get_or_404(BankCard,cid); c.status="BLOCKED" if c.status=="ACTIVE" else "ACTIVE"
    db.session.add(Activity(actor=current_user.username,action=f"Изменён статус карты •••• {c.last4}")); db.session.commit()
    return redirect(url_for("admin.dashboard"))

@bp.route("/settings",methods=["POST"])
@admin_required
def settings():
    s=Setting.query.first()
    s.bank_name=request.form.get("bank_name","NOLIMIN BANK")[:80]
    s.currency=request.form.get("currency","EUR")[:3]
    s.accent=request.form.get("accent","#c9a96e")
    s.notifications=bool(request.form.get("notifications"))
    db.session.add(Activity(actor=current_user.username,action="Изменены настройки банка")); db.session.commit()
    flash("Настройки сохранены.","success")
    return redirect(url_for("admin.dashboard"))

@bp.route("/users/<int:uid>/balance", methods=["POST"])
@admin_required
def adjust_balance(uid):
    u = db.get_or_404(User, uid)
    account = u.accounts[0] if u.accounts else None
    try:
        amount = Decimal(request.form.get("amount", "0")).quantize(Decimal("0.01"))
        action = request.form.get("action")
        if account is None or amount <= 0 or amount > Decimal("1000000"):
            raise ValueError()
        if action == "credit":
            account.balance += amount
            kind, desc = "credit", "Начисление администратором"
        elif action == "debit" and amount <= account.balance:
            account.balance -= amount
            kind, desc = "debit", "Списание администратором"
        else:
            raise ValueError()
        db.session.add(Transaction(account_id=account.id, kind=kind, amount=amount, description=desc))
        db.session.add(Activity(actor=current_user.username, action=f"Изменён баланс {u.username}: {amount} EUR"))
        db.session.commit()
        flash("Виртуальный баланс обновлён.", "success")
    except Exception:
        db.session.rollback()
        flash("Не удалось изменить баланс. Проверьте сумму и остаток.", "error")
    return redirect(url_for("admin.dashboard"))
