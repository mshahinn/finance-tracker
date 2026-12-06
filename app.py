from flask import Flask, render_template, request, redirect, url_for, session, flash
from flask_sqlalchemy import SQLAlchemy
from flask_bcrypt import Bcrypt
from dotenv import load_dotenv
import os

load_dotenv()
app = Flask(__name__)
app.config["SQLALCHEMY_DATABASE_URI"] = os.getenv("DATABASE_URL")
app.config["SECRET_KEY"] = os.getenv("SECRET_KEY")
db = SQLAlchemy(app)
bcrypt = Bcrypt(app)

class User(db.Model):
    __tablename__ = "users"
    id = db.Column(db.Integer,primary_key = True)
    username = db.Column(db.String(100),nullable = False)
    email = db.Column(db.String(100),unique =True,nullable = False)
    password_hash =db.Column(db.String(255),nullable = False)

class Transaction(db.Model):
    __tablename__ = "transactions"
    id = db.Column(db.Integer,primary_key = True)
    amount = db.Column(db.Float,nullable = False)
    type = db.Column(db.String(50),nullable = False)
    category = db.Column(db.String(50),nullable = False)
    date = db.Column(db.Date,nullable = False)
    note = db.Column(db.String(100))
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method =="POST":
        username = request.form["username"]
        email = request.form["email"]
        password = request.form["password"]
        existing_user = User.query.filter_by(email=email).first()
        if existing_user:
           flash("Email already registered. Please log in.", "warning")
           return redirect(url_for("login"))
        password_hash = bcrypt.generate_password_hash(password).decode("utf-8") 
        user = User(username=username, email=email, password_hash=password_hash)
        db.session.add(user)
        db.session.commit()
        flash("Registration successful! Please log in.", "success")
        return redirect(url_for("login"))
    
           
    return render_template("register.html")

@app.route("/login", methods=["GET","POST"]) 
def login():
    if request.method =="POST":
        email = request.form["email"]
        password = request.form["password"]
        existing_user = User.query.filter_by(email=email).first()
        if not existing_user:
            flash("Email is not registered. Please register first.", "warning")
            return redirect(url_for("register"))
        else:
            password_match = bcrypt.check_password_hash(existing_user.password_hash, password) 
            if password_match:
                session["user_id"] = existing_user.id
                return redirect(url_for("home"))
            else:
                 flash("password is incorrect. Please try again.", "warning")
                 return redirect(url_for("login"))
                 
    return render_template("login.html")
    

    
    

@app.route("/")
def home():
    return render_template("index.html") 
if __name__ == "__main__":
    with app.app_context():
       db.create_all()
    app.run(debug=True)