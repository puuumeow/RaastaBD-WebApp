from app import db
from datetime import datetime

class Report(db.Model):
    __tablename__ = 'reports'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=False)
    damage_type = db.Column(db.String(50), nullable=False)
    severity = db.Column(db.String(20), default='medium')
    latitude = db.Column(db.Float, nullable=False)
    longitude = db.Column(db.Float, nullable=False)
    image = db.Column(db.String(200))
    status = db.Column(db.String(20), default='pending')
    upvotes = db.Column(db.Integer, default=0)
    verified = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    DAMAGE_TYPES = {'pothole': 'Pothole', 'broken_road': 'Broken Road', 'waterlogging': 'Waterlogging', 'debris': 'Debris'}
    SEVERITY_LEVELS = {'low': 'Low', 'medium': 'Medium', 'high': 'High', 'critical': 'Critical'}
    STATUS_OPTIONS = {'pending': 'Pending', 'acknowledged': 'Acknowledged', 'resolved': 'Resolved', 'rejected': 'Rejected'}
    
    def to_dict(self):
        return {
            'id': self.id,
            'title': self.title,
            'description': self.description,
            'damage_type': self.damage_type,
            'severity': self.severity,
            'latitude': self.latitude,
            'longitude': self.longitude,
            'status': self.status,
            'upvotes': self.upvotes,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }