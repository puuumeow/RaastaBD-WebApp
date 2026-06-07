from flask import Blueprint, render_template, redirect, url_for, flash, request, jsonify
from flask_login import login_required, current_user
from app import db
from models.traffic import TrafficJam
from services.karma_service import KarmaService
from datetime import datetime

traffic_bp = Blueprint('traffic', __name__)

@traffic_bp.route('/report', methods=['GET', 'POST'])
@login_required
def report_jam():
    if request.method == 'POST':
        latitude = request.form.get('latitude')
        longitude = request.form.get('longitude')
        congestion_level = request.form.get('congestion_level')
        description = request.form.get('description')
        
        if not latitude or not longitude or not congestion_level:
            flash('Please select location and congestion level', 'danger')
            return redirect(url_for('traffic.report_jam'))
        
        traffic = TrafficJam(
            user_id=current_user.id,
            latitude=float(latitude),
            longitude=float(longitude),
            congestion_level=congestion_level,
            description=description
        )
        
        db.session.add(traffic)
        db.session.commit()
        
        # Add karma
        KarmaService.add_karma(current_user.id, 10, 'reporting traffic jam')
        
        flash('Traffic jam reported successfully!', 'success')
        return redirect(url_for('main.dashboard'))
    
    return render_template('traffic/create.html')

@traffic_bp.route('/api/nearby')
def nearby_traffic():
    lat = request.args.get('lat', type=float)
    lng = request.args.get('lng', type=float)
    radius = request.args.get('radius', 5, type=float)
    
    if not lat or not lng:
        return jsonify({'error': 'Missing coordinates'}), 400
    
    # Simplified nearby query
    traffic_reports = TrafficJam.query.filter(
        TrafficJam.created_at > datetime.utcnow().replace(hour=0, minute=0, second=0)
    ).limit(50).all()
    
    results = []
    for report in traffic_reports:
        results.append({
            'id': report.id,
            'lat': report.latitude,
            'lng': report.longitude,
            'congestion': report.congestion_level,
            'description': report.description,
            'time': report.created_at.strftime('%I:%M %p')
        })
    
    return jsonify(results)