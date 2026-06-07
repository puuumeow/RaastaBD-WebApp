from flask import Blueprint, render_template, request, jsonify, flash, redirect, url_for
from flask_login import login_required, current_user
from app import db
from models.route import SavedRoute
from models.community_route import CommunityRoute
from models.notification import Notification
from services.karma_service import KarmaService
from math import radians, sin, cos, sqrt, atan2
import json
import random

routes_bp = Blueprint('routes', __name__)

def calculate_distance(lat1, lon1, lat2, lon2):
    """Calculate distance between two points in km using Haversine formula"""
    try:
        R = 6371
        lat1, lon1, lat2, lon2 = map(radians, [float(lat1), float(lon1), float(lat2), float(lon2)])
        dlat = lat2 - lat1
        dlon = lon2 - lon1
        a = sin(dlat/2)**2 + cos(lat1) * cos(lat2) * sin(dlon/2)**2
        c = 2 * atan2(sqrt(a), sqrt(1-a))
        distance = R * c
        return distance
    except:
        return 5.0

def estimate_time(distance_km, transport_mode, traffic_factor=1.0):
    """Estimate travel time based on mode, distance, and traffic"""
    speeds = {
        'bus': 25,
        'cng': 20,
        'rickshaw': 10,
        'mrt': 40,
        'walk': 5,
        'car': 30
    }
    speed = speeds.get(transport_mode, 20) * traffic_factor
    if speed <= 0:
        speed = 20
    time_hours = distance_km / speed
    return max(1, int(time_hours * 60))

def estimate_cost(distance_km, transport_mode):
    """Estimate cost based on mode and distance (BDT)"""
    rates = {
        'bus': 2.5,
        'cng': 10,
        'rickshaw': 8,
        'mrt': 3,
        'walk': 0,
        'car': 25
    }
    rate = rates.get(transport_mode, 5)
    return round(distance_km * rate, 2)

def get_alternative_routes(origin_lat, origin_lng, dest_lat, dest_lng, transport_mode):
    """Generate alternative route suggestions"""
    alternatives = []
    
    # Calculate direct route
    direct_distance = calculate_distance(origin_lat, origin_lng, dest_lat, dest_lng)
    
    # Alternative 1: Slightly longer but less traffic (add 10-20% distance)
    alt1_distance = direct_distance * random.uniform(1.1, 1.2)
    alt1_traffic = 'Light'
    alt1_traffic_color = '#10b981'
    alt1_traffic_factor = 0.8
    
    # Alternative 2: Shorter but more traffic (5-10% less distance but heavy traffic)
    alt2_distance = direct_distance * random.uniform(0.85, 0.95)
    alt2_traffic = 'Heavy'
    alt2_traffic_color = '#dc2626'
    alt2_traffic_factor = 1.4
    
    # Alternative 3: Eco-friendly route (walk + bus combination for last mile)
    alt3_distance = direct_distance * 1.15
    alt3_traffic = 'Moderate'
    alt3_traffic_color = '#f59e0b'
    alt3_traffic_factor = 1.0
    
    # Generate waypoints for visualization
    def generate_waypoints(lat1, lng1, lat2, lng2, offset_factor=0.02):
        """Generate intermediate points for alternative routes"""
        mid_lat = (lat1 + lat2) / 2
        mid_lng = (lng1 + lng2) / 2
        
        # Add offset to create different paths
        import math
        angle = random.uniform(0, 2 * math.pi)
        offset_lat = math.cos(angle) * offset_factor
        offset_lng = math.sin(angle) * offset_factor
        
        return [
            [lat1, lng1],
            [mid_lat + offset_lat, mid_lng + offset_lng],
            [lat2, lng2]
        ]
    
    alternatives = [
        {
            'id': 1,
            'name': 'Recommended Route',
            'description': 'Best balance of time and cost',
            'distance': round(direct_distance, 1),
            'time': estimate_time(direct_distance, transport_mode, 1.0),
            'cost': estimate_cost(direct_distance, transport_mode),
            'traffic': 'Moderate',
            'traffic_color': '#f59e0b',
            'traffic_icon': '🟡',
            'is_recommended': True,
            'waypoints': generate_waypoints(origin_lat, origin_lng, dest_lat, dest_lng, 0.01)
        },
        {
            'id': 2,
            'name': 'Less Traffic Route',
            'description': 'Slightly longer but avoids traffic jams',
            'distance': round(alt1_distance, 1),
            'time': estimate_time(alt1_distance, transport_mode, alt1_traffic_factor),
            'cost': estimate_cost(alt1_distance, transport_mode),
            'traffic': alt1_traffic,
            'traffic_color': alt1_traffic_color,
            'traffic_icon': '🟢',
            'is_recommended': False,
            'waypoints': generate_waypoints(origin_lat, origin_lng, dest_lat, dest_lng, 0.03)
        },
        {
            'id': 3,
            'name': 'Shortest Route',
            'description': 'Shortest distance but may have heavy traffic',
            'distance': round(alt2_distance, 1),
            'time': estimate_time(alt2_distance, transport_mode, alt2_traffic_factor),
            'cost': estimate_cost(alt2_distance, transport_mode),
            'traffic': alt2_traffic,
            'traffic_color': alt2_traffic_color,
            'traffic_icon': '🔴',
            'is_recommended': False,
            'waypoints': generate_waypoints(origin_lat, origin_lng, dest_lat, dest_lng, 0.005)
        },
        {
            'id': 4,
            'name': 'Eco-Friendly Route',
            'description': 'Suggested for bus + walking combination',
            'distance': round(alt3_distance, 1),
            'time': estimate_time(alt3_distance, transport_mode, alt3_traffic_factor),
            'cost': estimate_cost(alt3_distance, 'bus') * 0.7,
            'traffic': alt3_traffic,
            'traffic_color': alt3_traffic_color,
            'traffic_icon': '🟡',
            'is_recommended': False,
            'waypoints': generate_waypoints(origin_lat, origin_lng, dest_lat, dest_lng, 0.02)
        }
    ]
    
    return alternatives

@routes_bp.route('/planner')
@login_required
def planner():
    saved_routes = SavedRoute.query.filter_by(user_id=current_user.id).all()
    return render_template('routes/planner.html', saved_routes=saved_routes)

@routes_bp.route('/geocode', methods=['POST'])
@login_required
def geocode():
    data = request.get_json()
    address = data.get('address', '')
    
    if not address:
        return jsonify({'error': 'No address provided'}), 400
    
    # Common Dhaka locations database
    locations = {
        'ecb': {'lat': 23.8103, 'lng': 90.4125, 'name': 'ECB Square, Dhaka'},
        'mirpur': {'lat': 23.8067, 'lng': 90.3768, 'name': 'Mirpur, Dhaka'},
        'mirpur 10': {'lat': 23.8067, 'lng': 90.3768, 'name': 'Mirpur 10, Dhaka'},
        'mirpur 12': {'lat': 23.8110, 'lng': 90.3690, 'name': 'Mirpur 12, Dhaka'},
        'gulshan': {'lat': 23.7925, 'lng': 90.4177, 'name': 'Gulshan, Dhaka'},
        'dhanmondi': {'lat': 23.7450, 'lng': 90.3818, 'name': 'Dhanmondi, Dhaka'},
        'uttara': {'lat': 23.8759, 'lng': 90.3849, 'name': 'Uttara, Dhaka'},
        'motijheel': {'lat': 23.7335, 'lng': 90.4180, 'name': 'Motijheel, Dhaka'},
        'farmgate': {'lat': 23.7645, 'lng': 90.3909, 'name': 'Farmgate, Dhaka'},
        'banglamotor': {'lat': 23.7388, 'lng': 90.3945, 'name': 'Banglamotor, Dhaka'},
        'airport': {'lat': 23.8433, 'lng': 90.4005, 'name': 'Dhaka Airport'},
        'banani': {'lat': 23.7965, 'lng': 90.4065, 'name': 'Banani, Dhaka'},
    }
    
    address_lower = address.lower()
    for key, loc in locations.items():
        if key in address_lower:
            return jsonify({
                'success': True,
                'lat': loc['lat'],
                'lng': loc['lng'],
                'display_name': loc['name']
            })
    
    return jsonify({
        'success': True,
        'lat': 23.8103,
        'lng': 90.4125,
        'display_name': f'{address}, Dhaka'
    })

@routes_bp.route('/calculate', methods=['POST'])
@login_required
def calculate_route():
    try:
        data = request.get_json()
        
        origin_lat = data.get('origin_lat')
        origin_lng = data.get('origin_lng')
        dest_lat = data.get('dest_lat')
        dest_lng = data.get('dest_lng')
        transport_mode = data.get('transport_mode', 'car')
        
        if not origin_lat or not dest_lat:
            return jsonify({'error': 'Please select both origin and destination'}), 400
        
        # Get alternative routes
        alternatives = get_alternative_routes(origin_lat, origin_lng, dest_lat, dest_lng, transport_mode)
        
        # Get current traffic at origin
        def get_traffic_at_location(lat, lng):
            distance_to_center = calculate_distance(lat, lng, 23.8103, 90.4125)
            if distance_to_center < 3:
                return 'Heavy', '#dc2626', '🔴'
            elif distance_to_center < 7:
                return 'Moderate', '#f59e0b', '🟡'
            else:
                return 'Light', '#10b981', '🟢'
        
        current_traffic, traffic_color, traffic_icon = get_traffic_at_location(origin_lat, origin_lng)
        
        # Get the recommended route (first alternative)
        recommended = alternatives[0] if alternatives else None
        
        return jsonify({
            'success': True,
            'distance': recommended['distance'] if recommended else 0,
            'time': recommended['time'] if recommended else 0,
            'cost': recommended['cost'] if recommended else 0,
            'alternatives': alternatives,
            'current_traffic': current_traffic,
            'traffic_color': traffic_color,
            'traffic_icon': traffic_icon,
            'transport_mode': transport_mode
        })
        
    except Exception as e:
        print(f"Route calculation error: {e}")
        return jsonify({'error': str(e)}), 500

@routes_bp.route('/save', methods=['POST'])
@login_required
def save_route():
    try:
        data = request.get_json()
        
        # Check if user can add more routes (max 3)
        route_count = SavedRoute.query.filter_by(user_id=current_user.id).count()
        if route_count >= 3:
            return jsonify({'error': 'You can only save up to 3 routes. Delete an existing route first.'}), 400
        
        # Create new saved route
        route = SavedRoute(
            user_id=current_user.id,
            origin=data.get('origin', 'Unknown'),
            origin_lat=data.get('origin_lat'),
            origin_lng=data.get('origin_lng'),
            destination=data.get('destination', 'Unknown'),
            dest_lat=data.get('dest_lat'),
            dest_lng=data.get('dest_lng'),
            transport_mode=data.get('transport_mode', 'car'),
            distance_km=data.get('distance'),
            estimated_time=data.get('time'),
            estimated_cost=data.get('cost'),
            route_name=data.get('route_name', f"{data.get('origin', 'Start')} to {data.get('destination', 'End')}")
        )
        
        db.session.add(route)
        db.session.commit()
        
        # Create notification for successful save
        Notification.create(
            user_id=current_user.id,
            title='Route Saved!',
            message=f'Your route "{route.route_name}" has been saved successfully.',
            type='success'
        )

        return jsonify({'success': True, 'message': 'Route saved successfully!'})
        
    except Exception as e:
        print(f"Save route error: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({'error': str(e)}), 500

@routes_bp.route('/saved/<int:route_id>', methods=['GET'])
@login_required
def get_saved_route(route_id):
    route = SavedRoute.query.get_or_404(route_id)
    if route.user_id != current_user.id:
        return jsonify({'error': 'Unauthorized'}), 403
    
    return jsonify({
        'origin': route.origin,
        'origin_lat': route.origin_lat,
        'origin_lng': route.origin_lng,
        'destination': route.destination,
        'dest_lat': route.dest_lat,
        'dest_lng': route.dest_lng,
        'transport_mode': route.transport_mode,
        'distance_km': route.distance_km,
        'estimated_time': route.estimated_time,
        'estimated_cost': route.estimated_cost
    })

@routes_bp.route('/saved/<int:route_id>', methods=['DELETE'])
@login_required
def delete_saved_route(route_id):
    route = SavedRoute.query.get_or_404(route_id)
    if route.user_id != current_user.id:
        return jsonify({'error': 'Unauthorized'}), 403
    
    db.session.delete(route)
    db.session.commit()
    return jsonify({'success': True})

@routes_bp.route('/saved-routes', methods=['GET'])
@login_required
def get_saved_routes():
    """Get all saved routes for current user"""
    routes = SavedRoute.query.filter_by(user_id=current_user.id).order_by(SavedRoute.created_at.desc()).all()
    return jsonify([{
        'id': r.id,
        'origin': r.origin,
        'destination': r.destination,
        'transport_mode': r.transport_mode,
        'distance_km': r.distance_km,
        'estimated_time': r.estimated_time,
        'estimated_cost': r.estimated_cost,
        'route_name': r.route_name,
        'created_at': r.created_at.isoformat() if r.created_at else None
    } for r in routes])

@routes_bp.route('/community-routes')
@login_required
def community_routes():
    """View all community shared routes"""
    routes = CommunityRoute.query.order_by(CommunityRoute.upvotes.desc()).all()
    return render_template('routes/community_routes.html', routes=routes)

@routes_bp.route('/community-routes/share', methods=['POST'])
@login_required
def share_route():
    """Share a route with the community"""
    data = request.get_json()
    
    # Check if route already exists
    existing = CommunityRoute.query.filter_by(
        user_id=current_user.id,
        origin_lat=data.get('origin_lat'),
        dest_lat=data.get('dest_lat'),
        transport_mode=data.get('transport_mode')
    ).first()
    
    if existing:
        return jsonify({'error': 'You already shared a similar route'}), 400
    
    route = CommunityRoute(
        user_id=current_user.id,
        origin=data.get('origin'),
        origin_lat=data.get('origin_lat'),
        origin_lng=data.get('origin_lng'),
        destination=data.get('destination'),
        dest_lat=data.get('dest_lat'),
        dest_lng=data.get('dest_lng'),
        transport_mode=data.get('transport_mode'),
        distance_km=data.get('distance'),
        estimated_time=data.get('time'),
        estimated_cost=data.get('cost'),
        route_name=data.get('route_name'),
        description=data.get('description'),
        waypoints=json.dumps(data.get('waypoints', []))
    )
    
    db.session.add(route)
    db.session.commit()
    
    # Give karma for sharing
    KarmaService.add_karma(current_user.id, 5, 'Shared a route with community')
    
    return jsonify({'success': True, 'message': 'Route shared with community!'})

@routes_bp.route('/community-routes/vote/<int:route_id>', methods=['POST'])
@login_required
def vote_route(route_id):
    """Upvote or downvote a community route"""
    route = CommunityRoute.query.get_or_404(route_id)
    vote_type = request.json.get('vote_type')
    
    if vote_type == 'upvote':
        route.upvotes += 1
        if route.user_id != current_user.id:
            KarmaService.add_karma(route.user_id, 1, 'Route upvoted')
    elif vote_type == 'downvote':
        route.downvotes += 1
    
    db.session.commit()
    
    return jsonify({
        'success': True, 
        'upvotes': route.upvotes, 
        'downvotes': route.downvotes,
        'score': route.vote_score
    })

@routes_bp.route('/community-routes/<int:route_id>', methods=['GET'])
@login_required
def get_community_route(route_id):
    """Get a specific community route"""
    route = CommunityRoute.query.get_or_404(route_id)
    return jsonify(route.to_dict())

@routes_bp.route('/community-routes/<int:route_id>/use', methods=['POST'])
@login_required
def use_community_route(route_id):
    """Use a community route as your current route"""
    route = CommunityRoute.query.get_or_404(route_id)
    
    # Save as user's saved route
    if SavedRoute.can_add_route(current_user.id):
        saved = SavedRoute(
            user_id=current_user.id,
            origin=route.origin,
            origin_lat=route.origin_lat,
            origin_lng=route.origin_lng,
            destination=route.destination,
            dest_lat=route.dest_lat,
            dest_lng=route.dest_lng,
            transport_mode=route.transport_mode,
            distance_km=route.distance_km,
            estimated_time=route.estimated_time,
            estimated_cost=route.estimated_cost,
            route_name=f"Community: {route.route_name}"
        )
        db.session.add(saved)
        db.session.commit()
        
        KarmaService.add_karma(current_user.id, 2, 'Used community route')
        
        return jsonify({'success': True, 'message': 'Route saved to your collection!'})
    else:
        return jsonify({'error': 'Maximum 3 routes saved. Delete one first.'}), 400