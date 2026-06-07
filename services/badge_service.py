from app import db
from models.badge import Badge, UserBadge

class BadgeService:
    
    @staticmethod
    def get_all_badges():
        """Get all badges"""
        return Badge.query.order_by(Badge.karma_requirement).all()
    
    @staticmethod
    def get_user_badges(user_id):
        """Get badges earned by user"""
        return UserBadge.query.filter_by(user_id=user_id).all()
    
    @staticmethod
    def get_next_badges(user_karma):
        """Get badges user can earn next"""
        return Badge.query.filter(Badge.karma_requirement > user_karma).order_by(Badge.karma_requirement).limit(3).all()
    
    @staticmethod
    def get_badge_progress(user_karma, badge_karma):
        """Calculate progress percentage towards a badge"""
        if user_karma >= badge_karma:
            return 100
        return int((user_karma / badge_karma) * 100)