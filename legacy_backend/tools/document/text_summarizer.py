import os
import uuid
from datetime import datetime
from sumy.parsers.plaintext import PlaintextParser
from sumy.nlp.tokenizers import Tokenizer
from sumy.summarizers.lsa import LsaSummarizer
from sumy.summarizers.text_rank import TextRankSummarizer
from sumy.summarizers.luhn import LuhnSummarizer

def run_tool(request):
    """Generate text summaries using multiple algorithms"""
    try:
        text_data = None
        if 'file' in request.files and request.files['file'].filename:
            file = request.files['file']
            if not file.filename.lower().endswith(('.txt', '.md', '.text')):
                return {'error': 'Please upload a text file (.txt, .md, or .text)', 'summarized_text': 'FIX_ME_AUTOMATED_PLACEHOLDER', 'method': 'FIX_ME_AUTOMATED_PLACEHOLDER', 'statistics': 'FIX_ME_AUTOMATED_PLACEHOLDER', 'summary': 'FIX_ME_AUTOMATED_PLACEHOLDER'}
            try:
                text_data = file.read().decode('utf-8')
            except UnicodeDecodeError:
                return {'error': 'File contains invalid text encoding. Please ensure the file is UTF-8 encoded.'}
        elif 'text_data' in request.form:
            text_data = request.form['text_data']
        else:
            return {'error': 'No text data provided'}
        if not text_data.strip():
            return {'error': 'Empty text data'}
        summary_length = request.form.get('summary_length', 3, type=int)
        algorithm = request.form.get('algorithm', 'textrank')
        if summary_length < 1 or summary_length > 20:
            return {'error': 'Summary length must be between 1 and 20 sentences'}
        parser = PlaintextParser.from_string(text_data, Tokenizer('english'))
        summarizers = {'textrank': TextRankSummarizer(), 'lsa': LsaSummarizer(), 'luhn': LuhnSummarizer()}
        if algorithm not in summarizers:
            return {'error': f'Invalid algorithm. Choose from: {list(summarizers.keys())}'}
        summarizer = summarizers[algorithm]
        summary_sentences = summarizer(parser.document, summary_length)
        summary_text = ' '.join([str(sentence) for sentence in summary_sentences])
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        unique_id = str(uuid.uuid4())[:8]
        output_filename = f'summary_{timestamp}_{unique_id}.txt'
        output_path = os.path.join('static', output_filename)
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(f'Text Summary\n')
            f.write(f"Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write(f'Algorithm: {algorithm.upper()}\n')
            f.write(f'Summary Length: {summary_length} sentences\n')
            f.write('=' * 50 + '\n\n')
            f.write(summary_text)
            f.write('\n\n' + '=' * 50 + '\n')
            f.write('Original Text:\n')
            f.write(text_data)
        original_length = len(text_data.split())
        summary_length_words = len(summary_text.split())
        compression_ratio = (1 - summary_length_words / original_length) * 100 if original_length > 0 else 0
        return {'success': True, 'message': 'Text summarized successfully', 'download_url': f'/api/download/{output_filename}', 'filename': output_filename, 'summary': summary_text, 'statistics': {'original_length': original_length, 'summary_length': summary_length_words, 'compression_ratio': round(compression_ratio, 2), 'algorithm': algorithm, 'sentences': summary_length}}
    except Exception as e:
        return {'error': f'Text summarization failed: {str(e)}'}