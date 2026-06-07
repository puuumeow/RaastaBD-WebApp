from flask import Blueprint, render_template, request, jsonify
from flask_login import login_required, current_user
from app import db
from models.report import Report
from models.route import SavedRoute
from models.traffic import TrafficJam
from models.notification import Notification
from datetime import datetime, timedelta

main_bp = Blueprint('main', __name__)

@main_bp.route('/')
@login_required
def dashboard():
    """Main dashboard view"""
    # Get recent reports
    recent_reports = Report.query.filter(Report.status != 'rejected').order_by(Report.created_at.desc()).limit(5).all()
    
    # Calculate stats
    user_total_reports = current_user.reports.count()
    user_resolved_reports = current_user.reports.filter_by(status='resolved').count()
    
    # System wide stats
    system_total_reports = Report.query.count()
    system_resolved_reports = Report.query.filter_by(status='resolved').count()
    
    # Resolution rate
    if system_total_reports > 0:
        resolution_rate = round((system_resolved_reports / system_total_reports) * 100)
    else:
        resolution_rate = 0
    
    return render_template('dashboard/index.html',
                         recent_reports=recent_reports,
                         user_total_reports=user_total_reports,
                         user_resolved_reports=user_resolved_reports,
                         system_total_reports=system_total_reports,
                         system_resolved_reports=system_resolved_reports,
                         resolution_rate=resolution_rate)

@main_bp.route('/map')
@login_required
def map_view():
    """Interactive map view"""
    return render_template('map/index.html')

@main_bp.route('/api/reports/nearby')
@login_required
def api_reports_nearby():
    """API endpoint for nearby reports"""
    lat = request.args.get('lat', type=float)
    lng = request.args.get('lng', type=float)
    
    if not lat or not lng:
        return jsonify([])
    
    reports = Report.query.filter(
        Report.latitude.between(lat - 0.05, lat + 0.05),
        Report.longitude.between(lng - 0.05, lng + 0.05),
        Report.status != 'rejected'
    ).all()
    
    return jsonify([r.to_dict() for r in reports])

@main_bp.route('/api/traffic/nearby')
@login_required
def api_traffic_nearby():
    """API endpoint for nearby traffic"""
    lat = request.args.get('lat', type=float)
    lng = request.args.get('lng', type=float)
    
    if not lat or not lng:
        return jsonify([])
    
    traffic = TrafficJam.query.filter(
        TrafficJam.latitude.between(lat - 0.05, lat + 0.05),
        TrafficJam.longitude.between(lng - 0.05, lng + 0.05),
        TrafficJam.is_active == True
    ).all()
    
    return jsonify([t.to_dict() for t in traffic])