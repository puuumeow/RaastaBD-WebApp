import os
from flask import Flask, render_template, redirect, url_for, flash, request, jsonify
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from flask_login import LoginManager, current_user
from config import config

# Initialize extensions
db = SQLAlchemy()
migrate = Migrate()
login_manager = LoginManager()

def create_app(config_name='default'):
    app = Flask(__name__, instance_relative_config=True)
    
    # Load config
    app.config.from_object(config[config_name])
    
    # Ensure upload directories exist
    uploads_dir = os.path.join(app.root_path, app.config['UPLOAD_FOLDER'])
    reports_dir = os.path.join(uploads_dir, 'reports')
    avatars_dir = os.path.join(uploads_dir, 'avatars')
    
    os.makedirs(uploads_dir, exist_ok=True)
    os.makedirs(reports_dir, exist_ok=True)
    os.makedirs(avatars_dir, exist_ok=True)
    
    # Initialize extensions with app
    db.init_app(app)
    migrate.init_app(app, db)
    login_manager.init_app(app)
    login_manager.login_view = 'auth.login'
    login_manager.login_message = 'Please log in to access this page.'
    
    @login_manager.user_loader
    def load_user(user_id):
        from models.user import User
        return User.query.get(int(user_id))
    
    # Global context processor - makes variables available to ALL templates
    @app.context_processor
    def inject_global_variables():
        from models.notification import Notification
        notifications = []
        unread_count = 0
        if current_user.is_authenticated:
            notifications = Notification.query.filter_by(user_id=current_user.id).order_by(Notification.created_at.desc()).limit(10).all()
            unread_count = Notification.query.filter_by(user_id=current_user.id, is_read=False).count()
        return dict(notifications=notifications, unread_count=unread_count)
    
    # Register blueprints
    from routes.auth import auth_bp
    from routes.main import main_bp
    from routes.reports import reports_bp
    from routes.routes_planner import routes_bp
    from routes.community import community_bp
    from routes.admin import admin_bp
    
    app.register_blueprint(auth_bp, url_prefix='/auth')
    app.register_blueprint(main_bp)
    app.register_blueprint(reports_bp, url_prefix='/reports')
    app.register_blueprint(routes_bp, url_prefix='/routes')
    app.register_blueprint(community_bp, url_prefix='/community')
    app.register_blueprint(admin_bp, url_prefix='/admin')
    
    # Error handlers
    @app.errorhandler(404)
    def not_found_error(error):
        return render_template('errors/404.html'), 404
    
    @app.errorhandler(500)
    def internal_error(error):
        db.session.rollback()
        return render_template('errors/500.html'), 500
    
    return app