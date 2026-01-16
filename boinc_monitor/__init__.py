"""Flask application factory with all enhancements"""
from flask import Flask
from flask_caching import Cache
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
from flask_socketio import SocketIO
import logging
import os

__version__ = "1.0.0"

# Initialize extensions (will be configured in create_app)
cache = Cache()
limiter = Limiter(key_func=get_remote_address)
socketio = SocketIO(cors_allowed_origins="*")

def create_app():
    """Create and configure Flask application"""
    app = Flask(__name__)
    
    # Configure logging
    from .utils.logging import setup_logging
    setup_logging()
    logger = logging.getLogger(__name__)
    app.logger = logger
    
    # Load configuration
    from .utils.config import get_config
    config = get_config()
    app.config['ADMIN_USER'] = config.get('ADMIN_USER', 'admin')
    app.config['ADMIN_PASS'] = config.get('ADMIN_PASS', 'CHANGE_ME')
    
    # Configure caching
    app.config['CACHE_TYPE'] = 'SimpleCache'
    app.config['CACHE_DEFAULT_TIMEOUT'] = 300
    cache.init_app(app)
    
    # Configure rate limiting
    limiter.init_app(app)
    
    # Configure SocketIO
    socketio.init_app(app, async_mode='threading')
    
    # Ensure database indexes
    from .utils.database import ensure_indexes
    ensure_indexes()
    
    # Register routes
    from .routes import register_routes
    register_routes(app, cache, limiter, socketio)
    
    # Register WebSocket handlers
    from .websocket import register_websocket_handlers
    register_websocket_handlers(socketio, cache, app)
    
    logger.info("BOINC Monitor web application initialized")
    return app

def create_socketio_app():
    """Create app with SocketIO for production"""
    app = create_app()
    return app, socketio
