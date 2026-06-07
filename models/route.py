from app import db
from datetime import datetime

class SavedRoute(db.Model):
    __tablename__ = 'saved_routes'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    origin = db.Column(db.String(200), nullable=False)
    destination = db.Column(db.String(200), nullable=False)
    transport_mode = db.Column(db.String(20), nullable=False)
    distance_km = db.Column(db.Float)
    estimated_time = db.Column(db.Integer)
    estimated_cost = db.Column(db.Float)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    TRANSPORT_MODES = {'bus': 'Bus', 'cng': 'CNG', 'rickshaw': 'Rickshaw', 'mrt': 'MRT', 'walk': 'Walk'}