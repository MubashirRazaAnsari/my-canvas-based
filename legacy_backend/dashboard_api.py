from flask import Blueprint, request, jsonify
from models import db, User, UsageLog, Subscription
from auth import token_required
from datetime import datetime, timedelta
from sqlalchemy import func
import logging

logger = logging.getLogger(__name__)

dashboard_bp = Blueprint('dashboard', __name__, url_prefix='/api/dashboard')

@dashboard_bp.route('/stats', methods=['GET'])
@token_required
def get_stats():
    """Get dashboard statistics"""
    try:
        user = request.current_user
        
        # Time ranges
        today = datetime.utcnow().date()
        week_ago = today - timedelta(days=7)
        month_ago = today - timedelta(days=30)
        
        # Total tools used
        total_tools = UsageLog.query.filter_by(user_id=user.id, status='success').count()
        
        # Tools used today
        tools_today = UsageLog.query.filter(
            UsageLog.user_id == user.id,
            UsageLog.status == 'success',
            func.date(UsageLog.created_at) == today
        ).count()
        
        # Tools used this week
        tools_week = UsageLog.query.filter(
            UsageLog.user_id == user.id,
            UsageLog.status == 'success',
            UsageLog.created_at >= week_ago
        ).count()
        
        # Tools used this month
        tools_month = UsageLog.query.filter(
            UsageLog.user_id == user.id,
            UsageLog.status == 'success',
            UsageLog.created_at >= month_ago
        ).count()
        
        # Most used tools
        most_used = db.session.query(
            UsageLog.tool_name,
            func.count(UsageLog.id).label('count')
        ).filter(
            UsageLog.user_id == user.id,
            UsageLog.status == 'success'
        ).group_by(UsageLog.tool_name)\
         .order_by(func.count(UsageLog.id).desc())\
         .limit(5)\
         .all()
        
        most_used_tools = [{'tool': tool, 'count': count} for tool, count in most_used]
        
        # Tools by category
        tools_by_category = db.session.query(
            UsageLog.tool_category,
            func.count(UsageLog.id).label('count')
        ).filter(
            UsageLog.user_id == user.id,
            UsageLog.status == 'success'
        ).group_by(UsageLog.tool_category)\
         .all()
        
        category_stats = [{'category': cat, 'count': count} for cat, count in tools_by_category]
        
        # Usage over time (last 7 days)
        usage_over_time = []
        for i in range(7):
            date = today - timedelta(days=6-i)
            count = UsageLog.query.filter(
                UsageLog.user_id == user.id,
                UsageLog.status == 'success',
                func.date(UsageLog.created_at) == date
            ).count()
            usage_over_time.append({
                'date': date.isoformat(),
                'count': count
            })
        
        # Subscription info
        subscription_info = None
        if user.subscription:
            subscription_info = {
                'plan_name': user.subscription.plan.name,
                'status': user.subscription.status,
                'days_remaining': user.subscription.days_remaining(),
                'billing_cycle': user.subscription.billing_cycle
            }
        
        return jsonify({
            'success': True,
            'stats': {
                'total_tools': total_tools,
                'tools_today': tools_today,
                'tools_week': tools_week,
                'tools_month': tools_month,
                'most_used_tools': most_used_tools,
                'category_stats': category_stats,
                'usage_over_time': usage_over_time,
                'subscription': subscription_info
            }
        })
    except Exception as e:
        logger.error(f"Error fetching dashboard stats: {str(e)}")
        return jsonify({'error': str(e)}), 500

@dashboard_bp.route('/recent-activity', methods=['GET'])
@token_required
def get_recent_activity():
    """Get recent activity"""
    try:
        user = request.current_user
        limit = request.args.get('limit', 10, type=int)
        
        activities = UsageLog.query.filter_by(user_id=user.id)\
            .order_by(UsageLog.created_at.desc())\
            .limit(limit)\
            .all()
        
        return jsonify({
            'success': True,
            'activities': [log.to_dict() for log in activities]
        })
    except Exception as e:
        logger.error(f"Error fetching recent activity: {str(e)}")
        return jsonify({'error': str(e)}), 500








