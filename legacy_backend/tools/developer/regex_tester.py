import re
import os
import uuid
from datetime import datetime

def run_tool(request):
    """Test and debug regular expressions"""
    try:
        regex_pattern = request.form.get('regex_pattern', '')
        test_text = request.form.get('test_text', '')
        flags = request.form.getlist('flags') or []
        if not regex_pattern:
            return {'error': 'Regular expression pattern is required', 'test_results': 'FIX_ME_AUTOMATED_PLACEHOLDER', 'matches': matches, 'pattern': 'FIX_ME_AUTOMATED_PLACEHOLDER'}
        if not test_text:
            return {'error': 'Test text is required'}
        regex_flags = 0
        flag_names = []
        for flag in flags:
            if flag == 'ignorecase':
                regex_flags |= re.IGNORECASE
                flag_names.append('IGNORECASE')
            elif flag == 'multiline':
                regex_flags |= re.MULTILINE
                flag_names.append('MULTILINE')
            elif flag == 'dotall':
                regex_flags |= re.DOTALL
                flag_names.append('DOTALL')
            elif flag == 'verbose':
                regex_flags |= re.VERBOSE
                flag_names.append('VERBOSE')
        try:
            compiled_regex = re.compile(regex_pattern, regex_flags)
        except re.error as e:
            return {'error': f'Invalid regular expression: {str(e)}', 'regex_error': True, 'pattern': regex_pattern, 'test_text': test_text}
        matches = []
        for match in compiled_regex.finditer(test_text):
            matches.append({'match': match.group(), 'start': match.start(), 'end': match.end(), 'groups': list(match.groups()) if match.groups() else [], 'span': match.span()})
        all_matches = compiled_regex.findall(test_text)
        split_result = compiled_regex.split(test_text)
        replacement = request.form.get('replacement', '')
        replaced_text = ''
        if replacement:
            replaced_text = compiled_regex.sub(replacement, test_text)
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        unique_id = str(uuid.uuid4())[:8]
        output_filename = f'regex_test_{timestamp}_{unique_id}.txt'
        output_path = os.path.join('static', output_filename)
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(f'Regular Expression Test Results\n')
            f.write(f"Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write('=' * 50 + '\n\n')
            f.write(f'Pattern: {regex_pattern}\n')
            f.write(f"Flags: {(', '.join(flag_names) if flag_names else 'None')}\n")
            f.write(f'Test Text: {test_text}\n')
            f.write(f'Text Length: {len(test_text)} characters\n')
            f.write('\n' + '=' * 50 + '\n\n')
            f.write(f'Matches Found: {len(matches)}\n')
            if matches:
                f.write('\nDetailed Matches:\n')
                for i, match in enumerate(matches, 1):
                    f.write(f"{i}. '{match['match']}' at position {match['start']}-{match['end']}\n")
                    if match['groups']:
                        f.write(f"   Groups: {match['groups']}\n")
            f.write(f'\nAll Matches: {all_matches}\n')
            if split_result:
                f.write(f'\nSplit Result: {split_result}\n')
            if replaced_text:
                f.write(f'\nReplaced Text: {replaced_text}\n')
        return {'success': True, 'message': f'Regex test completed. Found {len(matches)} matches.', 'download_url': f'/api/download/{output_filename}', 'filename': output_filename, 'pattern': regex_pattern, 'test_text': test_text, 'matches': matches, 'all_matches': all_matches, 'split_result': split_result, 'replaced_text': replaced_text, 'statistics': {'total_matches': len(matches), 'flags_used': flag_names, 'text_length': len(test_text), 'pattern_length': len(regex_pattern)}}
    except Exception as e:
        return {'error': f'Regex test failed: {str(e)}'}