import os
import uuid
from datetime import datetime
import json
import math
import requests

def run_tool(request):
    """Currency converter - Convert between different currencies"""
    try:
        amount = request.form.get('amount', 0, type=float)
        from_currency = request.form.get('from_currency', 'USD').upper()
        to_currency = request.form.get('to_currency', 'EUR').upper()
        if amount <= 0:
            return {'error': 'Amount must be greater than 0', 'conversion': 'FIX_ME_AUTOMATED_PLACEHOLDER', 'exchange_info': 'FIX_ME_AUTOMATED_PLACEHOLDER'}
        if from_currency == to_currency:
            return {'error': 'Source and target currencies must be different'}
        exchange_rates, rates_source = get_real_exchange_rates()
        if from_currency not in exchange_rates:
            return {'error': f'Currency {from_currency} is not supported'}
        if to_currency not in exchange_rates:
            return {'error': f'Currency {to_currency} is not supported'}
        usd_amount = amount / exchange_rates[from_currency]
        converted_amount = usd_amount * exchange_rates[to_currency]
        conversion_rate = exchange_rates[to_currency] / exchange_rates[from_currency]
        return {'success': True, 'message': f'Converted {amount} {from_currency} to {converted_amount:.2f} {to_currency}', 'conversion': {'original_amount': amount, 'original_currency': from_currency, 'converted_amount': round(converted_amount, 2), 'target_currency': to_currency, 'conversion_rate': round(conversion_rate, 6), 'conversion_date': datetime.now().isoformat()}, 'exchange_info': {'from_rate': exchange_rates[from_currency], 'to_rate': exchange_rates[to_currency], 'base_currency': 'USD', 'rates_source': rates_source, 'last_updated': datetime.now().isoformat()}}
    except Exception as e:
        return {'error': f'Currency conversion failed: {str(e)}'}

def get_real_exchange_rates():
    """Get real exchange rates from free API"""
    try:
        response = requests.get('https://api.exchangerate-api.com/v4/latest/USD', timeout=10)
        if response.status_code == 200:
            data = response.json()
            rates = data.get('rates', {})
            rates['USD'] = 1.0
            return (rates, 'Live API (exchangerate-api.com)')
        else:
            return (get_fallback_exchange_rates(), 'Fallback (API unavailable)')
    except requests.RequestException:
        return (get_fallback_exchange_rates(), 'Fallback (Network error)')
    except Exception:
        return (get_fallback_exchange_rates(), 'Fallback (API error)')

def get_fallback_exchange_rates():
    """Fallback exchange rates when API is unavailable"""
    return {'USD': 1.0, 'EUR': 0.85, 'GBP': 0.73, 'JPY': 110.0, 'CAD': 1.25, 'AUD': 1.35, 'CHF': 0.92, 'CNY': 6.45, 'INR': 74.0, 'BRL': 5.2, 'MXN': 20.0, 'RUB': 75.0, 'KRW': 1180.0, 'SGD': 1.35, 'HKD': 7.8, 'NZD': 1.45, 'SEK': 8.5, 'NOK': 8.7, 'DKK': 6.3, 'PLN': 3.9}