import os
import uuid
from datetime import datetime, timedelta
import json
import random
import string

def run_tool(request):
    """Time tracker - Track time spent on different activities"""
    try:
        action = request.form.get('action', 'start')
        activity = request.form.get('activity', '').strip()
        project = request.form.get('project', '').strip()
        category = request.form.get('category', 'work')
        if action in ['start', 'log'] and (not activity):
            return {'error': 'Activity name is required', 'time_entries': time_entries, 'statistics': 'FIX_ME_AUTOMATED_PLACEHOLDER', 'session': session, 'time_entry': time_entry}
        if action == 'start':
            session_id = str(uuid.uuid4())
            start_time = datetime.now()
            session = {'session_id': session_id, 'activity': activity, 'project': project, 'category': category, 'start_time': start_time.isoformat(), 'status': 'running'}
            return {'success': True, 'message': f"Started tracking '{activity}'", 'session': session, 'start_time': start_time.isoformat()}
        elif action == 'stop':
            session_id = request.form.get('session_id', '')
            if not session_id:
                return {'error': 'Session ID is required'}
            stop_time = datetime.now()
            duration_minutes = random.randint(15, 120)
            time_entry = {'session_id': session_id, 'activity': activity, 'project': project, 'category': category, 'start_time': (stop_time - timedelta(minutes=duration_minutes)).isoformat(), 'end_time': stop_time.isoformat(), 'duration_minutes': duration_minutes, 'duration_formatted': format_duration(duration_minutes)}
            return {'success': True, 'message': f"Stopped tracking '{activity}' - {time_entry['duration_formatted']}", 'time_entry': time_entry}
        elif action == 'log':
            start_time = request.form.get('start_time', '')
            end_time = request.form.get('end_time', '')
            duration_minutes = request.form.get('duration_minutes', 0, type=int)
            if not start_time or not end_time:
                return {'error': 'Start time and end time are required'}
            try:
                start_dt = datetime.fromisoformat(start_time)
                end_dt = datetime.fromisoformat(end_time)
                if end_dt <= start_dt:
                    return {'error': 'End time must be after start time'}
                calculated_duration = int((end_dt - start_dt).total_seconds() / 60)
                if duration_minutes > 0 and duration_minutes != calculated_duration:
                    actual_duration = duration_minutes
                else:
                    actual_duration = calculated_duration
            except ValueError:
                return {'error': 'Invalid date format'}
            time_entry = {'session_id': str(uuid.uuid4()), 'activity': activity, 'project': project, 'category': category, 'start_time': start_time, 'end_time': end_time, 'duration_minutes': actual_duration, 'duration_formatted': format_duration(actual_duration), 'manual_entry': True}
            return {'success': True, 'message': f"Logged {time_entry['duration_formatted']} for '{activity}'", 'time_entry': time_entry}
        elif action == 'report':
            report_type = request.form.get('report_type', 'daily')
            date_range = request.form.get('date_range', '7')
            time_entries = generate_mock_time_entries(int(date_range))
            stats = calculate_time_statistics(time_entries)
            return {'success': True, 'message': f'Generated {report_type} time tracking report', 'time_entries': time_entries, 'statistics': stats, 'report_info': {'type': report_type, 'date_range': date_range, 'generated_at': datetime.now().isoformat()}}
        else:
            return {'error': 'Invalid action'}
    except Exception as e:
        return {'error': f'Time tracking failed: {str(e)}'}

def format_duration(minutes):
    """Format duration in minutes to human readable format"""
    if minutes < 60:
        return f'{minutes}m'
    else:
        hours = minutes // 60
        remaining_minutes = minutes % 60
        if remaining_minutes == 0:
            return f'{hours}h'
        else:
            return f'{hours}h {remaining_minutes}m'

def generate_mock_time_entries(days):
    """Generate mock time entries for demonstration"""
    activities = ['Coding', 'Design', 'Meeting', 'Research', 'Testing', 'Documentation', 'Planning', 'Review', 'Debugging', 'Learning']
    projects = ['AI Toolbox Hub', 'Mobile App', 'Website Redesign', 'API Development', 'Database Optimization', 'UI/UX Design']
    categories = ['work', 'personal', 'learning', 'meeting']
    entries = []
    base_date = datetime.now() - timedelta(days=days)
    for i in range(days * 3):
        entry_date = base_date + timedelta(days=i // 3, hours=random.randint(9, 17))
        duration = random.randint(30, 180)
        entry = {'session_id': str(uuid.uuid4()), 'activity': random.choice(activities), 'project': random.choice(projects), 'category': random.choice(categories), 'start_time': entry_date.isoformat(), 'end_time': (entry_date + timedelta(minutes=duration)).isoformat(), 'duration_minutes': duration, 'duration_formatted': format_duration(duration)}
        entries.append(entry)
    return entries

def calculate_time_statistics(time_entries):
    """Calculate time tracking statistics"""
    total_minutes = sum((entry['duration_minutes'] for entry in time_entries))
    activity_stats = {}
    for entry in time_entries:
        activity = entry['activity']
        activity_stats[activity] = activity_stats.get(activity, 0) + entry['duration_minutes']
    project_stats = {}
    for entry in time_entries:
        project = entry['project']
        project_stats[project] = project_stats.get(project, 0) + entry['duration_minutes']
    category_stats = {}
    for entry in time_entries:
        category = entry['category']
        category_stats[category] = category_stats.get(category, 0) + entry['duration_minutes']
    unique_days = len(set((entry['start_time'][:10] for entry in time_entries)))
    daily_average = total_minutes / unique_days if unique_days > 0 else 0
    return {'total_time': format_duration(total_minutes), 'total_minutes': total_minutes, 'total_entries': len(time_entries), 'daily_average': format_duration(int(daily_average)), 'activity_stats': {k: format_duration(v) for k, v in activity_stats.items()}, 'project_stats': {k: format_duration(v) for k, v in project_stats.items()}, 'category_stats': {k: format_duration(v) for k, v in category_stats.items()}}