import math
import random

class RoutePlanner:
    @staticmethod
    def calculate_distance(lat1, lon1, lat2, lon2):
        """Calculate distance between two points using Haversine formula"""
        R = 6371  # Earth's radius in km
        
        lat1, lon1, lat2, lon2 = map(math.radians, [lat1, lon1, lat2, lon2])
        dlat = lat2 - lat1
        dlon = lon2 - lon1
        
        a = math.sin(dlat/2)**2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon/2)**2
        c = 2 * math.asin(math.sqrt(a))
        
        return round(R * c, 2)
    
    @staticmethod
    def estimate_travel_time(distance_km, transport_mode, congestion_level='medium'):
        """Estimate travel time based on distance, mode, and congestion"""
        speeds = {
            'bus': 25,      # km/h average
            'cng': 20,
            'rickshaw': 12,
            'mrt': 40
        }
        
        congestion_factors = {
            'low': 1.0,
            'medium': 1.3,
            'high': 1.8,
            'gridlock': 2.5
        }
        
        base_speed = speeds.get(transport_mode, 20)
        speed = base_speed / congestion_factors.get(congestion_level, 1.3)
        
        time_hours = distance_km / speed if speed > 0 else 1
        time_minutes = int(time_hours * 60)
        
        return time_minutes
    
    @staticmethod
    def estimate_cost(distance_km, transport_mode):
        """Estimate cost for different transport modes in BDT"""
        cost_rates = {
            'bus': 2.5,      # BDT per km
            'cng': 12,
            'rickshaw': 8,
            'mrt': 3.5
        }
        
        base_fares = {
            'bus': 15,
            'cng': 40,
            'rickshaw': 30,
            'mrt': 20
        }
        
        rate = cost_rates.get(transport_mode, 5)
        base = base_fares.get(transport_mode, 20)
        
        total = base + (distance_km * rate)
        return round(total)