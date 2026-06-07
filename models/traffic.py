from app import db
from datetime import datetime

class TrafficJam(db.Model):
    __tablename__ = 'traffic_jams'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    latitude = db.Column(db.Float, nullable=False)
    longitude = db.Column(db.Float, nullable=False)
    congestion_level = db.Column(db.String(20), nullable=False)
    description = db.Column(db.Text)
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    CONGESTION_LEVELS = {'light': 'Light', 'moderate': 'Moderate', 'heavy': 'Heavy', 'gridlock': 'Gridlock'}