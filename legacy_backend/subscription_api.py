from flask import Blueprint, request, jsonify
from models import db, User, SubscriptionPlan, Subscription, UsageLog
from auth import token_required, subscription_required
from datetime import datetime, timedelta
import logging

logger = logging.getLogger(__name__)

subscription_bp = Blueprint('subscription', __name__, url_prefix='/api/subscription')

@subscription_bp.route('/plans', methods=['GET'])
def get_plans():
    """Get all available subscription plans"""
    try:
        plans = SubscriptionPlan.query.filter_by(is_active=True).all()
        return jsonify({
            'success': True,
            'plans': [plan.to_dict() for plan in plans]
        })
    except Exception as e:
        logger.error(f"Error fetching plans: {str(e)}")
        return jsonify({'error': str(e)}), 500

@subscription_bp.route('/plans/<slug>', methods=['GET'])
def get_plan(slug):
    """Get a specific subscription plan"""
    try:
        plan = SubscriptionPlan.query.filter_by(slug=slug, is_active=True).first()
        if not plan:
            return jsonify({'error': 'Plan not found'}), 404
        return jsonify({
            'success': True,
            'plan': plan.to_dict()
        })
    except Exception as e:
        logger.error(f"Error fetching plan: {str(e)}")
        return jsonify({'error': str(e)}), 500

@subscription_bp.route('/current', methods=['GET'])
@token_required
def get_current_subscription():
    """Get current user's subscription"""
    try:
        user = request.current_user
        if not user.subscription:
            return jsonify({
                'success': True,
                'subscription': None,
                'message': 'No active subscription'
            })
        
        return jsonify({
            'success': True,
            'subscription': user.subscription.to_dict()
        })
    except Exception as e:
        logger.error(f"Error fetching subscription: {str(e)}")
        return jsonify({'error': str(e)}), 500

@subscription_bp.route('/subscribe', methods=['POST'])
@token_required
def subscribe():
    """Subscribe to a plan"""
    try:
        user = request.current_user
        data = request.get_json()
        
        plan_id = data.get('plan_id')
        billing_cycle = data.get('billing_cycle', 'monthly')
        
        if not plan_id:
            return jsonify({'error': 'Plan ID is required'}), 400
        
        plan = SubscriptionPlan.query.get(plan_id)
        if not plan or not plan.is_active:
            return jsonify({'error': 'Invalid plan'}), 400
        
        # Cancel existing subscription if any
        if user.subscription:
            user.subscription.status = 'cancelled'
            user.subscription.cancelled_at = datetime.utcnow()
        
        # Calculate period end
        if billing_cycle == 'yearly':
            period_end = datetime.utcnow() + timedelta(days=365)
        else:
            period_end = datetime.utcnow() + timedelta(days=30)
        
        # Create new subscription
        subscription = Subscription(
            user_id=user.id,
            plan_id=plan_id,
            billing_cycle=billing_cycle,
            status='active',
            current_period_start=datetime.utcnow(),
            current_period_end=period_end,
            trial_end=datetime.utcnow() + timedelta(days=14) if not user.subscription else None
        )
        
        db.session.add(subscription)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Subscription activated successfully',
            'subscription': subscription.to_dict()
        })
    except Exception as e:
        db.session.rollback()
        logger.error(f"Error subscribing: {str(e)}")
        return jsonify({'error': str(e)}), 500

@subscription_bp.route('/cancel', methods=['POST'])
@token_required
def cancel_subscription():
    """Cancel current subscription"""
    try:
        user = request.current_user
        
        if not user.subscription:
            return jsonify({'error': 'No active subscription'}), 400
        
        user.subscription.status = 'cancelled'
        user.subscription.cancelled_at = datetime.utcnow()
        
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Subscription cancelled successfully',
            'subscription': user.subscription.to_dict()
        })
    except Exception as e:
        db.session.rollback()
        logger.error(f"Error cancelling subscription: {str(e)}")
        return jsonify({'error': str(e)}), 500

@subscription_bp.route('/usage', methods=['GET'])
@token_required
def get_usage():
    """Get usage statistics for current period"""
    try:
        user = request.current_user
        
        if not user.subscription:
            return jsonify({
                'success': True,
                'usage': {
                    'api_calls': 0,
                    'api_calls_limit': 0,
                    'file_size_used': 0,
                    'file_size_limit': 0
                }
            })
        
        # Get current period start
        period_start = user.subscription.current_period_start
        
        # Count API calls in current period
        api_calls = UsageLog.query.filter(
            UsageLog.user_id == user.id,
            UsageLog.created_at >= period_start,
            UsageLog.status == 'success'
        ).count()
        
        # Calculate file size used
        usage_logs = UsageLog.query.filter(
            UsageLog.user_id == user.id,
            UsageLog.created_at >= period_start,
            UsageLog.status == 'success'
        ).all()
        
        file_size_used = sum(log.file_size or 0 for log in usage_logs) / (1024 * 1024)  # Convert to MB
        
        return jsonify({
            'success': True,
            'usage': {
                'api_calls': api_calls,
                'api_calls_limit': user.subscription.plan.max_api_calls,
                'file_size_used': round(file_size_used, 2),
                'file_size_limit': user.subscription.plan.max_file_size,
                'usage_percentage': round((api_calls / user.subscription.plan.max_api_calls) * 100, 2) if user.subscription.plan.max_api_calls > 0 else 0
            }
        })
    except Exception as e:
        logger.error(f"Error fetching usage: {str(e)}")
        return jsonify({'error': str(e)}), 500

@subscription_bp.route('/history', methods=['GET'])
@token_required
def get_usage_history():
    """Get usage history"""
    try:
        user = request.current_user
        limit = request.args.get('limit', 50, type=int)
        
        logs = UsageLog.query.filter_by(user_id=user.id)\
            .order_by(UsageLog.created_at.desc())\
            .limit(limit)\
            .all()
        
        return jsonify({
            'success': True,
            'history': [log.to_dict() for log in logs],
            'total': len(logs)
        })
    except Exception as e:
        logger.error(f"Error fetching usage history: {str(e)}")
        return jsonify({'error': str(e)}), 500








