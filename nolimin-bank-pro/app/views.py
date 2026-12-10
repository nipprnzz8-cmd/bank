from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from flask_login import login_required, current_user
from app import db
from app.models import Account, Transaction, BankCard, Activity, User
from decimal import Decimal, InvalidOperation
import secrets
bp=Blueprint("views", __name__)

@bp.route("/")
def index():
    return render_template("landing.html")

@bp.route("/home")
@login_required
def home():
    account=current_user.accounts[0]
    transactions=Transaction.query.filter_by(account_id=account.id).order_by(Transaction.created_at.desc()).limit(12).all()
    cards=BankCard.query.filter_by(user_id=current_user.id).all()
    return render_template("home.html", account=account, transactions=transactions, cards=cards)

@bp.route("/payments", methods=["GET","POST"])
@login_required
def payments():
    account=current_user.accounts[0]
    if request.method=="POST":
        action=request.form.get("action")
        if action=="topup":
            try:
                amount=Decimal(request.form.get("amount","0")).quantize(Decimal("0.01"))
                if amount<=0 or amount>100000: raise ValueError()
                account.balance += amount
                db.session.add(Transaction(account_id=account.id,kind="credit",amount=amount,description="Внутреннее начисление"))
                db.session.add(Activity(actor=current_user.username,action=f"Внутреннее начисление: {amount} RUB"))
                db.session.commit(); flash("Виртуальный баланс пополнен.","success")
            except Exception: db.session.rollback(); flash("Некорректная сумма.","error")
        elif action=="transfer":
            try:
                amount=Decimal(request.form.get("amount","0")).quantize(Decimal("0.01"))
                recipient=Account.query.filter_by(number=request.form.get("recipient","").strip().upper()).first()
                if not recipient or recipient.id==account.id or amount<=0 or amount>account.balance: raise ValueError()
                account.balance-=amount; recipient.balance+=amount
                db.session.add(Transaction(account_id=account.id,kind="debit",amount=amount,description="Перевод на "+recipient.number))
                db.session.add(Transaction(account_id=recipient.id,kind="credit",amount=amount,description="Входящий перевод"))
                db.session.add(Activity(actor=current_user.username,action=f"Внутренний перевод: {amount} RUB"))
                db.session.commit(); flash("Внутренний перевод выполнен.","success")
            except Exception: db.session.rollback(); flash("Не удалось выполнить перевод. Проверьте счёт и сумму.","error")
        return redirect(url_for("views.payments"))
    return render_template("payments.html", account=account)

@bp.route("/cards",methods=["GET","POST"])
@login_required
def cards():
    if request.method=="POST":
        account=current_user.accounts[0]
        card=BankCard(user_id=current_user.id,account_id=account.id,holder=current_user.full_name,last4=secrets.randbelow(9000)+1000)
        db.session.add(card); db.session.add(Activity(actor=current_user.username,action="Создана виртуальная карта")); db.session.commit()
        flash("Виртуальная карта создана.","success")
        return redirect(url_for("views.cards"))
    return render_template("cards.html",cards=BankCard.query.filter_by(user_id=current_user.id).all())

@bp.route("/history")
@login_required
def history():
    account=current_user.accounts[0]
    q=request.args.get("q","").strip()
    query=Transaction.query.filter_by(account_id=account.id)
    if q: query=query.filter(Transaction.description.ilike(f"%{q}%"))
    return render_template("history.html",transactions=query.order_by(Transaction.created_at.desc()).all(),q=q)

@bp.route("/profile",methods=["GET","POST"])
@login_required
def profile():
    if request.method=="POST":
        name=request.form.get("name","").strip()
        if len(name)>1:
            current_user.full_name=name
            db.session.add(Activity(actor=current_user.username,action="Изменены данные профиля")); db.session.commit()
            flash("Профиль обновлён.","success")
        return redirect(url_for("views.profile"))
    return render_template("profile.html")
