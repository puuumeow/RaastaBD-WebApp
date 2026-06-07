from app import db
from datetime import datetime

class Badge(db.Model):
    __tablename__ = 'badges'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50), unique=True, nullable=False)
    description = db.Column(db.String(200), nullable=False)
    icon = db.Column(db.String(50), nullable=False)
    karma_requirement = db.Column(db.Integer, nullable=False)
    color = db.Column(db.String(20), default='primary')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationship
    users = db.relationship('UserBadge', backref='badge', lazy='dynamic')
    
    @classmethod
    def init_badges(cls):
        """Initialize default badges"""
        badges = [
            ('Road Guardian', 'First report submitted', 'fa-shield-alt', 10, 'success'),
            ('Jam Buster', 'Reported 5 traffic jams', 'fa-traffic-light', 50, 'warning'),
            ('Community Hero', 'Helped verify 10 reports', 'fa-trophy', 100, 'danger'),
            ('Master Reporter', 'Submitted 25 reports', 'fa-star', 250, 'info'),
            ('Super Karma', 'Reached 500 karma points', 'fa-gem', 500, 'purple'),
            ('Early Bird', 'First week active user', 'fa-sun', 5, 'warning'),
            ('Problem Solver', 'Got 10 reports resolved', 'fa-check-circle', 200, 'success'),
        ]
        
        for name, desc, icon, karma, color in badges:
            if not cls.query.filter_by(name=name).first():
                badge = cls(
                    name=name,
                    description=desc,
                    icon=icon,
                    karma_requirement=karma,
                    color=color
                )
                db.session.add(badge)
        db.session.commit()
    
    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'description': self.description,
            'icon': self.icon,
            'karma_requirement': self.karma_requirement,
            'color': self.color
        }

class UserBadge(db.Model):
    __tablename__ = 'user_badges'
    
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), primary_key=True)
    badge_id = db.Column(db.Integer, db.ForeignKey('badges.id'), primary_key=True)
    earned_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        return {
            'badge': self.badge.to_dict(),
            'earned_at': self.earned_at.isoformat() if self.earned_at else None
        }