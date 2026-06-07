from flask import Blueprint, render_template, redirect, url_for, flash, request, jsonify
from flask_login import login_user, logout_user, login_required, current_user
from app import db
from models.user import User
from models.notification import Notification
import os
from werkzeug.utils import secure_filename
from PIL import Image
import uuid

auth_bp = Blueprint('auth', __name__)

def save_avatar(file):
    if file and file.filename:
        ext = file.filename.rsplit('.', 1)[1].lower()
        filename = f"avatar_{uuid.uuid4().hex}.{ext}"
        filepath = os.path.join('uploads', 'avatars', filename)
        
        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        
        img = Image.open(file)
        img.thumbnail((200, 200))
        img.save(filepath, quality=85, optimize=True)
        
        return filename
    return None

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('main.dashboard'))
    
    if request.method == 'POST':
        email = request.form.get('email', '').strip()
        password = request.form.get('password', '')
        remember = request.form.get('remember', False)
        
        user = User.query.filter_by(email=email).first()
        
        if user and user.check_password(password):
            if user.is_banned:
                flash('Your account has been banned.', 'danger')
                return render_template('auth/login.html')
            
            login_user(user, remember=remember)
            flash('Login successful! Welcome back!', 'success')
            return redirect(url_for('main.dashboard'))
        else:
            flash('Invalid email or password', 'danger')
    
    return render_template('auth/login.html')

@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('main.dashboard'))
    
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        email = request.form.get('email', '').strip()
        password = request.form.get('password', '')
        confirm_password = request.form.get('confirm_password', '')
        
        if User.query.filter_by(email=email).first():
            flash('Email already registered', 'danger')
            return render_template('auth/register.html')
        
        if password != confirm_password:
            flash('Passwords do not match', 'danger')
            return render_template('auth/register.html')
        
        if len(password) < 6:
            flash('Password must be at least 6 characters', 'danger')
            return render_template('auth/register.html')
        
        user = User(name=name, email=email, role='user')
        user.set_password(password)
        
        db.session.add(user)
        db.session.commit()
        
        login_user(user)
        flash('Registration successful! Welcome to RaastaBD!', 'success')
        return redirect(url_for('main.dashboard'))
    
    return render_template('auth/register.html')


@auth_bp.route('/set-language', methods=['POST'])
@login_required
def set_language():
    data = request.get_json(silent=True) or {}
    language = data.get('language', 'en')
    if language not in ['en', 'bn']:
        language = 'en'
    current_user.language = language
    db.session.commit()
    return jsonify(success=True, language=language)

@auth_bp.route('/logout')
@login_required
def logout():
    logout_user()
    flash('You have been logged out', 'info')
    return redirect(url_for('auth.login'))

@auth_bp.route('/profile', methods=['GET', 'POST'])
@login_required
def profile():
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        language = request.form.get('language', 'en')
        
        if name:
            current_user.name = name
        current_user.language = language
        
        # Handle avatar upload
        if 'avatar' in request.files:
            file = request.files['avatar']
            if file and file.filename:
                # Delete old avatar
                if current_user.avatar and current_user.avatar != 'default-avatar.png':
                    old_path = os.path.join('uploads', 'avatars', current_user.avatar)
                    if os.path.exists(old_path):
                        os.remove(old_path)
                
                new_avatar = save_avatar(file)
                if new_avatar:
                    current_user.avatar = new_avatar
        
        db.session.commit()
        flash('Profile updated successfully!', 'success')
        return redirect(url_for('auth.profile'))
    
    return render_template('profile/index.html', user=current_user)