from app import create_app, db
from models.user import User
from models.report import Report
from models.badge import Badge
from datetime import datetime, timedelta
import random

def seed_database():
    app = create_app()
    with app.app_context():
        print("🌱 Starting database seeding with image placeholders...")
        
        # Check if we already have data
        if Report.query.count() > 10:
            print("✅ Database already has data. Skipping seed.")
            return
        
        # Create demo users
        demo_users = [
            {'name': 'Rahim Ahmed', 'email': 'rahim@example.com', 'karma': 245},
            {'name': 'Karima Begum', 'email': 'karima@example.com', 'karma': 180},
            {'name': 'Shahidul Islam', 'email': 'shahidul@example.com', 'karma': 95},
            {'name': 'Fatema Akter', 'email': 'fatema@example.com', 'karma': 420},
            {'name': 'Kamal Hossain', 'email': 'kamal@example.com', 'karma': 310},
        ]
        
        created_users = []
        for user_data in demo_users:
            user = User.query.filter_by(email=user_data['email']).first()
            if not user:
                user = User(
                    name=user_data['name'],
                    email=user_data['email'],
                    role='user',
                    karma=user_data['karma']
                )
                user.set_password('demo123')
                db.session.add(user)
                created_users.append(user)
        
        # Make sure admin exists
        admin = User.query.filter_by(email='admin@raastabd.com').first()
        if not admin:
            admin = User(
                name='Admin User',
                email='admin@raastabd.com',
                role='admin',
                karma=1000
            )
            admin.set_password('admin123')
            db.session.add(admin)
        
        db.session.commit()
        
        # Get all users
        all_users = User.query.all()
        
        # Demo reports with SPECIFIC IMAGE NAMES
        demo_reports = [
            {
                'title': 'Large pothole on Mirpur Road',
                'description': 'A massive pothole about 3 feet wide and 1 foot deep near Mirpur 12. Causing traffic jams and damaging vehicle tires.',
                'damage_type': 'pothole',
                'severity': 'high',
                'latitude': 23.8067,
                'longitude': 90.3768,
                'status': 'pending',
                'upvotes': 12,
                'days_ago': 1,
                'image': 'pothole_1.jpg'
            },
            {
                'title': 'Severe waterlogging at Farmgate',
                'description': 'After every light rain, the entire Farmgate area gets flooded. Water stands for 3-4 days.',
                'damage_type': 'waterlogging',
                'severity': 'critical',
                'latitude': 23.7645,
                'longitude': 90.3909,
                'status': 'acknowledged',
                'upvotes': 28,
                'days_ago': 2,
                'image': 'waterlogging_1.jpg'
            },
            {
                'title': 'Broken road surface at Uttara',
                'description': 'The road surface has completely broken apart. Large cracks and missing asphalt near Uttara Sector 10.',
                'damage_type': 'broken_road',
                'severity': 'high',
                'latitude': 23.8759,
                'longitude': 90.3849,
                'status': 'pending',
                'upvotes': 7,
                'days_ago': 3,
                'image': 'broken_road_1.jpg'
            },
            {
                'title': 'Construction debris near Airport',
                'description': 'Construction materials and sand scattered on the highway causing severe traffic slowdown.',
                'damage_type': 'debris',
                'severity': 'medium',
                'latitude': 23.8433,
                'longitude': 90.4005,
                'status': 'resolved',
                'upvotes': 5,
                'days_ago': 8,
                'image': 'debris_1.jpg'
            },
            {
                'title': 'Missing manhole cover at Gulshan',
                'description': 'Dangerous missing manhole cover on Gulshan Avenue. Very hazardous for pedestrians and vehicles.',
                'damage_type': 'pothole',
                'severity': 'critical',
                'latitude': 23.7925,
                'longitude': 90.4177,
                'status': 'pending',
                'upvotes': 34,
                'days_ago': 1,
                'image': 'pothole_2.jpg'
            },
            {
                'title': 'Cracked road at Dhanmondi Lake',
                'description': 'Deep cracks appearing on the road surface near Dhanmondi Lake. Getting worse every day.',
                'damage_type': 'broken_road',
                'severity': 'medium',
                'latitude': 23.7450,
                'longitude': 90.3818,
                'status': 'pending',
                'upvotes': 3,
                'days_ago': 5,
                'image': 'cracked_road_1.jpg'
            },
            {
                'title': 'Water accumulation at Shyamoli',
                'description': 'Road completely flooded after light rain. Drainage system completely blocked.',
                'damage_type': 'waterlogging',
                'severity': 'high',
                'latitude': 23.7780,
                'longitude': 90.3681,
                'status': 'acknowledged',
                'upvotes': 19,
                'days_ago': 2,
                'image': 'waterlogging_2.jpg'
            },
            {
                'title': 'Multiple potholes at Banglamotor',
                'description': 'Several large potholes at Banglamotor intersection causing major traffic jams.',
                'damage_type': 'pothole',
                'severity': 'high',
                'latitude': 23.7388,
                'longitude': 90.3945,
                'status': 'pending',
                'upvotes': 15,
                'days_ago': 1,
                'image': 'pothole_3.jpg'
            },
            {
                'title': 'Road collapse near Mohakhali',
                'description': 'Road partially collapsed near Mohakhali flyover. Traffic being diverted.',
                'damage_type': 'broken_road',
                'severity': 'critical',
                'latitude': 23.7775,
                'longitude': 90.4056,
                'status': 'pending',
                'upvotes': 42,
                'days_ago': 1,
                'image': 'road_collapse_1.jpg'
            },
            {
                'title': 'Construction debris on Bijoy Sarani',
                'description': 'Sand and construction materials blocking one full lane on Bijoy Sarani.',
                'damage_type': 'debris',
                'severity': 'medium',
                'latitude': 23.7905,
                'longitude': 90.4089,
                'status': 'resolved',
                'upvotes': 8,
                'days_ago': 10,
                'image': 'debris_2.jpg'
            },
            {
                'title': 'Pothole at Shahbagh intersection',
                'description': 'Large pothole right at Shahbagh crossing causing traffic chaos during peak hours.',
                'damage_type': 'pothole',
                'severity': 'high',
                'latitude': 23.7380,
                'longitude': 90.3960,
                'status': 'acknowledged',
                'upvotes': 23,
                'days_ago': 3,
                'image': 'pothole_4.jpg'
            },
            {
                'title': 'Waterlogging at Jatrabari',
                'description': 'Severe waterlogging at Jatrabari intersection. Road completely impassable.',
                'damage_type': 'waterlogging',
                'severity': 'critical',
                'latitude': 23.7125,
                'longitude': 90.4290,
                'status': 'pending',
                'upvotes': 31,
                'days_ago': 2,
                'image': 'waterlogging_3.jpg'
            },
            {
                'title': 'Broken road at Banani DOHS',
                'description': 'Road surface breaking apart in Banani DOHS area. Very bumpy ride.',
                'damage_type': 'broken_road',
                'severity': 'medium',
                'latitude': 23.7965,
                'longitude': 90.4065,
                'status': 'resolved',
                'upvotes': 6,
                'days_ago': 15,
                'image': 'broken_road_2.jpg'
            },
            {
                'title': 'Debris on Pragati Sarani',
                'description': 'Construction waste scattered on Pragati Sarani causing traffic slowdown.',
                'damage_type': 'debris',
                'severity': 'low',
                'latitude': 23.8150,
                'longitude': 90.4230,
                'status': 'pending',
                'upvotes': 2,
                'days_ago': 4,
                'image': 'debris_3.jpg'
            },
            {
                'title': 'Giant pothole at Motijheel',
                'description': 'Extremely large pothole in front of Motijheel commercial area. Damaged many vehicles.',
                'damage_type': 'pothole',
                'severity': 'critical',
                'latitude': 23.7335,
                'longitude': 90.4180,
                'status': 'pending',
                'upvotes': 56,
                'days_ago': 1,
                'image': 'pothole_5.jpg'
            }
        ]
        
        # Create reports
        reports_created = 0
        for report_data in demo_reports:
            user = random.choice(all_users)
            created_date = datetime.utcnow() - timedelta(days=report_data['days_ago'])
            
            report = Report(
                user_id=user.id,
                title=report_data['title'],
                description=report_data['description'],
                damage_type=report_data['damage_type'],
                severity=report_data['severity'],
                latitude=report_data['latitude'],
                longitude=report_data['longitude'],
                status=report_data['status'],
                upvotes=report_data['upvotes'],
                image=report_data['image'],  # Image filename
                created_at=created_date
            )
            db.session.add(report)
            reports_created += 1
        
        # Initialize badges
        Badge.init_badges()
        
        db.session.commit()
        
        # Print summary
        print("\n" + "="*60)
        print("🎉 DATABASE SEEDING COMPLETE!")
        print("="*60)
        print(f"\n📊 Summary:")
        print(f"   ✅ Users created: {len(created_users)}")
        print(f"   ✅ Reports created: {reports_created}")
        print(f"   ✅ Admin user: admin@raastabd.com (password: admin123)")
        
        print(f"\n📸 IMAGES NEEDED - Download these from the internet:")
        print("="*60)
        
        # List all unique image names needed
        image_names = set([r['image'] for r in demo_reports])
        for img_name in sorted(image_names):
            print(f"   📷 {img_name}")
        
        print("\n" + "="*60)
        print("📁 INSTRUCTIONS TO ADD IMAGES:")
        print("="*60)
        print("\n1. Download images from Google/Unsplash/Pexels")
        print("   Search for: 'road pothole Bangladesh', 'Dhaka traffic jam', etc.")
        print("\n2. Save and rename images to the names listed above")
        print("\n3. Move images to the correct folder:")
        print("   📂 F:\\Projects\\RaastaBD\\static\\uploads\\reports\\")
        print("\n4. Run this command to verify images:")
        print("   dir F:\\Projects\\RaastaBD\\static\\uploads\\reports\\")
        print("\n5. Restart the app and view reports!")
        print("="*60)

if __name__ == '__main__':
    seed_database()