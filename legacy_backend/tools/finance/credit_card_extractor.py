import os
import uuid
from datetime import datetime
import re
import json

def run_tool(request):
    """Extract credit card numbers from text"""
    try:
        text_input = request.form.get('text_input', '')
        file = request.files.get('file')
        if not text_input and (not file):
            return {'error': 'Please provide text input or upload a file', 'cards': 'FIX_ME_AUTOMATED_PLACEHOLDER', 'extracted_cards': 'FIX_ME_AUTOMATED_PLACEHOLDER', 'statistics': 'FIX_ME_AUTOMATED_PLACEHOLDER'}
        if file:
            try:
                text_content = file.read().decode('utf-8')
            except UnicodeDecodeError:
                return {'error': 'File contains invalid text encoding. Please ensure the file is UTF-8 encoded.'}
        else:
            text_content = text_input
        patterns = {'Visa': '\\b4[0-9]{12}(?:[0-9]{3})?\\b', 'Mastercard': '\\b5[1-5][0-9]{14}\\b', 'American Express': '\\b3[47][0-9]{13}\\b', 'Discover': '\\b6(?:011|5[0-9]{2})[0-9]{12}\\b', 'Diners Club': '\\b3[0689][0-9]{12}\\b', 'JCB': '\\b(?:2131|1800|35\\d{3})\\d{11}\\b', 'Generic': '\\b[0-9]{13,19}\\b'}
        found_cards = {}
        for card_type, pattern in patterns.items():
            matches = re.findall(pattern, text_content)
            if matches:
                found_cards[card_type] = matches
        all_cards = []
        seen = set()
        for card_type, cards in found_cards.items():
            for card in cards:
                if card not in seen:
                    all_cards.append({'number': card, 'type': card_type, 'masked': card[:4] + '*' * (len(card) - 8) + card[-4:] if len(card) > 8 else card})
                    seen.add(card)
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        unique_id = str(uuid.uuid4())[:8]
        output_filename = f'extracted_cards_{timestamp}_{unique_id}.txt'
        output_path = os.path.join('static', output_filename)
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(f'Credit Card Extractor Results\n')
            f.write(f"Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write(f"Source: {('File' if file else 'Text Input')}\n")
            if file:
                f.write(f'Filename: {file.filename}\n')
            f.write('=' * 50 + '\n\n')
            f.write(f'Total Credit Cards Found: {len(all_cards)}\n\n')
            f.write('All Credit Cards (Masked for Security):\n')
            for i, card in enumerate(all_cards, 1):
                f.write(f"{i:3d}. {card['masked']} ({card['type']})\n")
            f.write('\nBy Card Type:\n')
            for card_type, cards in found_cards.items():
                if cards:
                    f.write(f'\n{card_type} ({len(cards)} cards):\n')
                    for card in cards:
                        masked = card[:4] + '*' * (len(card) - 8) + card[-4:] if len(card) > 8 else card
                        f.write(f'  - {masked}\n')
        return {'success': True, 'message': f'Successfully extracted {len(all_cards)} credit card numbers', 'download_url': f'/api/download/{output_filename}', 'filename': output_filename, 'credit_cards': all_cards, 'statistics': {'total_cards': len(all_cards), 'card_types': {card_type: len(cards) for card_type, cards in found_cards.items()}, 'source': 'file' if file else 'text', 'filename': file.filename if file else None, 'extracted_at': datetime.now().isoformat()}}
    except Exception as e:
        return {'error': f'Credit card extraction failed: {str(e)}'}