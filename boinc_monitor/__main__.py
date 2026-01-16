#!/usr/bin/env python3
"""Main entry point for BOINC Monitor web service"""
import sys
import argparse
from . import create_app, socketio, __version__

def main():
    """Main entry point with command-line argument support"""
    parser = argparse.ArgumentParser(description='BOINC Web Dashboard')
    parser.add_argument('--host', default='0.0.0.0', help='Host to bind to (default: 0.0.0.0)')
    parser.add_argument('--port', type=int, default=5000, help='Port to bind to (default: 5000)')
    parser.add_argument('--debug', action='store_true', help='Enable debug mode')
    parser.add_argument('--version', action='version', version=f'%(prog)s {__version__}')
    args = parser.parse_args()
    
    app = create_app()
    
    # Use allow_unsafe_werkzeug for compatibility
    # For production, consider using gunicorn with gevent
    socketio.run(
        app,
        host=args.host,
        port=args.port,
        debug=args.debug,
        allow_unsafe_werkzeug=True
    )

if __name__ == '__main__':
    main()
