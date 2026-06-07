from app import db
from datetime import datetime
import json

class CommunityRoute(db.Model):
    __tablename__ = 'community_routes'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    origin = db.Column(db.String(200), nullable=False)
    origin_lat = db.Column(db.Float, nullable=False)
    origin_lng = db.Column(db.Float, nullable=False)
    destination = db.Column(db.String(200), nullable=False)
    dest_lat = db.Column(db.Float, nullable=False)
    dest_lng = db.Column(db.Float, nullable=False)
    transport_mode = db.Column(db.String(20), nullable=False)
    distance_km = db.Column(db.Float)
    estimated_time = db.Column(db.Integer)
    estimated_cost = db.Column(db.Float)
    route_name = db.Column(db.String(100))
    description = db.Column(db.Text)
    waypoints = db.Column(db.Text)  # JSON string of waypoints
    upvotes = db.Column(db.Integer, default=0)
    downvotes = db.Column(db.Integer, default=0)
    is_verified = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationships
    user = db.relationship('User', backref='community_routes')
    
    @property
    def vote_score(self):
        return self.upvotes - self.downvotes
    
    @property
    def user_name(self):
        return self.user.name if self.user else 'Unknown'
    
    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'user_name': self.user_name,
            'origin': self.origin,
            'origin_lat': self.origin_lat,
            'origin_lng': self.origin_lng,
            'destination': self.destination,
            'dest_lat': self.dest_lat,
            'dest_lng': self.dest_lng,
            'transport_mode': self.transport_mode,
            'distance_km': self.distance_km,
            'estimated_time': self.estimated_time,
            'estimated_cost': self.estimated_cost,
            'route_name': self.route_name,
            'description': self.description,
            'waypoints': json.loads(self.waypoints) if self.waypoints else [],
            'upvotes': self.upvotes,
            'downvotes': self.downvotes,
            'vote_score': self.vote_score,
            'is_verified': self.is_verified,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }
    
    def __repr__(self):
        return f'<CommunityRoute {self.route_name}>'