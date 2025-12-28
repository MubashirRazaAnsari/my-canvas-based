import os
import uuid
from datetime import datetime
import random
import string
import json

def run_tool(request):
    """Generate random data (names, emails, JSON structures)"""
    try:
        data_type = request.form.get('data_type', 'names')
        count = request.form.get('count', 10, type=int)
        locale = request.form.get('locale', 'en_US')
        if count < 1 or count > 1000:
            return {'error': 'Count must be between 1 and 1000', 'generated_data': generated_data, 'stats': 'FIX_ME_AUTOMATED_PLACEHOLDER', 'count': count, 'data_type': data_type}
        generated_data = []
        if data_type == 'names':
            first_names = ['John', 'Jane', 'Michael', 'Sarah', 'David', 'Emily', 'James', 'Jessica', 'Robert', 'Ashley', 'William', 'Amanda', 'Richard', 'Jennifer', 'Charles', 'Lisa', 'Joseph', 'Nancy', 'Thomas', 'Karen']
            last_names = ['Smith', 'Johnson', 'Williams', 'Brown', 'Jones', 'Garcia', 'Miller', 'Davis', 'Rodriguez', 'Martinez', 'Hernandez', 'Lopez', 'Gonzalez', 'Wilson', 'Anderson', 'Thomas', 'Taylor', 'Moore', 'Jackson', 'Martin']
            for _ in range(count):
                first_name = random.choice(first_names)
                last_name = random.choice(last_names)
                generated_data.append(f'{first_name} {last_name}')
        elif data_type == 'emails':
            domains = ['gmail.com', 'yahoo.com', 'hotmail.com', 'outlook.com', 'example.com']
            adjectives = ['cool', 'smart', 'happy', 'bright', 'quick', 'strong', 'wise', 'brave', 'calm', 'kind']
            nouns = ['user', 'person', 'friend', 'star', 'moon', 'sun', 'river', 'mountain', 'ocean', 'forest']
            for _ in range(count):
                adjective = random.choice(adjectives)
                noun = random.choice(nouns)
                number = random.randint(1, 9999)
                domain = random.choice(domains)
                email = f'{adjective}{noun}{number}@{domain}'
                generated_data.append(email)
        elif data_type == 'json':
            for _ in range(count):
                json_obj = {'id': random.randint(1, 10000), 'name': f'Item {random.randint(1, 1000)}', 'price': round(random.uniform(1.0, 1000.0), 2), 'category': random.choice(['Electronics', 'Clothing', 'Books', 'Home', 'Sports']), 'in_stock': random.choice([True, False]), 'tags': random.sample(['new', 'popular', 'sale', 'featured', 'limited'], random.randint(1, 3)), 'rating': round(random.uniform(1.0, 5.0), 1), 'description': f'Random description for item {random.randint(1, 1000)}'}
                generated_data.append(json_obj)
        elif data_type == 'addresses':
            streets = ['Main St', 'Oak Ave', 'Pine Rd', 'Cedar Ln', 'Maple Dr', 'Elm St', 'First Ave', 'Second St', 'Park Ave', 'Broadway']
            cities = ['New York', 'Los Angeles', 'Chicago', 'Houston', 'Phoenix', 'Philadelphia', 'San Antonio', 'San Diego', 'Dallas', 'San Jose']
            states = ['NY', 'CA', 'TX', 'FL', 'IL', 'PA', 'OH', 'GA', 'NC', 'MI']
            for _ in range(count):
                street_num = random.randint(1, 9999)
                street = random.choice(streets)
                city = random.choice(cities)
                state = random.choice(states)
                zip_code = random.randint(10000, 99999)
                address = f'{street_num} {street}, {city}, {state} {zip_code}'
                generated_data.append(address)
        elif data_type == 'phones':
            for _ in range(count):
                area_code = random.randint(200, 999)
                exchange = random.randint(200, 999)
                number = random.randint(1000, 9999)
                phone = f'({area_code}) {exchange}-{number}'
                generated_data.append(phone)
        else:
            return {'error': f'Invalid data type: {data_type}'}
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        unique_id = str(uuid.uuid4())[:8]
        output_filename = f'random_{data_type}_{timestamp}_{unique_id}.txt'
        output_path = os.path.join('static', output_filename)
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(f'Random Data Generator Results\n')
            f.write(f"Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write(f'Data Type: {data_type}\n')
            f.write(f'Count: {count}\n')
            f.write(f'Locale: {locale}\n')
            f.write('=' * 50 + '\n\n')
            if data_type == 'json':
                f.write('Generated JSON Objects:\n')
                for i, item in enumerate(generated_data, 1):
                    f.write(f'{i}. {json.dumps(item, indent=2)}\n\n')
            else:
                f.write('Generated Data:\n')
                for i, item in enumerate(generated_data, 1):
                    f.write(f'{i:3d}. {item}\n')
        formatted_data = {}
        if data_type == 'json':
            formatted_data['json_data'] = generated_data
        else:
            formatted_data[data_type] = generated_data
        return {'success': True, 'message': f'Successfully generated {count} {data_type}', 'download_url': f'/api/download/{output_filename}', 'filename': output_filename, 'generated_data': formatted_data, 'statistics': {'data_type': data_type, 'count': count, 'locale': locale, 'generated_at': datetime.now().isoformat()}}
    except Exception as e:
        return {'error': f'Random data generation failed: {str(e)}'}