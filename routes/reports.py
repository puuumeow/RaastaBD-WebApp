from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from flask_login import login_required, current_user
from app import db
from models.report import Report
from models.notification import Notification
from services.karma_service import KarmaService
import os
from werkzeug.utils import secure_filename
from PIL import Image
import uuid

reports_bp = Blueprint('reports', __name__)

ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'webp'}

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def save_image(file, folder='reports'):
    if file and allowed_file(file.filename):
        ext = file.filename.rsplit('.', 1)[1].lower()
        filename = f"{uuid.uuid4().hex}.{ext}"
        
        # FIXED: Save to static/uploads for proper serving
        filepath = os.path.join('static', 'uploads', folder, filename)
        
        # Create directory if not exists
        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        
        # Save and compress image
        img = Image.open(file)
        if img.mode in ('RGBA', 'P'):
            img = img.convert('RGB')
        img.thumbnail((1200, 1200))
        img.save(filepath, quality=85, optimize=True)
        
        print(f"✅ Image saved to: {filepath}")  # Debug line
        return filename
    return None

@reports_bp.route('/create', methods=['GET', 'POST'])  # Add 'GET' here
@login_required
def create_report():
    if request.method == 'POST':
        # Handle POST request for creating a report
        pass

    # GET request - show the form
    return render_template('reports/create.html')

@reports_bp.route('/<int:report_id>')
@login_required
def view_report(report_id):
    report = Report.query.get_or_404(report_id)
    return render_template('reports/detail.html', report=report)

@reports_bp.route('/<int:report_id>/upvote', methods=['POST'])
@login_required
def upvote_report(report_id):
    report = Report.query.get_or_404(report_id)
    
    # Simple upvote (in production, track per user)
    report.upvotes += 1
    
    # Give karma to report author if not self-upvote
    if report.user_id != current_user.id:
        KarmaService.add_karma(report.user_id, 2, 'Upvote received')
    
    db.session.commit()
    return jsonify({'success': True, 'upvotes': report.upvotes})

@reports_bp.route('/my-reports')
@login_required
def my_reports():
    reports = Report.query.filter_by(user_id=current_user.id).order_by(Report.created_at.desc()).all()
    return render_template('reports/my_reports.html', reports=reports)

@reports_bp.route('/<int:report_id>/report-abuse', methods=['POST'])
@login_required
def report_abuse(report_id):
    report = Report.query.get_or_404(report_id)
    # In production, log this to a table
    return jsonify({'success': True})