from flask import Blueprint, request, jsonify, render_template, current_app, redirect, session, url_for
from app.models.user import User
from app.extensions import db
import jwt
import datetime
from functools import wraps

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'GET':
        return render_template('auth/register.html')
        
    data = request.get_json() or request.form
    if not data or not data.get('username') or not data.get('email') or not data.get('password'):
        return jsonify({'message': 'Missing data'}), 400
        
    if User.query.filter_by(username=data['username']).first() or User.query.filter_by(email=data['email']).first():
        return jsonify({'message': 'User already exists'}), 400
        
    new_user = User(username=data['username'], email=data['email'])
    new_user.set_password(data['password'])
    db.session.add(new_user)
    db.session.commit()
    
    if request.is_json:
        return jsonify({'message': 'Registered successfully'}), 201
    else:
        return redirect(url_for('auth.login'))

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'GET':
        return render_template('auth/login.html')
        
    data = request.get_json() or request.form
    if not data or not data.get('username') or not data.get('password'):
        if request.is_json:
            return jsonify({'message': 'Could not verify'}), 401
        return render_template('auth/login.html', error='Missing credentials')
        
    user = User.query.filter_by(username=data['username']).first()
    
    if not user or not user.check_password(data['password']):
        if request.is_json:
            return jsonify({'message': 'Login failed'}), 401
        return render_template('auth/login.html', error='Invalid credentials')
        
    token = jwt.encode({
        'user_id': user.id,
        'exp': datetime.datetime.utcnow() + datetime.timedelta(hours=24)
    }, current_app.config['SECRET_KEY'], algorithm="HS256")
    
    if request.is_json:
        return jsonify({'token': token, 'user': user.username})
    else:
        resp = redirect(url_for('main.dashboard'))
        resp.set_cookie('token', token)
        return resp

@auth_bp.route('/logout')
def logout():
    resp = redirect(url_for('auth.login'))
    resp.set_cookie('token', '', expires=0)
    return resp

@auth_bp.route('/firebase-login', methods=['POST'])
def firebase_login():
    data = request.get_json()
    if not data or not data.get('email'):
        return jsonify({'message': 'Missing email'}), 400
        
    email = data['email']
    username = email.split('@')[0] # Fallback username
    
    user = User.query.filter_by(email=email).first()
    
    # If user doesn't exist in local DB but exists in Firebase, create them locally
    if not user:
        user = User(username=username, email=email)
        # We don't need a real password since Firebase handles auth, but we need to satisfy the DB constraint
        import secrets
        user.set_password(secrets.token_urlsafe(16))
        db.session.add(user)
        db.session.commit()
        
    token = jwt.encode({
        'user_id': user.id,
        'exp': datetime.datetime.utcnow() + datetime.timedelta(hours=24)
    }, current_app.config['SECRET_KEY'], algorithm="HS256")
    
    return jsonify({'token': token, 'user': user.username})
