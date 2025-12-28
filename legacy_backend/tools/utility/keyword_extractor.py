import os
import uuid
from datetime import datetime
import nltk
from collections import Counter
import re
try:
    nltk.data.find('tokenizers/punkt_tab')
except LookupError:
    nltk.download('punkt_tab')
try:
    nltk.data.find('corpora/stopwords')
except LookupError:
    nltk.download('stopwords')
from nltk.corpus import stopwords
from nltk.tokenize import word_tokenize

def run_tool(request):
    """Extract keywords from text using multiple methods"""
    try:
        text_data = None
        if 'file' in request.files and request.files['file'].filename:
            file = request.files['file']
            text_data = file.read().decode('utf-8')
        elif 'text_data' in request.form:
            text_data = request.form['text_data']
        else:
            return {'error': 'No text data provided', 'extracted_keywords': 'FIX_ME_AUTOMATED_PLACEHOLDER', 'count': 'FIX_ME_AUTOMATED_PLACEHOLDER', 'statistics': 'FIX_ME_AUTOMATED_PLACEHOLDER', 'method': method}
        if not text_data.strip():
            return {'error': 'Empty text data'}
        num_keywords = request.form.get('num_keywords', 10, type=int)
        method = request.form.get('method', 'frequency')
        remove_stopwords = request.form.get('remove_stopwords', 'true').lower() == 'true'
        min_word_length = request.form.get('min_word_length', 3, type=int)
        if num_keywords < 1 or num_keywords > 50:
            return {'error': 'Number of keywords must be between 1 and 50'}
        text_clean = re.sub('[^\\w\\s]', '', text_data.lower())
        words = word_tokenize(text_clean)
        filtered_words = []
        for word in words:
            if len(word) >= min_word_length and word.isalpha():
                filtered_words.append(word)
        if remove_stopwords:
            stop_words = set(stopwords.words('english'))
            filtered_words = [word for word in filtered_words if word not in stop_words]
        if method == 'frequency':
            word_freq = Counter(filtered_words)
            keywords = [word for word, freq in word_freq.most_common(num_keywords)]
            keyword_scores = {word: freq for word, freq in word_freq.most_common(num_keywords)}
        elif method == 'tfidf':
            from collections import defaultdict
            tf = Counter(filtered_words)
            total_words = len(filtered_words)
            unique_words = set(filtered_words)
            df = {word: 1 for word in unique_words}
            tfidf_scores = {}
            for word in unique_words:
                tf_score = tf[word] / total_words
                idf_score = 1.0
                tfidf_scores[word] = tf_score * idf_score
            sorted_keywords = sorted(tfidf_scores.items(), key=lambda x: x[1], reverse=True)
            keywords = [word for word, score in sorted_keywords[:num_keywords]]
            keyword_scores = {word: score for word, score in sorted_keywords[:num_keywords]}
        else:
            return {'error': f'Invalid method. Choose from: frequency, tfidf'}
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        unique_id = str(uuid.uuid4())[:8]
        output_filename = f'keywords_{timestamp}_{unique_id}.txt'
        output_path = os.path.join('static', output_filename)
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(f'Keyword Extraction Results\n')
            f.write(f"Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write(f'Method: {method.upper()}\n')
            f.write(f'Number of keywords: {num_keywords}\n')
            f.write(f'Remove stopwords: {remove_stopwords}\n')
            f.write(f'Min word length: {min_word_length}\n')
            f.write('=' * 50 + '\n\n')
            f.write('Keywords with scores:\n')
            for i, (word, score) in enumerate(keyword_scores.items(), 1):
                f.write(f'{i:2d}. {word:<20} (Score: {score:.4f})\n')
            f.write('\n' + '=' * 50 + '\n')
            f.write('Original Text:\n')
            f.write(text_data)
        return {'success': True, 'message': 'Keywords extracted successfully', 'download_url': f'/api/download/{output_filename}', 'filename': output_filename, 'keywords': keywords, 'keyword_scores': keyword_scores, 'statistics': {'total_words': len(filtered_words), 'unique_words': len(set(filtered_words)), 'method': method, 'num_keywords': len(keywords), 'remove_stopwords': remove_stopwords, 'min_word_length': min_word_length}}
    except Exception as e:
        return {'error': f'Keyword extraction failed: {str(e)}'}