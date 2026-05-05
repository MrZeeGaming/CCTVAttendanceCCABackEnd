import os
from functools import wraps

from flask import Flask, jsonify, redirect, request, session
from werkzeug.security import check_password_hash, generate_password_hash


ROLE_REDIRECTS = {
    "student": "/student",
    "teacher": "/teacher",
    "admin": "/admin",
}


DEMO_USERS = {
    "student@example.com": {
        "name": "Student User",
        "role": "student",
        "password_hash": generate_password_hash("student123"),
    },
    "teacher@example.com": {
        "name": "Teacher User",
        "role": "teacher",
        "password_hash": generate_password_hash("teacher123"),
    },
    "admin@example.com": {
        "name": "Admin User",
        "role": "admin",
        "password_hash": generate_password_hash("admin123"),
    },
}


def create_app(test_config=None):
    app = Flask(__name__)
    app.config.from_mapping(
        SECRET_KEY=os.environ.get("SECRET_KEY", "dev-only-change-me"),
        USERS=DEMO_USERS,
    )

    if test_config:
        app.config.update(test_config)

    def wants_json():
        return request.is_json or "application/json" in request.headers.get("Accept", "")

    def current_user():
        username = session.get("username")
        if not username:
            return None
        user = app.config["USERS"].get(username)
        if not user:
            session.clear()
            return None
        return {"username": username, **user}

    def login_required(role=None):
        def decorator(view):
            @wraps(view)
            def wrapped(*args, **kwargs):
                user = current_user()
                if not user:
                    if wants_json():
                        return jsonify({"error": "Authentication required"}), 401
                    return redirect("/login")

                if role and user["role"] != role:
                    if wants_json():
                        return jsonify({"error": "Forbidden"}), 403
                    return redirect(ROLE_REDIRECTS[user["role"]])

                return view(user, *args, **kwargs)

            return wrapped

        return decorator

    @app.get("/")
    def index():
        user = current_user()
        if user:
            return redirect(ROLE_REDIRECTS[user["role"]])
        return redirect("/login")

    @app.get("/login")
    def login_page():
        return """
        <!doctype html>
        <html lang="en">
          <head>
            <meta charset="utf-8">
            <meta name="viewport" content="width=device-width, initial-scale=1">
            <title>CCTV Attendance Login</title>
          </head>
          <body>
            <main>
              <h1>Login</h1>
              <form method="post" action="/login">
                <label>Email <input type="email" name="email" required></label>
                <label>Password <input type="password" name="password" required></label>
                <button type="submit">Sign in</button>
              </form>
            </main>
          </body>
        </html>
        """

    @app.post("/login")
    @app.post("/api/login")
    def login():
        payload = request.get_json(silent=True) or request.form
        email = (payload.get("email") or "").strip().lower()
        password = payload.get("password") or ""
        user = app.config["USERS"].get(email)

        if not user or not check_password_hash(user["password_hash"], password):
            response = {"error": "Invalid email or password"}
            if wants_json():
                return jsonify(response), 401
            return response["error"], 401

        session["username"] = email
        redirect_url = ROLE_REDIRECTS[user["role"]]
        response = {
            "message": "Login successful",
            "redirect_url": redirect_url,
            "user": {
                "email": email,
                "name": user["name"],
                "role": user["role"],
            },
        }

        if wants_json() or request.path.startswith("/api/"):
            return jsonify(response)
        return redirect(redirect_url)

    @app.post("/logout")
    @app.get("/logout")
    def logout():
        session.clear()
        if wants_json():
            return jsonify({"message": "Logged out"})
        return redirect("/login")

    @app.get("/me")
    @login_required()
    def me(user):
        return jsonify(
            {
                "email": user["username"],
                "name": user["name"],
                "role": user["role"],
                "redirect_url": ROLE_REDIRECTS[user["role"]],
            }
        )

    @app.get("/student")
    @login_required("student")
    def student_dashboard(user):
        return f"Welcome {user['name']}. This is the student page."

    @app.get("/teacher")
    @login_required("teacher")
    def teacher_dashboard(user):
        return f"Welcome {user['name']}. This is the teacher page."

    @app.get("/admin")
    @login_required("admin")
    def admin_dashboard(user):
        return f"Welcome {user['name']}. This is the admin page."

    return app


app = create_app()


if __name__ == "__main__":
    app.run(debug=True)
