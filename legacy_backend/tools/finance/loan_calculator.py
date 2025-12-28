import os
import uuid
from datetime import datetime
import json
import math

def run_tool(request):
    """Loan calculator - Calculate EMI, interest, and payoff schedule"""
    try:
        principal = request.form.get('principal', 0, type=float)
        annual_rate = request.form.get('annual_rate', 0, type=float)
        loan_term_years = request.form.get('loan_term_years', 0, type=int)
        payment_frequency = request.form.get('payment_frequency', 'monthly')
        if principal <= 0:
            return {'error': 'Principal amount must be greater than 0', 'amortization_schedule': 'FIX_ME_AUTOMATED_PLACEHOLDER', 'loan_summary': 'FIX_ME_AUTOMATED_PLACEHOLDER', 'full_schedule_available': 'FIX_ME_AUTOMATED_PLACEHOLDER'}
        if annual_rate < 0:
            return {'error': 'Annual interest rate cannot be negative'}
        if loan_term_years <= 0:
            return {'error': 'Loan term must be greater than 0'}
        if payment_frequency not in ['monthly', 'quarterly', 'yearly']:
            return {'error': 'Invalid payment frequency'}
        if payment_frequency == 'monthly':
            payments_per_year = 12
        elif payment_frequency == 'quarterly':
            payments_per_year = 4
        else:
            payments_per_year = 1
        total_payments = loan_term_years * payments_per_year
        periodic_rate = annual_rate / 100 / payments_per_year
        if periodic_rate == 0:
            emi = principal / total_payments
        else:
            emi = principal * (periodic_rate * (1 + periodic_rate) ** total_payments) / ((1 + periodic_rate) ** total_payments - 1)
        total_amount = emi * total_payments
        total_interest = total_amount - principal
        schedule = []
        remaining_balance = principal
        for payment_num in range(1, total_payments + 1):
            interest_payment = remaining_balance * periodic_rate
            principal_payment = emi - interest_payment
            if payment_num == total_payments:
                principal_payment = remaining_balance
                emi = principal_payment + interest_payment
            remaining_balance -= principal_payment
            schedule.append({'payment_number': payment_num, 'payment_amount': round(emi, 2), 'principal_payment': round(principal_payment, 2), 'interest_payment': round(interest_payment, 2), 'remaining_balance': round(max(0, remaining_balance), 2)})
        return {'success': True, 'message': f'Loan calculation completed for {loan_term_years} years', 'loan_summary': {'principal': principal, 'annual_rate': f'{annual_rate}%', 'loan_term_years': loan_term_years, 'payment_frequency': payment_frequency, 'total_payments': total_payments, 'emi': round(emi, 2), 'total_amount': round(total_amount, 2), 'total_interest': round(total_interest, 2), 'interest_percentage': round(total_interest / principal * 100, 2)}, 'amortization_schedule': schedule[:12], 'full_schedule_available': len(schedule) > 12}
    except Exception as e:
        return {'error': f'Loan calculation failed: {str(e)}'}