from functools import wraps
from flask import request, jsonify
from models import User

def token_required(f):
    """Decorator to require authentication token"""
    @wraps(f)
    def decorated(*args, **kwargs):
        token = None
        
        # Check for token in Authorization header
        if 'Authorization' in request.headers:
            auth_header = request.headers['Authorization']
            try:
                token = auth_header.split(' ')[1]  # Bearer <token>
            except IndexError:
                return jsonify({'error': 'Invalid token format'}), 401
        
        if not token:
            return jsonify({'error': 'Token is missing'}), 401
        
        user = User.verify_token(token)
        if not user:
            return jsonify({'error': 'Invalid or expired token'}), 401
        
        request.current_user = user
        return f(*args, **kwargs)
    
    return decorated

def subscription_required(f):
    """Decorator to require active subscription"""
    @wraps(f)
    @token_required
    def decorated(*args, **kwargs):
        user = request.current_user
        
        if not user.subscription:
            return jsonify({
                'error': 'Subscription required',
                'message': 'Please subscribe to a plan to access this feature'
            }), 403
        
        if not user.subscription.is_active():
            return jsonify({
                'error': 'Subscription expired',
                'message': 'Your subscription has expired. Please renew to continue.'
            }), 403
        
        return f(*args, **kwargs)
    
    return decorated








