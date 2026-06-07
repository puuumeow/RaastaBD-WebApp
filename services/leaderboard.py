from app import db
from models.user import User
from models.badge import UserBadge

class LeaderboardService:
    @staticmethod
    def get_top_users(limit=50):
        users = User.query.filter_by(is_banned=False).order_by(User.karma.desc()).limit(limit).all()
        
        leaderboard = []
        for idx, user in enumerate(users, 1):
            leaderboard.append({
                'rank': idx,
                'user': user,
                'karma': user.karma,
                'badge_count': user.badge_count
            })
        
        return leaderboard
    
    @staticmethod
    def get_user_rank(user_id):
        rank = db.session.query(User).filter(
            User.is_banned == False,
            User.karma > db.session.query(User.karma).filter(User.id == user_id).scalar()
        ).count() + 1
        
        return rank