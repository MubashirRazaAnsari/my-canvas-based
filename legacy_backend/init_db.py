"""
Initialize database with default subscription plans
Run this script once to set up the database
"""
from app import app
from models import db, SubscriptionPlan

def init_plans():
    """Initialize default subscription plans"""
    with app.app_context():
        # Check if plans already exist
        if SubscriptionPlan.query.count() > 0:
            print("Plans already exist. Skipping initialization.")
            return
        
        plans = [
            {
                'name': 'Free',
                'slug': 'free',
                'description': 'Perfect for individuals getting started',
                'price_monthly': 0.00,
                'price_yearly': 0.00,
                'features': [
                    '10 API calls per month',
                    '5MB max file size',
                    'Basic tools access',
                    'Community support'
                ],
                'max_api_calls': 10,
                'max_file_size': 5,
                'max_users': 1
            },
            {
                'name': 'Starter',
                'slug': 'starter',
                'description': 'Great for small teams and freelancers',
                'price_monthly': 29.00,
                'price_yearly': 290.00,
                'features': [
                    '1,000 API calls per month',
                    '50MB max file size',
                    'All tools access',
                    'Priority support',
                    'Usage analytics',
                    'Email support'
                ],
                'max_api_calls': 1000,
                'max_file_size': 50,
                'max_users': 3
            },
            {
                'name': 'Professional',
                'slug': 'professional',
                'description': 'For growing businesses and teams',
                'price_monthly': 99.00,
                'price_yearly': 990.00,
                'features': [
                    '10,000 API calls per month',
                    '200MB max file size',
                    'All tools access',
                    'Priority support',
                    'Advanced analytics',
                    'API access',
                    'Custom integrations',
                    'Phone & email support',
                    'Up to 10 team members'
                ],
                'max_api_calls': 10000,
                'max_file_size': 200,
                'max_users': 10
            },
            {
                'name': 'Enterprise',
                'slug': 'enterprise',
                'description': 'For large organizations with custom needs',
                'price_monthly': 299.00,
                'price_yearly': 2990.00,
                'features': [
                    'Unlimited API calls',
                    '500MB max file size',
                    'All tools access',
                    '24/7 dedicated support',
                    'Advanced analytics & reporting',
                    'Full API access',
                    'Custom integrations',
                    'SLA guarantee',
                    'Unlimited team members',
                    'Custom training',
                    'Dedicated account manager'
                ],
                'max_api_calls': 999999,
                'max_file_size': 500,
                'max_users': 999999
            }
        ]
        
        for plan_data in plans:
            plan = SubscriptionPlan(**plan_data)
            db.session.add(plan)
        
        db.session.commit()
        print(f"Successfully initialized {len(plans)} subscription plans!")

if __name__ == '__main__':
    init_plans()








