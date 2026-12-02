import os

from flask import Blueprint, redirect, render_template, request, url_for
from flask_login import current_user, login_required, login_user, logout_user

from extension import bcrypt, db
from models import User

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('library.library'))

    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        user = User.query.filter_by(username=username).first()

        if user and bcrypt.check_password_hash(user.password, password):
            login_user(user)
            return redirect(url_for('library.library'))
        else:
            return render_template('login.html', error="Invalid username or password.")

    return render_template('login.html')


@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('library.library'))
    
    if request.method == 'POST':
        registercode = request.form['registercode']
        
        if os.getenv('REGISTERCODE') != registercode:
            return render_template('register.html', error="Invalid registration code.")
        
        username = request.form['username']
        
        # Check if username already exists
        existing_user = User.query.filter_by(username=username).first()
        if existing_user:
            return render_template('register.html', error="Username already taken. Please choose another one.")

        password = request.form['password']
        firstname = request.form['firstname']
        lastname = request.form['lastname']
        hashed_password = bcrypt.generate_password_hash(
            password).decode('utf-8')
        
        try:
            # If first User, add Admin privilege
            if User.query.count() == 0:
                new_user = User(username=username, password=hashed_password, firstname=firstname, lastname=lastname, admin=True)
            else:
                new_user = User(username=username, password=hashed_password, firstname=firstname, lastname=lastname, admin=False)
            db.session.add(new_user)
            db.session.commit()
            return redirect(url_for('auth.login'))
        except Exception as e:
            db.session.rollback()
            return render_template('register.html', error="An error occurred during registration. Please try again.")

    return render_template('register.html')

@auth_bp.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('auth.login'))
