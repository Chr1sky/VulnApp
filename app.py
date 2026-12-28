from flask import Flask, render_template, request, redirect, url_for, session
from markupsafe import Markup
from models import (
    get_user_by_credentials, get_user_by_username, create_user,
    get_notes_for_user, get_note_by_id, create_note,
    search_notes, get_all_users
)

app = Flask(__name__)
app.secret_key = "tajny_klucz_do_celow_lamania"


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]
        if get_user_by_username(username):
            return "Użytkownik już istnieje"
        create_user(username, password)
        return redirect(url_for("login"))
    return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]
        #SQL Injection
        user = get_user_by_credentials(username, password)
        if user:
            session["user_id"] = user["id"]
            session["username"] = user["username"]
            session["role"] = user["role"]
            return redirect(url_for("notes"))
        return render_template("login.html", error="Błędne dane logowania")
    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("index"))


@app.route("/notes")
def notes():
    if "user_id" not in session:
        return redirect(url_for("login"))
    user_notes = get_notes_for_user(session["user_id"])
    return render_template("notes.html", notes=user_notes)


@app.route("/notes/new", methods=["GET", "POST"])
def new_note():
    if "user_id" not in session:
        return redirect(url_for("login"))
    if request.method == "POST":
        title = request.form["title"]
        content = request.form["content"]
        create_note(session["user_id"], title, content)
        return redirect(url_for("notes"))
    return render_template("note_form.html")


@app.route("/note/<int:note_id>")
def view_note(note_id):
    if "user_id" not in session:
        return redirect(url_for("login"))
    #IDOR + stored XSS
    note = get_note_by_id(note_id)
    if not note:
        return "Notatka nie istnieje", 404
    content = Markup(note["content"])
    return render_template("note.html", note=note, content=content)


@app.route("/search")
def search():
    if "user_id" not in session:
        return redirect(url_for("login"))
    query = request.args.get("q", "")
    #SQLi + reflected XSS
    results = search_notes(query) if query else []
    return render_template("notes.html", notes=results, search_query=query)


@app.route("/admin")
def admin():
    #Broken Access Control
    if "user_id" not in session:
        return redirect(url_for("login"))
    users = get_all_users()
    return render_template("admin.html", users=users)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)