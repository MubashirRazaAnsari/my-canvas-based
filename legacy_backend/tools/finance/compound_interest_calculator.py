import os
import uuid
from datetime import datetime
import json
import math

def run_tool(request):
    """Compound interest calculator - Calculate investment growth over time"""
    try:
        principal = request.form.get('principal', 0, type=float)
        annual_rate = request.form.get('annual_rate', 0, type=float)
        years = request.form.get('years', 0, type=int)
        compound_frequency = request.form.get('compound_frequency', 'monthly')
        monthly_contribution = request.form.get('monthly_contribution', 0, type=float)
        if principal < 0:
            return {'error': 'Principal amount cannot be negative', 'calculation': 'FIX_ME_AUTOMATED_PLACEHOLDER', 'breakdown': 'FIX_ME_AUTOMATED_PLACEHOLDER'}
        if annual_rate < 0:
            return {'error': 'Annual interest rate cannot be negative'}
        if years <= 0:
            return {'error': 'Investment period must be greater than 0'}
        if monthly_contribution < 0:
            return {'error': 'Monthly contribution cannot be negative'}
        if compound_frequency not in ['daily', 'monthly', 'quarterly', 'yearly']:
            return {'error': 'Invalid compound frequency'}
        if compound_frequency == 'daily':
            periods_per_year = 365
        elif compound_frequency == 'monthly':
            periods_per_year = 12
        elif compound_frequency == 'quarterly':
            periods_per_year = 4
        else:
            periods_per_year = 1
        periodic_rate = annual_rate / 100 / periods_per_year
        total_periods = years * periods_per_year
        if periodic_rate == 0:
            final_amount = principal + monthly_contribution * 12 * years
        else:
            final_amount = principal * (1 + periodic_rate) ** total_periods
            if monthly_contribution > 0:
                monthly_rate = annual_rate / 100 / 12
                if monthly_rate == 0:
                    contribution_future_value = monthly_contribution * 12 * years
                else:
                    contribution_future_value = monthly_contribution * (((1 + monthly_rate) ** (12 * years) - 1) / monthly_rate)
                final_amount += contribution_future_value
        total_contributions = principal + monthly_contribution * 12 * years
        total_interest = final_amount - total_contributions
        yearly_breakdown = []
        current_amount = principal
        for year in range(1, years + 1):
            yearly_contributions = monthly_contribution * 12
            if periodic_rate == 0:
                yearly_growth = 0
            else:
                yearly_growth = current_amount * ((1 + periodic_rate) ** periods_per_year - 1)
            if monthly_contribution > 0 and periodic_rate > 0:
                monthly_rate = annual_rate / 100 / 12
                if monthly_rate > 0:
                    contribution_growth = monthly_contribution * (((1 + monthly_rate) ** 12 - 1) / monthly_rate) - yearly_contributions
                else:
                    contribution_growth = 0
            else:
                contribution_growth = 0
            current_amount += yearly_contributions + yearly_growth + contribution_growth
            yearly_breakdown.append({'year': year, 'beginning_balance': round(current_amount - yearly_contributions - yearly_growth - contribution_growth, 2), 'contributions': round(yearly_contributions, 2), 'interest_earned': round(yearly_growth + contribution_growth, 2), 'ending_balance': round(current_amount, 2)})
        return {'success': True, 'message': f'Compound interest calculation completed for {years} years', 'investment_summary': {'initial_principal': principal, 'monthly_contribution': monthly_contribution, 'annual_rate': f'{annual_rate}%', 'compound_frequency': compound_frequency, 'investment_period': f'{years} years', 'final_amount': round(final_amount, 2), 'total_contributions': round(total_contributions, 2), 'total_interest_earned': round(total_interest, 2), 'return_percentage': round(total_interest / total_contributions * 100, 2) if total_contributions > 0 else 0}, 'yearly_breakdown': yearly_breakdown[:10], 'full_breakdown_available': len(yearly_breakdown) > 10}
    except Exception as e:
        return {'error': f'Compound interest calculation failed: {str(e)}'}