from app import db
from datetime import datetime

class ModerationLog(db.Model):
    __tablename__ = 'moderation_logs'
    
    id = db.Column(db.Integer, primary_key=True)
    admin_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    report_id = db.Column(db.Integer, db.ForeignKey('reports.id'), nullable=True)
    target_user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)
    action = db.Column(db.String(50), nullable=False)
    reason = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationships - FIXED: removed duplicate backref names
    admin = db.relationship('User', foreign_keys=[admin_id], backref='moderation_logs_as_admin')
    target_user = db.relationship('User', foreign_keys=[target_user_id], backref='moderation_logs_as_target')
    report = db.relationship('Report', backref='moderation_logs')
    
    ACTIONS = {
        'ban_user': 'User Banned',
        'unban_user': 'User Unbanned',
        'delete_report': 'Report Deleted',
        'resolve_report': 'Report Resolved',
        'approve_report': 'Report Approved',
        'reject_report': 'Report Rejected',
        'make_admin': 'User Promoted to Admin'
    }
    
    @classmethod
    def log_action(cls, admin_id, action, report_id=None, user_id=None, reason=None):
        log = cls(
            admin_id=admin_id,
            report_id=report_id,
            target_user_id=user_id,
            action=action,
            reason=reason
        )
        db.session.add(log)
        db.session.commit()
        return log
    
    @property
    def action_label(self):
        return self.ACTIONS.get(self.action, self.action)
    
    @property
    def admin_name(self):
        from models.user import User
        admin = User.query.get(self.admin_id)
        return admin.name if admin else 'Unknown'
    
    def to_dict(self):
        return {
            'id': self.id,
            'admin_name': self.admin_name,
            'action': self.action,
            'action_label': self.action_label,
            'reason': self.reason,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }