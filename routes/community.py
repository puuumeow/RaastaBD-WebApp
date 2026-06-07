from flask import Blueprint, render_template, request, jsonify
from flask_login import login_required, current_user
from app import db
from models.user import User
from models.report import Report

community_bp = Blueprint('community', __name__)

@community_bp.route('/feed')
@login_required
def feed():
    page = request.args.get('page', 1, type=int)
    reports = Report.query.filter(Report.status != 'rejected').order_by(Report.created_at.desc()).paginate(page=page, per_page=20)
    return render_template('community/feed.html', reports=reports)

@community_bp.route('/leaderboard')
@login_required
def leaderboard():
    top_users = User.query.filter_by(is_banned=False).order_by(User.karma.desc()).limit(50).all()
    return render_template('community/leaderboard.html', top_users=top_users)