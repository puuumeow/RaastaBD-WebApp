from app import create_app, db
from models.user import User
from models.badge import Badge

def init_database():
    app = create_app()
    with app.app_context():
        admin = User.query.filter_by(email='admin@raastabd.com').first()
        if not admin:
            admin = User(name='Admin User', email='admin@raastabd.com', role='admin', karma=1000)
            admin.set_password('admin123')
            db.session.add(admin)
            print("Admin user created!")
        
        Badge.init_badges()
        print("Badges initialized!")
        
        db.session.commit()
        print("Database initialization complete!")

if __name__ == '__main__':
    init_database()