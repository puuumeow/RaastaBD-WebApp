from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from flask_login import login_required, current_user
from app import db
from models.user import User
from models.report import Report
from models.moderation import ModerationLog
from models.notification import Notification
from services.karma_service import KarmaService
from functools import wraps
from datetime import datetime

admin_bp = Blueprint('admin', __name__)

def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated or current_user.role != 'admin':
            flash('Admin access required', 'danger')
            return redirect(url_for('main.dashboard'))
        return f(*args, **kwargs)
    return decorated_function

@admin_bp.route('/dashboard')
@login_required
@admin_required
def dashboard():
    total_users = User.query.count()
    active_users = User.query.filter_by(is_banned=False).count()
    banned_users = User.query.filter_by(is_banned=True).count()
    
    total_reports = Report.query.count()
    pending_reports = Report.query.filter_by(status='pending').count()
    acknowledged_reports = Report.query.filter_by(status='acknowledged').count()
    resolved_reports = Report.query.filter_by(status='resolved').count()
    rejected_reports = Report.query.filter_by(status='rejected').count()
    
    recent_reports = Report.query.order_by(Report.created_at.desc()).limit(10).all()
    recent_users = User.query.order_by(User.created_at.desc()).limit(10).all()
    recent_moderations = ModerationLog.query.order_by(ModerationLog.created_at.desc()).limit(10).all()
    
    return render_template('admin/dashboard.html',
                         total_users=total_users,
                         active_users=active_users,
                         banned_users=banned_users,
                         total_reports=total_reports,
                         pending_reports=pending_reports,
                         acknowledged_reports=acknowledged_reports,
                         resolved_reports=resolved_reports,
                         rejected_reports=rejected_reports,
                         recent_reports=recent_reports,
                         recent_users=recent_users,
                         recent_moderations=recent_moderations)

@admin_bp.route('/reports')
@login_required
@admin_required
def manage_reports():
    status_filter = request.args.get('status', 'all')
    
    if status_filter == 'all':
        reports = Report.query.order_by(Report.created_at.desc()).all()
    else:
        reports = Report.query.filter_by(status=status_filter).order_by(Report.created_at.desc()).all()
    
    return render_template('admin/reports.html', reports=reports, status_filter=status_filter)

@admin_bp.route('/reports/approve/<int:report_id>', methods=['POST'])
@login_required
@admin_required
def approve_report(report_id):
    report = Report.query.get_or_404(report_id)
    
    if report.status == 'pending':
        report.status = 'acknowledged'
        report.verified = True
        
        ModerationLog.log_action(
            admin_id=current_user.id,
            action='approve_report',
            report_id=report_id,
            reason='Report approved by admin'
        )
        
        Notification.create(
            user_id=report.user_id,
            title='Your report was approved! ✅',
            message=f'Your report "{report.title}" has been approved and acknowledged by authorities.',
            type='success',
            link=url_for('reports.view_report', report_id=report.id)
        )
        
        KarmaService.add_karma(report.user_id, 25, 'Report verified by admin')
        
        db.session.commit()
        flash(f'Report #{report_id} has been approved and acknowledged!', 'success')
    
    return redirect(url_for('admin.manage_reports'))

@admin_bp.route('/reports/resolve/<int:report_id>', methods=['POST'])
@login_required
@admin_required
def resolve_report(report_id):
    report = Report.query.get_or_404(report_id)
    
    if report.status != 'resolved':
        report.status = 'resolved'
        report.resolved_at = datetime.utcnow()
        
        ModerationLog.log_action(
            admin_id=current_user.id,
            action='resolve_report',
            report_id=report_id,
            reason='Issue resolved'
        )
        
        Notification.create(
            user_id=report.user_id,
            title='Your report has been resolved! 🎉',
            message=f'Good news! The issue "{report.title}" has been marked as resolved.',
            type='success',
            link=url_for('reports.view_report', report_id=report.id)
        )
        
        KarmaService.add_karma(report.user_id, 15, 'Report resolved')
        
        db.session.commit()
        flash(f'Report #{report_id} has been marked as resolved!', 'success')
    
    return redirect(url_for('admin.manage_reports'))

@admin_bp.route('/reports/reject/<int:report_id>', methods=['POST'])
@login_required
@admin_required
def reject_report(report_id):
    report = Report.query.get_or_404(report_id)
    reason = request.form.get('reason', 'No reason provided')
    
    if report.status != 'rejected':
        report.status = 'rejected'
        
        ModerationLog.log_action(
            admin_id=current_user.id,
            action='reject_report',
            report_id=report_id,
            reason=reason
        )
        
        Notification.create(
            user_id=report.user_id,
            title='Your report was rejected',
            message=f'Your report "{report.title}" was rejected. Reason: {reason}',
            type='danger',
            link=url_for('reports.view_report', report_id=report.id)
        )
        
        db.session.commit()
        flash(f'Report #{report_id} has been rejected!', 'warning')
    
    return redirect(url_for('admin.manage_reports'))

@admin_bp.route('/reports/delete/<int:report_id>', methods=['POST'])
@login_required
@admin_required
def delete_report(report_id):
    report = Report.query.get_or_404(report_id)
    
    ModerationLog.log_action(
        admin_id=current_user.id,
        action='delete_report',
        report_id=report_id,
        reason='Report deleted by admin'
    )
    
    Notification.create(
        user_id=report.user_id,
        title='Your report was deleted',
        message=f'Your report "{report.title}" has been deleted by an administrator.',
        type='danger'
    )
    
    db.session.delete(report)
    db.session.commit()
    
    flash(f'Report #{report_id} has been deleted!', 'danger')
    return redirect(url_for('admin.manage_reports'))

@admin_bp.route('/users')
@login_required
@admin_required
def manage_users():
    search = request.args.get('search', '')
    if search:
        users = User.query.filter(
            User.name.contains(search) | User.email.contains(search)
        ).all()
    else:
        users = User.query.all()
    
    return render_template('admin/users.html', users=users, search=search)

@admin_bp.route('/users/ban/<int:user_id>', methods=['POST'])
@login_required
@admin_required
def ban_user(user_id):
    user = User.query.get_or_404(user_id)
    
    if user.role == 'admin':
        flash('Cannot ban another admin user!', 'danger')
        return redirect(url_for('admin.manage_users'))
    
    if not user.is_banned:
        user.is_banned = True
        reason = request.form.get('reason', 'Violation of community guidelines')
        
        ModerationLog.log_action(
            admin_id=current_user.id,
            action='ban_user',
            user_id=user_id,
            reason=reason
        )
        
        Notification.create(
            user_id=user.id,
            title='Account Banned',
            message=f'Your account has been banned. Reason: {reason}. Contact support for more information.',
            type='danger'
        )
        
        db.session.commit()
        flash(f'User {user.name} has been banned!', 'warning')
    else:
        flash(f'User {user.name} is already banned!', 'info')
    
    return redirect(url_for('admin.manage_users'))

@admin_bp.route('/users/unban/<int:user_id>', methods=['POST'])
@login_required
@admin_required
def unban_user(user_id):
    user = User.query.get_or_404(user_id)
    
    if user.is_banned:
        user.is_banned = False
        
        ModerationLog.log_action(
            admin_id=current_user.id,
            action='unban_user',
            user_id=user_id,
            reason='User unbanned'
        )
        
        Notification.create(
            user_id=user.id,
            title='Account Unbanned',
            message='Your account has been unbanned. Please follow community guidelines.',
            type='success'
        )
        
        db.session.commit()
        flash(f'User {user.name} has been unbanned!', 'success')
    else:
        flash(f'User {user.name} is not banned!', 'info')
    
    return redirect(url_for('admin.manage_users'))

@admin_bp.route('/users/make-admin/<int:user_id>', methods=['POST'])
@login_required
@admin_required
def make_admin(user_id):
    user = User.query.get_or_404(user_id)
    
    if user.role != 'admin':
        user.role = 'admin'
        
        ModerationLog.log_action(
            admin_id=current_user.id,
            action='make_admin',
            user_id=user_id,
            reason='Promoted to admin'
        )
        
        Notification.create(
            user_id=user.id,
            title='You are now an Admin!',
            message='Congratulations! You have been promoted to administrator.',
            type='success'
        )
        
        db.session.commit()
        flash(f'User {user.name} is now an admin!', 'success')
    else:
        flash(f'User {user.name} is already an admin!', 'info')
    
    return redirect(url_for('admin.manage_users'))

@admin_bp.route('/logs')
@login_required
@admin_required
def moderation_logs():
    logs = ModerationLog.query.order_by(ModerationLog.created_at.desc()).all()
    return render_template('admin/moderation_logs.html', logs=logs)

@admin_bp.route('/badges')
@login_required
@admin_required
def manage_badges():
    from models.badge import Badge
    badges = Badge.query.all()
    return render_template('admin/badges.html', badges=badges)