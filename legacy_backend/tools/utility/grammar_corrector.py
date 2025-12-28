import re
import os
import uuid
from datetime import datetime

def run_tool(request):
    """Check and correct grammar errors in text"""
    try:
        text_data = None
        if 'file' in request.files and request.files['file'].filename:
            file = request.files['file']
            text_data = file.read().decode('utf-8')
        elif 'text_data' in request.form:
            text_data = request.form['text_data']
        else:
            return {'error': 'No text data provided', 'corrections': corrections, 'corrected_text': corrected_text, 'statistics': 'FIX_ME_AUTOMATED_PLACEHOLDER'}
        if not text_data.strip():
            return {'error': 'Empty text data'}
        auto_correct = request.form.get('auto_correct', 'false').lower() == 'true'
        language = request.form.get('language', 'en-US')
        corrections = []
        corrected_text = text_data
        grammar_rules = [('\\bI is going\\b', 'I am going', 'Fix: I is going to I am going'), ('\\bI is doing\\b', 'I am doing', 'Fix: I is doing to I am doing'), ('\\bI is working\\b', 'I am working', 'Fix: I is working to I am working'), ('\\bI is coming\\b', 'I am coming', 'Fix: I is coming to I am coming'), ('\\bI is running\\b', 'I am running', 'Fix: I is running to I am running'), ('\\bI is walking\\b', 'I am walking', 'Fix: I is walking to I am walking'), ('\\bI is talking\\b', 'I am talking', 'Fix: I is talking to I am talking'), ('\\bI is reading\\b', 'I am reading', 'Fix: I is reading to I am reading'), ('\\bI is writing\\b', 'I am writing', 'Fix: I is writing to I am writing'), ('\\bI is eating\\b', 'I am eating', 'Fix: I is eating to I am eating'), ('\\bhe are\\b', 'he is', 'Fix: he are to he is'), ('\\bshe are\\b', 'she is', 'Fix: she are to she is'), ('\\bit are\\b', 'it is', 'Fix: it are to it is'), ('\\bhe have\\b', 'he has', 'Fix: he have to he has'), ('\\bshe have\\b', 'she has', 'Fix: she have to she has'), ('\\bit have\\b', 'it has', 'Fix: it have to it has'), ('\\bI is\\b', 'I am', 'Fix: I is to I am'), ('\\byou is\\b', 'you are', 'Fix: you is to you are'), ('\\bwe is\\b', 'we are', 'Fix: we is to we are'), ('\\bthey is\\b', 'they are', 'Fix: they is to they are'), ('\\byou was\\b', 'you were', 'Fix: you was to you were'), ('\\bwe was\\b', 'we were', 'Fix: we was to we were'), ('\\bthey was\\b', 'they were', 'Fix: they was to they were'), ('\\bhe go\\b', 'he goes', 'Fix: he go to he goes'), ('\\bshe go\\b', 'she goes', 'Fix: she go to she goes'), ('\\bit go\\b', 'it goes', 'Fix: it go to it goes'), ('\\bhe do\\b', 'he does', 'Fix: he do to he does'), ('\\bshe do\\b', 'she does', 'Fix: she do to she does'), ('\\bit do\\b', 'it does', 'Fix: it do to it does'), ('\\s+', ' ', 'Remove extra spaces'), ('\\.([A-Z])', '. \\1', 'Add space after period'), (',([A-Za-z])', ', \\1', 'Add space after comma'), ('!([A-Za-z])', '! \\1', 'Add space after exclamation'), ('\\?([A-Za-z])', '? \\1', 'Add space after question mark'), (':([A-Za-z])', ': \\1', 'Add space after colon'), (';([A-Za-z])', '; \\1', 'Add space after semicolon'), ('\\bmany error\\b', 'many errors', 'Fix: many error to many errors'), ('\\bmany mistake\\b', 'many mistakes', 'Fix: many mistake to many mistakes'), ('\\bmany problem\\b', 'many problems', 'Fix: many problem to many problems'), ('\\bmany issue\\b', 'many issues', 'Fix: many issue to many issues'), ('\\bmany question\\b', 'many questions', 'Fix: many question to many questions'), ('\\bmany answer\\b', 'many answers', 'Fix: many answer to many answers'), ('\\bmany word\\b', 'many words', 'Fix: many word to many words'), ('\\bmany sentence\\b', 'many sentences', 'Fix: many sentence to many sentences'), ('\\bmany paragraph\\b', 'many paragraphs', 'Fix: many paragraph to many paragraphs'), ('\\bmany document\\b', 'many documents', 'Fix: many document to many documents'), ('\\ba error\\b', 'an error', 'Fix: a error to an error'), ('\\ba mistake\\b', 'a mistake', 'Fix: a mistake to a mistake'), ('\\ba apple\\b', 'an apple', 'Fix: a apple to an apple'), ('\\ba orange\\b', 'an orange', 'Fix: a orange to an orange'), ('\\ba elephant\\b', 'an elephant', 'Fix: a elephant to an elephant'), ('\\ba umbrella\\b', 'an umbrella', 'Fix: a umbrella to an umbrella'), ('\\bteh\\b', 'the', 'Fix "teh" to "the"'), ('\\badn\\b', 'and', 'Fix "adn" to "and"'), ('\\byou\\b', 'you', 'Fix "you" to "you"'), ('\\bthier\\b', 'their', 'Fix "thier" to "their"'), ('\\brecieve\\b', 'receive', 'Fix "recieve" to "receive"'), ('\\bseperate\\b', 'separate', 'Fix "seperate" to "separate"'), ('\\boccured\\b', 'occurred', 'Fix "occured" to "occurred"'), ('\\bdefinately\\b', 'definitely', 'Fix "definately" to "definitely"'), ('\\baccomodate\\b', 'accommodate', 'Fix "accomodate" to "accommodate"'), ('\\bneccessary\\b', 'necessary', 'Fix "neccessary" to "necessary"'), ('\\bpriviledge\\b', 'privilege', 'Fix "priviledge" to "privilege"'), ('\\boccassion\\b', 'occasion', 'Fix "occassion" to "occasion"'), ('\\bembarass\\b', 'embarrass', 'Fix "embarass" to "embarrass"'), ('\\bexistance\\b', 'existence', 'Fix "existance" to "existence"'), ('\\bmaintainance\\b', 'maintenance', 'Fix "maintainance" to "maintenance"'), ('\\ba ([aeiouAEIOU])', 'an \\1', 'Fix "a" to "an" before vowel'), ('\\ban ([bcdfghjklmnpqrstvwxyzBCDFGHJKLMNPQRSTVWXYZ])', 'a \\1', 'Fix "an" to "a" before consonant'), ('(^|[.!?]\\s+)([a-z])', lambda m: m.group(1) + m.group(2).upper(), 'Capitalize sentence start'), ('\\bi\\b', 'I', 'Capitalize "i" to "I"'), ('\\bdo not\\b', "don't", 'Contract "do not" to "don\'t"'), ('\\bdoes not\\b', "doesn't", 'Contract "does not" to "doesn\'t"'), ('\\bwill not\\b', "won't", 'Contract "will not" to "won\'t"'), ('\\bcan not\\b', "can't", 'Contract "can not" to "can\'t"'), ('\\bis not\\b', "isn't", 'Contract "is not" to "isn\'t"'), ('\\bare not\\b', "aren't", 'Contract "are not" to "aren\'t"'), ('\\bwas not\\b', "wasn't", 'Contract "was not" to "wasn\'t"'), ('\\bwere not\\b', "weren't", 'Contract "were not" to "weren\'t"'), ('\\bhave not\\b', "haven't", 'Contract "have not" to "haven\'t"'), ('\\bhas not\\b', "hasn't", 'Contract "has not" to "hasn\'t"'), ('\\bhad not\\b', "hadn't", 'Contract "had not" to "hadn\'t"'), ('\\bwould not\\b', "wouldn't", 'Contract "would not" to "wouldn\'t"'), ('\\bcould not\\b', "couldn't", 'Contract "could not" to "couldn\'t"'), ('\\bshould not\\b', "shouldn't", 'Contract "should not" to "shouldn\'t"')]
        if auto_correct:
            for pattern, replacement, message in grammar_rules:
                if callable(replacement):
                    new_text = re.sub(pattern, replacement, corrected_text, flags=re.IGNORECASE)
                else:
                    new_text = re.sub(pattern, replacement, corrected_text, flags=re.IGNORECASE)
                if new_text != corrected_text:
                    corrections.append({'rule': message, 'pattern': pattern, 'applied': True})
                    corrected_text = new_text
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        unique_id = str(uuid.uuid4())[:8]
        output_filename = f'grammar_check_{timestamp}_{unique_id}.txt'
        output_path = os.path.join('static', output_filename)
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(f'Grammar Check Results\n')
            f.write(f"Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write(f'Language: {language}\n')
            f.write(f'Auto-correct: {auto_correct}\n')
            f.write(f'Rules applied: {len(corrections)}\n')
            f.write('=' * 50 + '\n\n')
            if corrections:
                f.write('Grammar Rules Applied:\n')
                for i, correction in enumerate(corrections, 1):
                    f.write(f"{i}. {correction['rule']}\n")
                f.write('\n' + '=' * 50 + '\n')
                f.write('CORRECTED TEXT:\n')
                f.write(corrected_text)
                f.write('\n\n' + '=' * 50 + '\n')
            else:
                f.write('No basic grammar issues found!\n')
            f.write('\n' + '=' * 50 + '\n')
            f.write('ORIGINAL TEXT:\n')
            f.write(text_data)
        return {'success': True, 'message': f'Grammar check completed. Applied {len(corrections)} corrections.', 'download_url': f'/api/download/{output_filename}', 'filename': output_filename, 'original_text': text_data, 'corrected_text': corrected_text, 'statistics': {'rules_applied': len(corrections), 'auto_corrected': len(corrections) if auto_correct else 0, 'language': language, 'text_length': len(text_data)}, 'corrections': corrections, 'note': 'This is a basic grammar checker. For advanced grammar checking, install Java and use the full LanguageTool version.'}
    except Exception as e:
        return {'error': f'Grammar check failed: {str(e)}'}