import os
import uuid
from datetime import datetime, timedelta
import json
import random
import string
import re

def run_tool(request):
    """Email template generator - Generate professional email templates"""
    try:
        email_type = request.form.get('email_type', 'business')
        purpose = request.form.get('purpose', '').strip()
        tone = request.form.get('tone', 'professional')
        recipient_type = request.form.get('recipient_type', 'client')
        if not purpose:
            return {'error': 'Email purpose is required', 'template': 'FIX_ME_AUTOMATED_PLACEHOLDER', 'text': 'FIX_ME_AUTOMATED_PLACEHOLDER', 'html': 'FIX_ME_AUTOMATED_PLACEHOLDER'}
        email_template = generate_email_template(email_type, purpose, tone, recipient_type)
        return {'success': True, 'message': f'Email template generated successfully ({email_type})', 'email_type': email_type, 'tone': tone, 'recipient_type': recipient_type, 'email_template': email_template, 'timestamp': datetime.now().isoformat()}
    except Exception as e:
        return {'error': f'Email template generation failed: {str(e)}'}

def generate_email_template(email_type, purpose, tone, recipient_type):
    """Generate email template"""
    subject = generate_subject_line(email_type, purpose, tone)
    greeting = generate_greeting(recipient_type, tone)
    body_content = generate_body_content(email_type, purpose, tone, recipient_type)
    closing = generate_closing(tone, recipient_type)
    signature = generate_signature(tone)
    full_email = f'{greeting}\n\n{body_content}\n\n{closing}\n\n{signature}'
    return {'subject': subject, 'greeting': greeting, 'body': body_content, 'closing': closing, 'signature': signature, 'full_email': full_email, 'word_count': len(full_email.split()), 'character_count': len(full_email)}

def generate_subject_line(email_type, purpose, tone):
    """Generate email subject line"""
    subject_templates = {'business': {'professional': f'Re: {purpose}', 'friendly': f'Quick update on {purpose}', 'formal': f'Official Communication: {purpose}', 'casual': f'About {purpose}'}, 'marketing': {'professional': f'Exciting Opportunity: {purpose}', 'friendly': f"You'll love this: {purpose}", 'formal': f'Important Information: {purpose}', 'casual': f'Check this out: {purpose}'}, 'follow_up': {'professional': f'Follow-up: {purpose}', 'friendly': f'Just checking in about {purpose}', 'formal': f'Status Update: {purpose}', 'casual': f'Hey, about {purpose}...'}, 'thank_you': {'professional': f'Thank you for {purpose}', 'friendly': f'Thanks so much for {purpose}!', 'formal': f'Gratitude: {purpose}', 'casual': f'Thanks! {purpose}'}}
    templates = subject_templates.get(email_type, subject_templates['business'])
    return templates.get(tone, templates['professional'])

def generate_greeting(recipient_type, tone):
    """Generate email greeting"""
    greetings = {'client': {'professional': 'Dear Valued Client,', 'friendly': 'Hi there,', 'formal': 'Dear Sir/Madam,', 'casual': 'Hey!'}, 'colleague': {'professional': 'Dear [Name],', 'friendly': 'Hi [Name],', 'formal': 'Dear [Name],', 'casual': 'Hey [Name],'}, 'customer': {'professional': 'Dear Customer,', 'friendly': 'Hi there,', 'formal': 'Dear Valued Customer,', 'casual': 'Hello!'}, 'prospect': {'professional': 'Dear [Name],', 'friendly': 'Hi [Name],', 'formal': 'Dear [Name],', 'casual': 'Hey [Name],'}}
    recipient_greetings = greetings.get(recipient_type, greetings['client'])
    return recipient_greetings.get(tone, recipient_greetings['professional'])

def generate_body_content(email_type, purpose, tone, recipient_type):
    """Generate email body content"""
    if email_type == 'business':
        body = f"I hope this email finds you well. I'm writing to discuss {purpose}. This is an important matter that I believe requires your attention and consideration.\n\nI would appreciate the opportunity to discuss this further with you. Please let me know your thoughts and availability for a meeting or call."
    elif email_type == 'marketing':
        body = f"I'm excited to share something that I think you'll find valuable: {purpose}. This opportunity could make a real difference for you.\n\nI'd love to tell you more about this and answer any questions you might have. Would you be interested in learning more?"
    elif email_type == 'follow_up':
        body = f"I wanted to follow up regarding {purpose}. I hope everything is going well on your end.\n\nI'm still very interested in moving forward and would appreciate an update on your thoughts or timeline. Please let me know if you need any additional information."
    elif email_type == 'thank_you':
        body = f"I wanted to take a moment to express my sincere gratitude for {purpose}. Your support and assistance mean a great deal to me.\n\nThank you for taking the time and for your continued partnership. I truly appreciate everything you've done."
    else:
        body = f"I'm writing to you about {purpose}. I believe this is something that would be of interest to you.\n\nI'd appreciate your thoughts on this matter and look forward to hearing from you soon."
    if tone == 'friendly':
        body = body.replace('I hope this email finds you well', "Hope you're doing great")
        body = body.replace('I would appreciate', "I'd love")
        body = body.replace('Please let me know', 'Let me know')
    elif tone == 'casual':
        body = body.replace('Dear', 'Hi')
        body = body.replace('I hope this email finds you well', "Hope you're good")
        body = body.replace('I would appreciate', "I'd really like")
        body = body.replace('Please let me know', 'Just let me know')
    elif tone == 'formal':
        body = body.replace("I'm writing to", 'I am writing to')
        body = body.replace("I'd", 'I would')
        body = body.replace("I'll", 'I will')
    return body

def generate_closing(tone, recipient_type):
    """Generate email closing"""
    closings = {'professional': 'Best regards,', 'friendly': 'Best,', 'formal': 'Yours sincerely,', 'casual': 'Thanks!'}
    return closings.get(tone, closings['professional'])

def generate_signature(tone):
    """Generate email signature"""
    signatures = {'professional': '[Your Name]\n[Your Title]\n[Company Name]\n[Phone Number]\n[Email Address]', 'friendly': '[Your Name]\n[Your Title]\n[Company Name]', 'formal': '[Your Full Name]\n[Your Official Title]\n[Company Name]\n[Address]\n[Phone Number]\n[Email Address]', 'casual': '[Your Name]\n[Your Title]'}
    return signatures.get(tone, signatures['professional'])