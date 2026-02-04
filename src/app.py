from flask import Flask, render_template, redirect, url_for
from routes.users import users
from routes.auth import auth_route
from extensions import conexion, fJWT
from dotenv import load_dotenv
from os import getenv
from datetime import timedelta

load_dotenv()

app = Flask(__name__)

app.config["MYSQL_HOST"] = getenv("SQL_HOST")
app.config["MYSQL_USER"] = getenv("SQL_USER")
app.config["MYSQL_PASSWORD"] = getenv("SQL_PASSWORD")
app.config["MYSQL_DB"] = getenv("SQL_DB")
app.config["MYSQL_CURSORCLASS"] = getenv("SQL_CURSORCLASS")

conexion.init_app(app)

app.config["JWT_SECRET_KEY"] = getenv("SECRET")
app.config["JWT_ACCESS_TOKEN_EXPIRES"] = timedelta(minutes=20)

fJWT.init_app(app)

app.secret_key = getenv("SECRET")

# REDIRECCIÓN A DASHBOARD
@app.route("/")
def index():
    return redirect(url_for("users.dashboard"))

# BLUEPRINTS
app.register_blueprint(users)
app.register_blueprint(auth_route)

# ERROR HANDLER
@app.errorhandler(404)
def not_found(error):
    return render_template("404.html", title="Not found")

if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0")