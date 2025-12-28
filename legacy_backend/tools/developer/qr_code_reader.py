import cv2
import os
import uuid
from datetime import datetime
from PIL import Image
import numpy as np

def run_tool(request):
    """Decode QR codes from uploaded images"""
    try:
        if 'file' not in request.files:
            return {'error': 'No file provided', 'qr_codes': qr_codes, 'statistics': 'FIX_ME_AUTOMATED_PLACEHOLDER'}
        file = request.files['file']
        if file.filename == '':
            return {'error': 'No file selected'}
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        unique_id = str(uuid.uuid4())[:8]
        original_name = os.path.splitext(file.filename)[0]
        file_bytes = np.frombuffer(file.read(), np.uint8)
        image = cv2.imdecode(file_bytes, cv2.IMREAD_COLOR)
        if image is None:
            return {'error': 'Could not read image file'}
        qr_detector = cv2.QRCodeDetector()
        data, bbox, _ = qr_detector.detectAndDecode(image)
        if data:
            qr_codes = []
            if isinstance(data, tuple):
                for i, qr_data in enumerate(data):
                    qr_codes.append({'id': i + 1, 'data': qr_data, 'type': classify_qr_content(qr_data), 'bbox': bbox[i].tolist() if bbox is not None else None})
            else:
                qr_codes.append({'id': 1, 'data': data, 'type': classify_qr_content(data), 'bbox': bbox.tolist() if bbox is not None else None})
            return {'success': True, 'message': f'Found {len(qr_codes)} QR code(s)', 'qr_codes': qr_codes, 'statistics': {'total_qr_codes': len(qr_codes), 'image_size': image.shape[:2], 'image_format': file.filename.split('.')[-1].upper()}}
        else:
            return {'success': False, 'message': 'No QR codes found in the image', 'qr_codes': [], 'statistics': {'total_qr_codes': 0, 'image_size': image.shape[:2], 'image_format': file.filename.split('.')[-1].upper()}}
    except Exception as e:
        return {'error': f'QR code reading failed: {str(e)}'}

def classify_qr_content(data):
    """Classify the type of content in QR code"""
    data_lower = data.lower()
    if data.startswith('http://') or data.startswith('https://'):
        return 'URL'
    elif data.startswith('mailto:'):
        return 'Email'
    elif data.startswith('tel:'):
        return 'Phone'
    elif data.startswith('sms:'):
        return 'SMS'
    elif data.startswith('geo:'):
        return 'Location'
    elif data.startswith('wifi:'):
        return 'WiFi'
    elif data.startswith('BEGIN:VCARD'):
        return 'Contact Card (vCard)'
    elif data.startswith('BEGIN:VEVENT'):
        return 'Calendar Event'
    elif '@' in data and '.' in data.split('@')[1]:
        return 'Email Address'
    elif data.replace('.', '').replace('-', '').replace(' ', '').isdigit() and len(data) >= 10:
        return 'Phone Number'
    elif len(data) > 50:
        return 'Text/Message'
    else:
        return 'Unknown'