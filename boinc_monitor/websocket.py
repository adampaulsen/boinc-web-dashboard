"""WebSocket handlers for real-time updates"""
import logging
import threading
import time

logger = logging.getLogger(__name__)

def register_websocket_handlers(socketio, cache, app=None):
    """Register WebSocket event handlers"""
    
    @socketio.on('connect')
    def handle_connect():
        """Handle client connection"""
        logger.info('Client connected via WebSocket')
        return True
    
    @socketio.on('disconnect')
    def handle_disconnect():
        """Handle client disconnection"""
        logger.info('Client disconnected from WebSocket')
    
    @socketio.on('subscribe_metrics')
    def handle_subscribe():
        """Handle metric subscription"""
        logger.info('Client subscribed to metrics')
        return {'status': 'subscribed'}
    
    def broadcast_updates():
        """Background thread to broadcast metric updates"""
        from .api.data import get_data
        
        # Wait for app to be fully initialized
        time.sleep(2)
        
        while True:
            try:
                time.sleep(5)  # Update every 5 seconds
                # Get fresh data (bypass cache for WebSocket)
                # Use app context if available
                if app:
                    try:
                        with app.app_context():
                            data_response = get_data(cache=None)
                            if hasattr(data_response, 'get_json'):
                                data = data_response.get_json()
                                socketio.emit('metrics_update', data)
                    except Exception as e:
                        logger.debug(f"WebSocket update skipped (app context): {e}")
                        pass
                else:
                    # No app available, skip updates (non-critical)
                    logger.debug("No app context for WebSocket, skipping updates")
                    pass
            except Exception as e:
                logger.debug(f"WebSocket broadcast error (non-critical): {e}")
                time.sleep(10)  # Wait longer on error
    
    # Start background thread for updates
    update_thread = threading.Thread(target=broadcast_updates, daemon=True)
    update_thread.start()
    logger.info("WebSocket update thread started")
