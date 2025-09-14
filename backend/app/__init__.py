# Initialize Flask application
from flask import Flask
from flask_cors import CORS
from app.core.config import settings

def create_app():
    app = Flask(__name__)
    
    # Configure CORS
    CORS(app)
    
    # Import and register API routes
    from app.api.api_v1.api import api_router
    app.register_blueprint(api_router, url_prefix=settings.API_V1_STR)
    
    return app