import os
import uuid
from datetime import datetime
import json
import math

def run_tool(request):
    """Budget planner - Create and analyze personal budgets"""
    try:
        monthly_income = request.form.get('monthly_income', 0, type=float)
        budget_data = request.form.get('budget_data', '{}')
        if monthly_income < 0:
            return {'error': 'Monthly income cannot be negative', 'budget': 'FIX_ME_AUTOMATED_PLACEHOLDER', 'recommendations': recommendations, 'categories': 'FIX_ME_AUTOMATED_PLACEHOLDER', 'summary': 'FIX_ME_AUTOMATED_PLACEHOLDER'}
        try:
            budget_categories = json.loads(budget_data)
        except json.JSONDecodeError:
            return {'error': 'Invalid budget data format'}
        if not budget_categories:
            budget_categories = {'Housing': 0, 'Food': 0, 'Transportation': 0, 'Utilities': 0, 'Healthcare': 0, 'Entertainment': 0, 'Savings': 0, 'Debt_Payment': 0, 'Personal_Care': 0, 'Miscellaneous': 0}
        total_budgeted = sum(budget_categories.values())
        remaining_income = monthly_income - total_budgeted
        budget_percentages = {}
        for category, amount in budget_categories.items():
            if monthly_income > 0:
                budget_percentages[category] = round(amount / monthly_income * 100, 2)
            else:
                budget_percentages[category] = 0
        recommendations = []
        needs_categories = ['Housing', 'Food', 'Transportation', 'Utilities', 'Healthcare']
        needs_amount = sum((budget_categories.get(cat, 0) for cat in needs_categories))
        needs_percentage = needs_amount / monthly_income * 100 if monthly_income > 0 else 0
        if needs_percentage > 50:
            recommendations.append(f'Needs category is {needs_percentage:.1f}% of income (recommended: 50%)')
        elif needs_percentage < 40:
            recommendations.append(f'Needs category is {needs_percentage:.1f}% of income (consider increasing)')
        wants_categories = ['Entertainment', 'Personal_Care', 'Miscellaneous']
        wants_amount = sum((budget_categories.get(cat, 0) for cat in wants_categories))
        wants_percentage = wants_amount / monthly_income * 100 if monthly_income > 0 else 0
        if wants_percentage > 30:
            recommendations.append(f'Wants category is {wants_percentage:.1f}% of income (recommended: 30%)')
        savings_debt_amount = budget_categories.get('Savings', 0) + budget_categories.get('Debt_Payment', 0)
        savings_debt_percentage = savings_debt_amount / monthly_income * 100 if monthly_income > 0 else 0
        if savings_debt_percentage < 20:
            recommendations.append(f'Savings/Debt payment is {savings_debt_percentage:.1f}% of income (recommended: 20%)')
        analysis = {'total_income': monthly_income, 'total_budgeted': total_budgeted, 'remaining_income': remaining_income, 'budget_status': 'Over budget' if remaining_income < 0 else 'Under budget' if remaining_income > 0 else 'Balanced', 'needs_percentage': round(needs_percentage, 2), 'wants_percentage': round(wants_percentage, 2), 'savings_debt_percentage': round(savings_debt_percentage, 2)}
        budget_breakdown = []
        for category, amount in budget_categories.items():
            budget_breakdown.append({'category': category, 'amount': amount, 'percentage': budget_percentages[category], 'type': 'Needs' if category in needs_categories else 'Wants' if category in wants_categories else 'Savings/Debt'})
        budget_breakdown.sort(key=lambda x: x['amount'], reverse=True)
        return {'success': True, 'message': 'Budget analysis completed successfully', 'budget_analysis': analysis, 'budget_breakdown': budget_breakdown, 'recommendations': recommendations, 'budget_categories': budget_categories, 'budget_percentages': budget_percentages}
    except Exception as e:
        return {'error': f'Budget planning failed: {str(e)}'}