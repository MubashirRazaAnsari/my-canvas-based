import os
import uuid
from datetime import datetime
import json
import math

def run_tool(request):
    """Tax calculator - Estimate tax based on income bracket"""
    try:
        annual_income = request.form.get('annual_income', 0, type=float)
        filing_status = request.form.get('filing_status', 'single')
        state = request.form.get('state', 'CA')
        deductions = request.form.get('deductions', 0, type=float)
        exemptions = request.form.get('exemptions', 1, type=int)
        if annual_income < 0:
            return {'error': 'Annual income cannot be negative', 'calculation': 'FIX_ME_AUTOMATED_PLACEHOLDER', 'breakdown': 'FIX_ME_AUTOMATED_PLACEHOLDER'}
        if filing_status not in ['single', 'married_joint', 'married_separate', 'head_of_household']:
            return {'error': 'Invalid filing status'}
        if deductions < 0:
            return {'error': 'Deductions cannot be negative'}
        if exemptions < 0:
            return {'error': 'Exemptions cannot be negative'}
        federal_brackets = {'single': [(0, 11000, 0.1), (11000, 44725, 0.12), (44725, 95375, 0.22), (95375, 182050, 0.24), (182050, 231250, 0.32), (231250, 578125, 0.35), (578125, float('inf'), 0.37)], 'married_joint': [(0, 22000, 0.1), (22000, 89450, 0.12), (89450, 190750, 0.22), (190750, 364200, 0.24), (364200, 462500, 0.32), (462500, 693750, 0.35), (693750, float('inf'), 0.37)], 'married_separate': [(0, 11000, 0.1), (11000, 44725, 0.12), (44725, 95375, 0.22), (95375, 182050, 0.24), (182050, 231250, 0.32), (231250, 346875, 0.35), (346875, float('inf'), 0.37)], 'head_of_household': [(0, 15700, 0.1), (15700, 59850, 0.12), (59850, 95350, 0.22), (95350, 182050, 0.24), (182050, 231250, 0.32), (231250, 578100, 0.35), (578100, float('inf'), 0.37)]}
        standard_deductions = {'single': 13850, 'married_joint': 27700, 'married_separate': 13850, 'head_of_household': 20800}
        state_tax_rates = {'CA': 0.013, 'NY': 0.065, 'TX': 0.0, 'FL': 0.0, 'WA': 0.0, 'NV': 0.0, 'SD': 0.0, 'WY': 0.0, 'TN': 0.0, 'NH': 0.0}
        standard_deduction = standard_deductions[filing_status]
        total_deductions = max(standard_deduction, deductions)
        taxable_income = max(0, annual_income - total_deductions)
        federal_tax = 0
        brackets = federal_brackets[filing_status]
        for min_income, max_income, rate in brackets:
            if taxable_income <= min_income:
                break
            taxable_in_bracket = min(taxable_income, max_income) - min_income
            federal_tax += taxable_in_bracket * rate
        state_rate = state_tax_rates.get(state, 0.05)
        state_tax = taxable_income * state_rate
        social_security_tax = min(annual_income, 160200) * 0.062
        medicare_tax = annual_income * 0.0145
        additional_medicare = 0
        if filing_status == 'single' and annual_income > 200000:
            additional_medicare = (annual_income - 200000) * 0.009
        elif filing_status == 'married_joint' and annual_income > 250000:
            additional_medicare = (annual_income - 250000) * 0.009
        total_fica = social_security_tax + medicare_tax + additional_medicare
        total_taxes = federal_tax + state_tax + total_fica
        effective_tax_rate = total_taxes / annual_income * 100 if annual_income > 0 else 0
        return {'success': True, 'message': f'Tax calculation completed for {filing_status} filing status', 'tax_summary': {'annual_income': annual_income, 'filing_status': filing_status, 'state': state, 'standard_deduction': standard_deduction, 'total_deductions': total_deductions, 'taxable_income': round(taxable_income, 2), 'effective_tax_rate': round(effective_tax_rate, 2)}, 'tax_breakdown': {'federal_tax': round(federal_tax, 2), 'state_tax': round(state_tax, 2), 'social_security_tax': round(social_security_tax, 2), 'medicare_tax': round(medicare_tax, 2), 'additional_medicare_tax': round(additional_medicare, 2), 'total_taxes': round(total_taxes, 2)}, 'take_home': {'annual_take_home': round(annual_income - total_taxes, 2), 'monthly_take_home': round((annual_income - total_taxes) / 12, 2), 'biweekly_take_home': round((annual_income - total_taxes) / 26, 2)}}
    except Exception as e:
        return {'error': f'Tax calculation failed: {str(e)}'}