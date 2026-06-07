from app import db
from models.user import User
from models.notification import Notification
from models.badge import Badge, UserBadge

class KarmaService:
    
    @staticmethod
    def add_karma(user_id, points, reason):
        """Add karma points to a user"""
        user = User.query.get(user_id)
        if not user:
            return
        
        old_karma = user.karma
        user.karma += points
        
        # Create notification for karma change
        if points > 0:
            Notification.create(
                user_id,
                f'+{points} Karma Points!',
                f'You earned {points} karma points for: {reason}',
                'success'
            )
        
        db.session.commit()
        
        # Check for badge upgrades after karma change
        KarmaService.check_badge_upgrade(user)
        
        return user.karma
    
    @staticmethod
    def check_badge_upgrade(user):
        """Check if user has earned any new badges"""
        # Get all badges user hasn't earned yet
        earned_badge_ids = [ub.badge_id for ub in user.user_badges.all()]
        available_badges = Badge.query.filter(
            Badge.karma_requirement <= user.karma
        ).all()
        
        # Filter out already earned badges
        new_badges = [badge for badge in available_badges if badge.id not in earned_badge_ids]
        
        for badge in new_badges:
            # Award the badge
            user_badge = UserBadge(user_id=user.id, badge_id=badge.id)
            db.session.add(user_badge)
            user.badge_count += 1
            
            # Create notification
            Notification.create(
                user.id,
                f'New Badge Earned: {badge.name}! 🎉',
                f'You earned the {badge.name} badge for reaching {badge.karma_requirement} karma points!',
                'badge'
            )
        
        if new_badges:
            db.session.commit()
    
    @staticmethod
    def deduct_karma(user_id, points, reason):
        """Deduct karma points from a user"""
        user = User.query.get(user_id)
        if not user:
            return
        
        user.karma = max(0, user.karma - points)
        
        Notification.create(
            user_id,
            f'-{points} Karma Points',
            f'You lost {points} karma points for: {reason}',
            'danger'
        )
        
        db.session.commit()