import os
import uuid
from datetime import datetime, timedelta
import json
import random
import string

def run_tool(request):
    """Pomodoro timer - Focus timer for productivity"""
    try:
        action = request.form.get('action', 'start')
        work_duration = request.form.get('work_duration', 25, type=int)
        break_duration = request.form.get('break_duration', 5, type=int)
        long_break_duration = request.form.get('long_break_duration', 15, type=int)
        long_break_interval = request.form.get('long_break_interval', 4, type=int)
        if work_duration < 1 or work_duration > 60:
            return {'error': 'Work duration must be between 1 and 60 minutes', 'completion': completion, 'statistics': 'FIX_ME_AUTOMATED_PLACEHOLDER', 'session': session, 'next_session': next_session}
        if break_duration < 1 or break_duration > 30:
            return {'error': 'Break duration must be between 1 and 30 minutes'}
        if long_break_duration < 1 or long_break_duration > 60:
            return {'error': 'Long break duration must be between 1 and 60 minutes'}
        if long_break_interval < 2 or long_break_interval > 10:
            return {'error': 'Long break interval must be between 2 and 10 pomodoros'}
        if action == 'start':
            session_id = str(uuid.uuid4())
            start_time = datetime.now()
            session = {'session_id': session_id, 'type': 'work', 'duration_minutes': work_duration, 'start_time': start_time.isoformat(), 'end_time': (start_time + timedelta(minutes=work_duration)).isoformat(), 'status': 'running', 'pomodoro_count': 1, 'settings': {'work_duration': work_duration, 'break_duration': break_duration, 'long_break_duration': long_break_duration, 'long_break_interval': long_break_interval}}
            return {'success': True, 'message': f'Started {work_duration}-minute Pomodoro session', 'session': session, 'timer_info': {'type': 'work', 'duration': work_duration, 'remaining_seconds': work_duration * 60}}
        elif action == 'pause':
            session_id = request.form.get('session_id', '')
            if not session_id:
                return {'error': 'Session ID is required'}
            return {'success': True, 'message': 'Pomodoro session paused', 'session_id': session_id, 'status': 'paused'}
        elif action == 'reset':
            session_id = request.form.get('session_id', '')
            if not session_id:
                return {'error': 'Session ID is required'}
            return {'success': True, 'message': 'Pomodoro session reset', 'session_id': session_id, 'status': 'reset'}
        elif action == 'complete':
            session_id = request.form.get('session_id', '')
            session_type = request.form.get('session_type', 'work')
            pomodoro_count = request.form.get('pomodoro_count', 1, type=int)
            if not session_id:
                return {'error': 'Session ID is required'}
            if session_type == 'work':
                if pomodoro_count % long_break_interval == 0:
                    next_type = 'long_break'
                    next_duration = long_break_duration
                    message = f'Work session completed! Time for a {long_break_duration}-minute long break'
                else:
                    next_type = 'short_break'
                    next_duration = break_duration
                    message = f'Work session completed! Time for a {break_duration}-minute break'
            else:
                next_type = 'work'
                next_duration = work_duration
                next_pomodoro_count = pomodoro_count + 1 if session_type == 'short_break' else pomodoro_count
                message = f'Break completed! Starting Pomodoro #{next_pomodoro_count}'
            completion = {'session_id': session_id, 'type': session_type, 'completed_at': datetime.now().isoformat(), 'pomodoro_count': pomodoro_count}
            next_session_id = str(uuid.uuid4())
            next_start_time = datetime.now()
            next_session = {'session_id': next_session_id, 'type': next_type, 'duration_minutes': next_duration, 'start_time': next_start_time.isoformat(), 'end_time': (next_start_time + timedelta(minutes=next_duration)).isoformat(), 'status': 'ready', 'pomodoro_count': pomodoro_count + 1 if next_type == 'work' else pomodoro_count}
            return {'success': True, 'message': message, 'completion': completion, 'next_session': next_session, 'statistics': {'completed_pomodoros': pomodoro_count, 'next_session_type': next_type, 'next_duration': next_duration}}
        elif action == 'statistics':
            days = request.form.get('days', 7, type=int)
            stats = generate_pomodoro_statistics(days)
            return {'success': True, 'message': f'Pomodoro statistics for last {days} days', 'statistics': stats}
        else:
            return {'error': 'Invalid action'}
    except Exception as e:
        return {'error': f'Pomodoro timer failed: {str(e)}'}

def generate_pomodoro_statistics(days):
    """Generate mock Pomodoro statistics"""
    total_pomodoros = random.randint(days * 2, days * 8)
    total_work_time = total_pomodoros * 25
    daily_stats = []
    for i in range(days):
        date = datetime.now() - timedelta(days=days - i - 1)
        pomodoros = random.randint(0, 8)
        work_time = pomodoros * 25
        daily_stats.append({'date': date.strftime('%Y-%m-%d'), 'pomodoros': pomodoros, 'work_time_minutes': work_time, 'work_time_formatted': format_time(work_time)})
    weekly_average = total_pomodoros / days
    insights = []
    if weekly_average >= 6:
        insights.append("Excellent productivity! You're maintaining a great focus rhythm.")
    elif weekly_average >= 4:
        insights.append('Good productivity! Consider adding more Pomodoros for better focus.')
    else:
        insights.append('Room for improvement. Try to complete more Pomodoros daily.')
    if total_pomodoros > 0:
        completion_rate = random.randint(85, 98)
        insights.append(f'Your completion rate is {completion_rate}% - great consistency!')
    return {'total_pomodoros': total_pomodoros, 'total_work_time': format_time(total_work_time), 'daily_average': round(weekly_average, 1), 'daily_stats': daily_stats, 'insights': insights, 'period': f'{days} days'}

def format_time(minutes):
    """Format time in minutes to human readable format"""
    if minutes < 60:
        return f'{minutes}m'
    else:
        hours = minutes // 60
        remaining_minutes = minutes % 60
        if remaining_minutes == 0:
            return f'{hours}h'
        else:
            return f'{hours}h {remaining_minutes}m'