from app import create_app, db
from models.user import User
from models.badge import Badge

def create_admin():
    app = create_app()
    with app.app_context():
        # Check if admin exists
        admin = User.query.filter_by(email='admin@raastabd.com').first()
        
        if admin:
            print(f"Admin user already exists: {admin.email}")
            # Reset password
            admin.set_password('admin123')
            db.session.commit()
            print("Password reset to: admin123")
        else:
            # Create new admin
            admin = User(
                name='Admin User',
                email='admin@raastabd.com',
                role='admin',
                karma=1000,
                badge_count=0
            )
            admin.set_password('admin123')
            db.session.add(admin)
            db.session.commit()
            print("✅ Admin user created successfully!")
        
        # Initialize badges
        Badge.init_badges()
        print("✅ Badges initialized!")
        
        print("\n" + "="*50)
        print("LOGIN CREDENTIALS:")
        print("="*50)
        print(f"Email: admin@raastabd.com")
        print(f"Password: admin123")
        print("="*50)

if __name__ == '__main__':
    create_admin()