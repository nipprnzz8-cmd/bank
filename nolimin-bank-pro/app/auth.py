from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_user, logout_user, current_user
from app.models import User, Activity
from app import db
bp = Blueprint("auth", __name__, url_prefix="/auth")

@bp.route("/login", methods=["GET","POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username","").strip().lower()
        password = request.form.get("password","")
        user = User.query.filter_by(username=username).first()
        if user and user.check_password(password) and user.active:
            login_user(user, fresh=True)
            db.session.add(Activity(actor=user.username, action="Вход в систему"))
            db.session.commit()
            return redirect(url_for("admin.dashboard") if user.role == "ADMIN" else url_for("views.home"))
        flash("Неверный логин или пароль либо аккаунт отключён.", "error")
    return render_template("login.html")

@bp.route("/register", methods=["GET","POST"])
def register():
    if request.method == "POST":
        username=request.form.get("username","").strip().lower()
        name=request.form.get("name","").strip()
        password=request.form.get("password","")
        if len(username)<3 or len(name)<2 or len(password)<10:
            flash("Проверьте поля: логин от 3 символов, пароль от 10.", "error")
        elif User.query.filter_by(username=username).first():
            flash("Такой логин уже занят.", "error")
        else:
            from app.models import Account
            import secrets
            user=User(username=username, full_name=name, email=f"{username}@demo.local")
            user.set_password(password)
            user.accounts.append(Account(number="NL-"+secrets.token_hex(5).upper(), balance=1000))
            db.session.add(user); db.session.commit()
            flash("Демо-аккаунт создан. Войдите в систему.", "success")
            return redirect(url_for("auth.login"))
    return render_template("register.html")

@bp.route("/logout", methods=["POST"])
def logout():
    logout_user()
    return redirect(url_for("views.index"))
