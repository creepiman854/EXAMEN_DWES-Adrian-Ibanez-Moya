from flask import Blueprint, redirect, session, url_for, render_template
# from extensions import conexion
# from functions import get_data

auth_route = Blueprint("auth", __name__)

@auth_route.route("/auth")
def auth():
    rol = session.get("urol")
    if rol != "ADMIN":
        return redirect(url_for("users.login_form"))
    
    return render_template("auth.html", title="VISTA ADMIN")

@auth_route.route("/auth/token")
def auth_token():
    token = session.get("admin_token")
    if not token:
        return redirect(url_for("users.login_form"))
    
    return render_template("token.html", title="VISTA TOKEN")