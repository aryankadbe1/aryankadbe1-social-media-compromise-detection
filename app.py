from flask import Flask, render_template, request

app = Flask(__name__)

users = {}  # empty dict, any user/email can be created
failed_attempts = {}

@app.route("/")
def login():
    return render_template("login.html")

@app.route("/login", methods=["POST"])
def check_login():
    username = request.form["username"]
    password = request.form["password"]

    # If user exists
    if username in users:
        if users[username] == password:
            failed_attempts[username] = 0
            return render_template("dashboard.html", user=username)
        else:
            # wrong password
            if username not in failed_attempts:
                failed_attempts[username] = 0
            failed_attempts[username] += 1
            with open("login_attempts.txt", "a") as f:
                f.write(f"{username} LOGIN FAILED\n")
            if failed_attempts[username] >= 3:
                return f"⚠ Suspicious Activity Detected for user: {username}"
            return render_template("login.html", error="Incorrect password!")
    else:
        # New user, create account automatically
        users[username] = password
        with open("login_attempts.txt", "a") as f:
            f.write(f"{username} NEW ACCOUNT CREATED\n")
        return render_template("dashboard.html", user=username)

# Forgot Password
@app.route("/forgot")
def forgot():
    return render_template("forgot.html")

@app.route("/reset", methods=["POST"])
def reset():
    username = request.form["username"]
    old_password = request.form["old_password"]
    new_password = request.form["new_password"]

    if username not in users:
        return render_template("forgot.html", error="User does not exist!")

    if users[username] == old_password:
        users[username] = new_password
        with open("login_attempts.txt", "a") as f:
            f.write(f"{username} PASSWORD RESET SUCCESS\n")
        return render_template("forgot.html", success="Password successfully changed! You can now login.")
    else:
        with open("login_attempts.txt", "a") as f:
            f.write(f"{username} PASSWORD RESET FAILED\n")
        if username not in failed_attempts:
            failed_attempts[username] = 0
        failed_attempts[username] += 1
        if failed_attempts[username] >= 3:
            return f"⚠ Suspicious Activity Detected for user: {username}"
        return render_template("forgot.html", error="Old password incorrect! Try again.")

# Logs Page
@app.route("/logs")
def logs():
    with open("login_attempts.txt","r") as f:
        data = f.readlines()
    return render_template("logs.html", logs=data)

if __name__ == "__main__":
    app.run(debug=True)
