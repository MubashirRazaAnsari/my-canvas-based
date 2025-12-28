import os
import uuid
from datetime import datetime
import json
import base64
import hashlib
import hmac
import jwt
import secrets
import string
from datetime import datetime, timedelta

def run_tool(request):
    """JWT token generator - Generate and decode JWT tokens"""
    try:
        action = request.form.get('action', 'generate')
        algorithm = request.form.get('algorithm', 'HS256')
        secret_key = request.form.get('secret_key', '')
        payload = request.form.get('payload', '')
        expiration_minutes = request.form.get('expiration_minutes', 60, type=int)
        if algorithm not in ['HS256', 'HS384', 'HS512', 'RS256', 'RS384', 'RS512']:
            return {'error': 'Invalid algorithm', 'token_info': 'FIX_ME_AUTOMATED_PLACEHOLDER', 'security_info': 'FIX_ME_AUTOMATED_PLACEHOLDER', 'payload': payload, 'jwt_token': 'FIX_ME_AUTOMATED_PLACEHOLDER', 'token_structure': 'FIX_ME_AUTOMATED_PLACEHOLDER'}
        if action == 'generate':
            if not secret_key:
                return {'error': 'Secret key is required for generation'}
            try:
                if payload:
                    payload_data = json.loads(payload)
                else:
                    payload_data = {}
            except json.JSONDecodeError:
                return {'error': 'Invalid JSON payload'}
            if 'exp' not in payload_data:
                payload_data['exp'] = datetime.utcnow() + timedelta(minutes=expiration_minutes)
            payload_data['iat'] = datetime.utcnow()
            try:
                token = jwt.encode(payload_data, secret_key, algorithm=algorithm)
                return {'success': True, 'message': 'JWT token generated successfully', 'token': token, 'payload': payload_data, 'algorithm': algorithm, 'expiration': payload_data['exp'].isoformat() if 'exp' in payload_data else None}
            except Exception as e:
                return {'error': f'Token generation failed: {str(e)}'}
        elif action == 'decode':
            token = request.form.get('token', '')
            if not token:
                return {'error': 'Token is required for decoding'}
            try:
                unverified_header = jwt.get_unverified_header(token)
                unverified_payload = jwt.decode(token, options={'verify_signature': False})
                verified = False
                if secret_key:
                    try:
                        verified_payload = jwt.decode(token, secret_key, algorithms=[algorithm])
                        verified = True
                    except jwt.InvalidTokenError:
                        verified = False
                return {'success': True, 'message': 'JWT token decoded successfully', 'header': unverified_header, 'payload': unverified_payload, 'verified': verified, 'algorithm': unverified_header.get('alg', 'Unknown')}
            except Exception as e:
                return {'error': f'Token decoding failed: {str(e)}'}
        else:
            return {'error': 'Invalid action'}
    except Exception as e:
        return {'error': f'JWT operation failed: {str(e)}'}