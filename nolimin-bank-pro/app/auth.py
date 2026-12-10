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

@bp.route("/register", methods=["GET", "POST"])
def register():
    flash("Регистрация закрыта. Получите доступ у администратора.", "error")
    return redirect(url_for("auth.login"))

@bp.route("/logout", methods=["POST"])
def logout():
    logout_user()
    return redirect(url_for("views.index"))
