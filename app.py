# Import the built-in operating system module for path handling
import os

# Import the core Flask framework tools for routing, rendering HTML, handling forms, and showing alert banners
from flask import Flask, render_template, redirect, url_for, request, flash

# Import SQLAlchemy to manage our SQL database using Python classes instead of raw SQL strings
from flask_sqlalchemy import SQLAlchemy

# Import Flask-Login components to handle user authentication, private sessions, and route guards
from flask_login import LoginManager, UserMixin, login_user, login_required, logout_user, current_user

# Import secure hashing utilities to securely scramble and verify user passwords
from werkzeug.security import generate_password_hash, check_password_hash

# Import Python's built-in datetime utility to track exactly when transactions occur
from datetime import datetime

# Instantiate the main Flask web application object
app = Flask(__name__)

# Set a secret key used by Flask to encrypt session cookies and sign flashed messages
app.config['SECRET_KEY'] = 'your-super-secret-key-change-this'

# FIXED: Removed the space from 'sqlit e' to make it a valid URI connection string
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///finance_hub.db'

# Bind the SQLAlchemy engine manager to our Flask application instance
db = SQLAlchemy(app)

# Initialize the Flask-Login management engine
login_manager = LoginManager()

# Define the default route function name to redirect users to if they try to access a protected page while logged out
login_manager.login_view = 'login'

# Formally connect the login manager configuration to our Flask application
login_manager.init_app(app)


# ==================== DATABASE MODELS ====================


# Define the User table structure, inheriting authentication properties from UserMixin and db.Model
class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(150), unique=True, nullable=False)
    password = db.Column(db.String(150), nullable=False)
    bills = db.relationship('Bill', backref='user', lazy=True)
    transactions = db.relationship('Transaction', backref='user', lazy=True)


# Define the Bill table structure to track recurring monthly obligations
class Bill(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    amount = db.Column(db.Float, nullable=False)
    due_date = db.Column(db.String(50), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)


# Define the Transaction table structure to log every individual cash inflow or outflow event
class Transaction(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    type = db.Column(db.String(10), nullable=False)
    category = db.Column(db.String(100), nullable=False)
    amount = db.Column(db.Float, nullable=False)
    date = db.Column(db.DateTime, default=datetime.utcnow)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)


# A required callback function for Flask-Login used to load a User object from the database using their session ID
@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))


# ==================== ROUTES ====================


@app.route('/')
def index():
    return redirect(url_for('login'))


@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        
        user_exists = User.query.filter_by(email=email).first()
        if user_exists:
            flash('Email already registered.', 'danger')
            return redirect(url_for('register'))
            
        hashed_pw = generate_password_hash(password, method='pbkdf2:sha256')
        new_user = User(email=email, password=hashed_pw)
        db.session.add(new_user)
        db.session.commit()
        
        flash('Account created successfully! Please log in.', 'success')
        return redirect(url_for('login'))
        
    return render_template('register.html')


@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        user = User.query.filter_by(email=email).first()
        
        if user and check_password_hash(user.password, password):
            login_user(user)
            return redirect(url_for('dashboard'))
        else:
            flash('Login failed. Check email and password.', 'danger')
            
    return render_template('login.html')


@app.route('/dashboard', methods=['GET', 'POST'])
@login_required
def dashboard():
    if request.method == 'POST':
        if 'add_transaction' in request.form:
            tx_type = request.form.get('type')
            category = request.form.get('category')
            amount = float(request.form.get('amount'))
            
            new_tx = Transaction(type=tx_type, category=category, amount=amount, user_id=current_user.id)
            db.session.add(new_tx)
            db.session.commit()
            flash('Transaction recorded!', 'success')
            
        elif 'add_bill' in request.form:
            name = request.form.get('bill_name')
            amount = float(request.form.get('bill_amount'))
            due_date = request.form.get('due_date')
            
            new_bill = Bill(name=name, amount=amount, due_date=due_date, user_id=current_user.id)
            db.session.add(new_bill)
            db.session.commit()
            flash('Bill added!', 'success')
            
        return redirect(url_for('dashboard'))

    user_bills = Bill.query.filter_by(user_id=current_user.id).all()
    mini_statement = Transaction.query.filter_by(user_id=current_user.id).order_by(Transaction.date.desc()).limit(5).all()
    full_ledger = Transaction.query.filter_by(user_id=current_user.id).order_by(Transaction.date.desc()).all()
    
    total_income = sum(t.amount for t in full_ledger if t.type == 'Income')
    total_expenses = sum(t.amount for t in full_ledger if t.type == 'Expense')
    net_savings = total_income - total_expenses
    
    return render_template('dashboard.html', 
                           bills=user_bills, 
                           mini_statement=mini_statement, 
                           ledger=full_ledger,
                           income=total_income, 
                           expenses=total_expenses, 
                           savings=net_savings)


@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('login'))


if __name__ == '__main__':
    with app.app_context():
        db.create_all()  
        
    app.run(debug=True)