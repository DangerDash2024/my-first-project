from flask import Flask, render_template, request, redirect, url_for, session
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = "cameroon_software_engineering_2026"
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///todo.db'
db = SQLAlchemy(app)

# Database Models
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password = db.Column(db.String(120), nullable=False)
    tasks = db.relationship('Task', backref='owner', lazy=True)

class Task(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    content = db.Column(db.String(200), nullable=False)
    deadline = db.Column(db.String(50)) 
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)

# Create the database file automatically
with app.app_context():
    db.create_all()

@app.route("/", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        user = User.query.filter_by(username=request.form['username']).first()
        if user and check_password_hash(user.password, request.form['password']):
            session['user_id'] = user.id
            session['username'] = user.username
            return redirect(url_for("todo_list"))
    return render_template("login.html")

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        hashed_pw = generate_password_hash(request.form['password'])
        new_user = User(username=request.form['username'], password=hashed_pw)
        db.session.add(new_user)
        db.session.commit()
        return redirect(url_for("login"))
    return render_template("register.html")

@app.route("/todo", methods=["GET", "POST"])
def todo_list():
    if 'user_id' not in session: 
        return redirect(url_for("login"))
    
    if request.method == "POST":
        new_task = Task(content=request.form['task'], deadline=request.form['deadline'], user_id=session['user_id'])
        db.session.add(new_task)
        db.session.commit()
    
    user_tasks = Task.query.filter_by(user_id=session['user_id']).all()
    return render_template("todo.html", tasks=user_tasks, username=session['username'])

@app.route("/delete/<int:id>")
def delete(id):
    task = Task.query.get(id)
    if task and task.user_id == session.get('user_id'):
        db.session.delete(task)
        db.session.commit()
    return redirect(url_for("todo_list"))

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))

if __name__ == "__main__":
    app.run(debug=True)