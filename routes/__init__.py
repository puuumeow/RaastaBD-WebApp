from routes.auth import auth_bp
from routes.main import main_bp
from routes.reports import reports_bp
from routes.routes_planner import routes_bp
from routes.community import community_bp
from routes.admin import admin_bp

__all__ = ['auth_bp', 'main_bp', 'reports_bp', 'routes_bp', 'community_bp', 'admin_bp']