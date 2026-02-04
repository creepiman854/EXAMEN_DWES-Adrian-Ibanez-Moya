from random import randint
from flask import Blueprint, flash, redirect, session, url_for, render_template, request
from functions import crear_token
from extensions import conexion
from functions import get_data
from werkzeug.security import generate_password_hash, check_password_hash

users = Blueprint("users", __name__)


@users.route("/login")
def login_form():
    id = session.get("uid")

    if id:
        return redirect(url_for("users.dashboard"))

    return render_template("login.html", title="Inicio de sesión")


@users.route("/register")
def register_form():
    id = session.get("uid")

    if id:
        return redirect(url_for("users.dashboard"))

    return render_template("register.html", title="Registro")


@users.route("/login", methods=["POST"])
def login_submit():
    # OBTENCIÓN DE DATOS DEL FORMULARIO
    email = request.form.get("email", "").lower().strip()
    password = request.form.get("password", "")

    # COMPROBACIÓN DE CAMPOS
    if not email or not password:
        flash("Credenciales necesarias", "Info")
        return redirect(url_for("users.login_form"))

    cursor = None

    try:
        # INICIO DE SESIÓN
        cursor = conexion.connection.cursor()

        query = "SELECT * FROM usuarios WHERE email = %s"
        cursor.execute(query, (email,))

        user_found = cursor.fetchone()

        if user_found["email"] == "admin@admin.com":
            # INICIO DE SESIÓN A ADMIN
            session.clear()

            token = crear_token(user_found["email"])

            session["admin_token"] = token
            session["uid"] = user_found["id"]
            session["uname"] = user_found["name"]
            session["uemail"] = user_found["email"]
            session["urol"] = user_found["rol"]

            return redirect(url_for("auth.auth"))


        if not user_found:
            flash("Usuario no encontrado", "Warning")
            return redirect(url_for("users.login_form"))

        ok_passwd = check_password_hash(user_found["password"], password)

        if not ok_passwd:
            flash("Contraseña incorrecta", "Warning")
            return redirect(url_for("users.login_form"))

        # ENVIO DE DATOS DEL USUARIO A LA SESIÓN
        session.clear()

        session["uid"] = user_found["id"]
        session["uname"] = user_found["name"]
        session["uemail"] = user_found["email"]
        session["urol"] = user_found["rol"]

        return redirect(url_for("users.dashboard"))

    except Exception as e:
        print("LOGIN ERROR: ", e)
        flash("Error al iniciar sesión", "Danger")
        return redirect(url_for("users.login_form"))

    finally:
        if cursor:
            cursor.close()


@users.route("/register", methods=["POST"])
def register_submit():

    # OBTENCIÓN DE DATOS DEL FORMULARIO
    name = request.form.get("name", "").lower().strip()
    email = request.form.get("email", "").lower().strip()
    password = request.form.get("password", "")
    confirm_password = request.form.get("confirm_password", "")

    data = get_data("https://futuramaapi.com/api/characters")

    # COMPROBACIÓN DE CAMPOS
    if not name or not email or not password or not confirm_password:
        flash("Credenciales necesarias", "Info")
        return redirect(url_for("users.register_form"))

    if len(password) < 6 or len(confirm_password) < 6:
        flash("La contraseña debe contener más de 6 carácteres", "Info")
        return redirect(url_for("users.register_form"))

    if password != confirm_password:
        flash("Las contraseñas deben coincidir", "Info")
        return redirect(url_for("users.register_form"))

    cursor = None

    try:
        # REGISTRO DE USUARIOS
        cursor = conexion.connection.cursor()

        query = "INSERT INTO usuarios VALUES (NULL, %s, %s, %s, %s)"
        password_hash = generate_password_hash(password)

        cursor.execute(query, (name, email, password_hash, "USER"))

        conexion.connection.commit()

        query = "SELECT * FROM usuarios WHERE email = %s"
        cursor.execute(query, (email,))

        user_found = cursor.fetchone()

        # ENVIO DE DATOS DEL USUARIO A LA SESIÓN
        session.clear()

        session["uid"] = user_found["id"]
        session["uname"] = user_found["name"]
        session["uemail"] = user_found["email"]
        session["urol"] = user_found["rol"]

        # INSERTAR FAVORITOS RANDOM
        counter = 0

        while counter < 5:

            character = data[randint(0, 49)]
            counter += 1

            query = "INSERT INTO favoritos VALUES (NULL, %s, %s, %s, %s, %s, %s)"
            cursor.execute(
                query,
                (
                    character["id"],
                    session.get("uid"),
                    character["image"],
                    character["name"],
                    character["species"],
                    character["status"],
                ),
            )

            conexion.connection.commit()

        return redirect(url_for("users.dashboard"))

    except Exception as e:
        print("REGISTER ERROR: ", e)
        flash("Error al registrarse", "Danger")
        return redirect(url_for("users.register_form"))

    finally:
        if cursor:
            cursor.close()


@users.route("/dashboard")
def dashboard():
    id = session.get("uid")

    if not id:
        return redirect(url_for("users.login_form"))
    
    try:
        # OBTENCIÓN DE FAVORITOS
        cursor = conexion.connection.cursor()

        query = "SELECT * FROM favoritos WHERE user_id = %s"
        cursor.execute(query, (id,))

        favoritos = cursor.fetchall()

        return render_template("dashboard.html", title="Dashboard", session=session, data=favoritos)

    except Exception as e:
        print("FAVS ERROR: ", e)
        flash("Error al obtener los favoritos", "Danger")
        return redirect(url_for("users.dashboard"))

    finally:
        if cursor:
            cursor.close()


@users.route("/about")
def about():
    id = session.get("uid")

    if not id:
        return redirect(url_for("users.login_form"))

    return render_template("about.html", title="Sobre nosotros")


@users.route("/logout")
def logout():
    session.clear()

    return redirect(url_for("users.login_form"))
