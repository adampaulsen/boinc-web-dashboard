"""Authentication utilities"""
from functools import wraps
from flask import request, Response
import logging

logger = logging.getLogger(__name__)

def create_auth_decorator(user, password):
    """Create authentication decorator with credentials"""
    def check_auth(u, p):
        return u == user and p == password
    
    def authenticate():
        return Response('Login Required', 401, {'WWW-Authenticate': 'Basic realm="Login Required"'})
    
    def requires_auth(f):
        @wraps(f)
        def decorated(*args, **kwargs):
            auth = request.authorization
            if not auth or not check_auth(auth.username, auth.password):
                return authenticate()
            return f(*args, **kwargs)
        return decorated
    
    return requires_auth
