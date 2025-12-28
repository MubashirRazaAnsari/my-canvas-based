import os
import uuid
from datetime import datetime, timedelta
import json
import random
import string

def run_tool(request):
    """Habit tracker - Track daily habits and build consistency"""
    try:
        action = request.form.get('action', 'create')
        habit_data = request.form.get('habit_data', '{}')
        try:
            habits = json.loads(habit_data) if habit_data else []
        except json.JSONDecodeError:
            return {'error': 'Invalid habit data format', 'tracker': 'FIX_ME_AUTOMATED_PLACEHOLDER', 'statistics': 'FIX_ME_AUTOMATED_PLACEHOLDER'}
        if action == 'create':
            name = request.form.get('name', '').strip()
            description = request.form.get('description', '').strip()
            category = request.form.get('category', 'general')
            frequency = request.form.get('frequency', 'daily')
            target_value = request.form.get('target_value', 1, type=int)
            unit = request.form.get('unit', 'times')
            color = request.form.get('color', '#3B82F6')
            if not name:
                return {'error': 'Habit name is required'}
            if target_value < 1:
                return {'error': 'Target value must be at least 1'}
            new_habit = {'id': str(uuid.uuid4()), 'name': name, 'description': description, 'category': category, 'frequency': frequency, 'target_value': target_value, 'unit': unit, 'color': color, 'created_at': datetime.now().isoformat(), 'updated_at': datetime.now().isoformat(), 'tracking_data': []}
            habits.append(new_habit)
            return {'success': True, 'message': f"Habit '{name}' created successfully", 'habit': new_habit, 'habits': habits, 'statistics': calculate_habit_statistics(habits)}
        elif action == 'update':
            habit_id = request.form.get('habit_id', '')
            if not habit_id:
                return {'error': 'Habit ID is required'}
            habit_found = False
            for habit in habits:
                if habit['id'] == habit_id:
                    habit['name'] = request.form.get('name', habit['name'])
                    habit['description'] = request.form.get('description', habit['description'])
                    habit['category'] = request.form.get('category', habit['category'])
                    habit['frequency'] = request.form.get('frequency', habit['frequency'])
                    habit['target_value'] = request.form.get('target_value', habit['target_value'], type=int)
                    habit['unit'] = request.form.get('unit', habit['unit'])
                    habit['color'] = request.form.get('color', habit['color'])
                    habit['updated_at'] = datetime.now().isoformat()
                    habit_found = True
                    break
            if not habit_found:
                return {'error': 'Habit not found'}
            return {'success': True, 'message': 'Habit updated successfully', 'habits': habits, 'statistics': calculate_habit_statistics(habits)}
        elif action == 'track':
            habit_id = request.form.get('habit_id', '')
            value = request.form.get('value', 1, type=int)
            date = request.form.get('date', datetime.now().strftime('%Y-%m-%d'))
            notes = request.form.get('notes', '').strip()
            if not habit_id:
                return {'error': 'Habit ID is required'}
            if value < 0:
                return {'error': 'Value cannot be negative'}
            habit_found = False
            for habit in habits:
                if habit['id'] == habit_id:
                    existing_entry = None
                    for entry in habit['tracking_data']:
                        if entry['date'] == date:
                            existing_entry = entry
                            break
                    if existing_entry:
                        existing_entry['value'] = value
                        existing_entry['notes'] = notes
                        existing_entry['updated_at'] = datetime.now().isoformat()
                    else:
                        new_entry = {'date': date, 'value': value, 'notes': notes, 'completed': value >= habit['target_value'], 'created_at': datetime.now().isoformat()}
                        habit['tracking_data'].append(new_entry)
                    habit['updated_at'] = datetime.now().isoformat()
                    habit_found = True
                    break
            if not habit_found:
                return {'error': 'Habit not found'}
            return {'success': True, 'message': f'Habit tracked for {date}', 'habits': habits, 'statistics': calculate_habit_statistics(habits)}
        elif action == 'report':
            habit_id = request.form.get('habit_id', '')
            days = request.form.get('days', 30, type=int)
            if habit_id:
                habit = next((h for h in habits if h['id'] == habit_id), None)
                if not habit:
                    return {'error': 'Habit not found'}
                report = generate_habit_report(habit, days)
                return {'success': True, 'message': f"Habit report for '{habit['name']}'", 'habit': habit, 'report': report}
            else:
                reports = []
                for habit in habits:
                    report = generate_habit_report(habit, days)
                    reports.append({'habit': habit, 'report': report})
                return {'success': True, 'message': f'Habit tracking report for {len(habits)} habits', 'reports': reports, 'overall_statistics': calculate_habit_statistics(habits)}
        else:
            return {'error': 'Invalid action'}
    except Exception as e:
        return {'error': f'Habit tracking failed: {str(e)}'}

def generate_habit_report(habit, days):
    """Generate detailed report for a habit"""
    streak = calculate_streak(habit['tracking_data'])
    total_days = days
    completed_days = len([entry for entry in habit['tracking_data'] if entry['completed'] and datetime.fromisoformat(entry['date']).date() >= (datetime.now() - timedelta(days=days)).date()])
    completion_rate = completed_days / total_days * 100 if total_days > 0 else 0
    recent_entries = sorted(habit['tracking_data'], key=lambda x: x['date'], reverse=True)[:7]
    weekly_stats = []
    for i in range(days // 7):
        week_start = datetime.now() - timedelta(days=(i + 1) * 7)
        week_end = datetime.now() - timedelta(days=i * 7)
        week_entries = [entry for entry in habit['tracking_data'] if week_start.date() <= datetime.fromisoformat(entry['date']).date() < week_end.date()]
        week_completed = len([e for e in week_entries if e['completed']])
        week_total = len(week_entries)
        weekly_stats.append({'week': f'Week {i + 1}', 'completed': week_completed, 'total': week_total, 'rate': week_completed / week_total * 100 if week_total > 0 else 0})
    return {'streak': streak, 'completion_rate': round(completion_rate, 1), 'total_entries': len(habit['tracking_data']), 'recent_activity': recent_entries, 'weekly_stats': weekly_stats, 'insights': generate_habit_insights(completion_rate, streak)}

def calculate_streak(tracking_data):
    """Calculate current streak"""
    if not tracking_data:
        return 0
    sorted_entries = sorted(tracking_data, key=lambda x: x['date'], reverse=True)
    streak = 0
    current_date = datetime.now().date()
    for entry in sorted_entries:
        entry_date = datetime.fromisoformat(entry['date']).date()
        if entry_date == current_date and entry['completed']:
            streak += 1
            current_date -= timedelta(days=1)
        elif entry_date == current_date - timedelta(days=1) and entry['completed']:
            streak += 1
            current_date -= timedelta(days=1)
        else:
            break
    return streak

def calculate_habit_statistics(habits):
    """Calculate overall habit statistics"""
    total_habits = len(habits)
    active_habits = len([h for h in habits if len(h['tracking_data']) > 0])
    completion_rates = []
    for habit in habits:
        if habit['tracking_data']:
            completed = len([e for e in habit['tracking_data'] if e['completed']])
            total = len(habit['tracking_data'])
            rate = completed / total * 100 if total > 0 else 0
            completion_rates.append(rate)
    average_completion_rate = sum(completion_rates) / len(completion_rates) if completion_rates else 0
    categories = {}
    for habit in habits:
        category = habit['category']
        categories[category] = categories.get(category, 0) + 1
    return {'total_habits': total_habits, 'active_habits': active_habits, 'average_completion_rate': round(average_completion_rate, 1), 'categories': categories}

def generate_habit_insights(completion_rate, streak):
    """Generate insights based on habit performance"""
    insights = []
    if completion_rate >= 80:
        insights.append("Excellent consistency! You're building strong habits.")
    elif completion_rate >= 60:
        insights.append('Good progress! Keep up the momentum.')
    elif completion_rate >= 40:
        insights.append('Room for improvement. Try to be more consistent.')
    else:
        insights.append('Consider adjusting your habit to make it more achievable.')
    if streak >= 7:
        insights.append(f"Amazing {streak}-day streak! You're on fire!")
    elif streak >= 3:
        insights.append(f'Great {streak}-day streak! Keep it going!')
    else:
        insights.append('Start building your streak today!')
    return insights