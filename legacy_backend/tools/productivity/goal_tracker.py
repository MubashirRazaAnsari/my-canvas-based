import os
import uuid
from datetime import datetime, timedelta
import json
import random
import string

def run_tool(request):
    """Goal tracker - Set and track progress towards goals"""
    try:
        action = request.form.get('action', 'create')
        goal_data = request.form.get('goal_data', '{}')
        try:
            goals = json.loads(goal_data) if goal_data else []
        except json.JSONDecodeError:
            return {'error': 'Invalid goal data format', 'goal': goal, 'progress': 'FIX_ME_AUTOMATED_PLACEHOLDER'}
        if action == 'create':
            title = request.form.get('title', '').strip()
            description = request.form.get('description', '').strip()
            category = request.form.get('category', 'personal')
            goal_type = request.form.get('goal_type', 'target')
            target_value = request.form.get('target_value', 1, type=int)
            unit = request.form.get('unit', 'times')
            deadline = request.form.get('deadline', '')
            priority = request.form.get('priority', 'medium')
            color = request.form.get('color', '#10B981')
            if not title:
                return {'error': 'Goal title is required'}
            if target_value < 1:
                return {'error': 'Target value must be at least 1'}
            if priority not in ['low', 'medium', 'high', 'urgent']:
                return {'error': 'Invalid priority level'}
            new_goal = {'id': str(uuid.uuid4()), 'title': title, 'description': description, 'category': category, 'goal_type': goal_type, 'target_value': target_value, 'unit': unit, 'deadline': deadline, 'priority': priority, 'color': color, 'status': 'active', 'created_at': datetime.now().isoformat(), 'updated_at': datetime.now().isoformat(), 'progress_data': [], 'milestones': []}
            goals.append(new_goal)
            return {'success': True, 'message': f"Goal '{title}' created successfully", 'goal': new_goal, 'goals': goals, 'statistics': calculate_goal_statistics(goals)}
        elif action == 'update':
            goal_id = request.form.get('goal_id', '')
            if not goal_id:
                return {'error': 'Goal ID is required'}
            goal_found = False
            for goal in goals:
                if goal['id'] == goal_id:
                    goal['title'] = request.form.get('title', goal['title'])
                    goal['description'] = request.form.get('description', goal['description'])
                    goal['category'] = request.form.get('category', goal['category'])
                    goal['goal_type'] = request.form.get('goal_type', goal['goal_type'])
                    goal['target_value'] = request.form.get('target_value', goal['target_value'], type=int)
                    goal['unit'] = request.form.get('unit', goal['unit'])
                    goal['deadline'] = request.form.get('deadline', goal['deadline'])
                    goal['priority'] = request.form.get('priority', goal['priority'])
                    goal['color'] = request.form.get('color', goal['color'])
                    goal['updated_at'] = datetime.now().isoformat()
                    goal_found = True
                    break
            if not goal_found:
                return {'error': 'Goal not found'}
            return {'success': True, 'message': 'Goal updated successfully', 'goals': goals, 'statistics': calculate_goal_statistics(goals)}
        elif action == 'progress':
            goal_id = request.form.get('goal_id', '')
            progress_value = request.form.get('progress_value', 1, type=int)
            notes = request.form.get('notes', '').strip()
            date = request.form.get('date', datetime.now().strftime('%Y-%m-%d'))
            if not goal_id:
                return {'error': 'Goal ID is required'}
            if progress_value < 0:
                return {'error': 'Progress value cannot be negative'}
            goal_found = False
            for goal in goals:
                if goal['id'] == goal_id:
                    progress_entry = {'id': str(uuid.uuid4()), 'date': date, 'value': progress_value, 'notes': notes, 'created_at': datetime.now().isoformat()}
                    goal['progress_data'].append(progress_entry)
                    total_progress = sum((entry['value'] for entry in goal['progress_data']))
                    progress_percentage = min(total_progress / goal['target_value'] * 100, 100)
                    if progress_percentage >= 100:
                        goal['status'] = 'completed'
                        goal['completed_at'] = datetime.now().isoformat()
                    goal['updated_at'] = datetime.now().isoformat()
                    goal_found = True
                    break
            if not goal_found:
                return {'error': 'Goal not found'}
            return {'success': True, 'message': f'Progress added to goal', 'goals': goals, 'statistics': calculate_goal_statistics(goals)}
        elif action == 'milestone':
            goal_id = request.form.get('goal_id', '')
            milestone_title = request.form.get('milestone_title', '').strip()
            milestone_description = request.form.get('milestone_description', '').strip()
            milestone_value = request.form.get('milestone_value', 0, type=int)
            if not goal_id:
                return {'error': 'Goal ID is required'}
            if not milestone_title:
                return {'error': 'Milestone title is required'}
            goal_found = False
            for goal in goals:
                if goal['id'] == goal_id:
                    milestone = {'id': str(uuid.uuid4()), 'title': milestone_title, 'description': milestone_description, 'target_value': milestone_value, 'status': 'pending', 'created_at': datetime.now().isoformat()}
                    goal['milestones'].append(milestone)
                    goal['updated_at'] = datetime.now().isoformat()
                    goal_found = True
                    break
            if not goal_found:
                return {'error': 'Goal not found'}
            return {'success': True, 'message': f"Milestone '{milestone_title}' added to goal", 'goals': goals, 'statistics': calculate_goal_statistics(goals)}
        elif action == 'report':
            goal_id = request.form.get('goal_id', '')
            if goal_id:
                goal = next((g for g in goals if g['id'] == goal_id), None)
                if not goal:
                    return {'error': 'Goal not found'}
                report = generate_goal_report(goal)
                return {'success': True, 'message': f"Goal report for '{goal['title']}'", 'goal': goal, 'report': report}
            else:
                reports = []
                for goal in goals:
                    report = generate_goal_report(goal)
                    reports.append({'goal': goal, 'report': report})
                return {'success': True, 'message': f'Goal tracking report for {len(goals)} goals', 'reports': reports, 'overall_statistics': calculate_goal_statistics(goals)}
        else:
            return {'error': 'Invalid action'}
    except Exception as e:
        return {'error': f'Goal tracking failed: {str(e)}'}

def generate_goal_report(goal):
    """Generate detailed report for a goal"""
    total_progress = sum((entry['value'] for entry in goal['progress_data']))
    progress_percentage = min(total_progress / goal['target_value'] * 100, 100)
    days_remaining = None
    if goal['deadline']:
        try:
            deadline_date = datetime.fromisoformat(goal['deadline']).date()
            today = datetime.now().date()
            days_remaining = (deadline_date - today).days
        except:
            pass
    recent_progress = sorted(goal['progress_data'], key=lambda x: x['date'], reverse=True)[:5]
    trend_data = []
    for i in range(7):
        date = (datetime.now() - timedelta(days=i)).strftime('%Y-%m-%d')
        day_progress = sum((entry['value'] for entry in goal['progress_data'] if entry['date'] == date))
        trend_data.append({'date': date, 'progress': day_progress})
    achieved_milestones = len([m for m in goal['milestones'] if m['status'] == 'achieved'])
    total_milestones = len(goal['milestones'])
    return {'progress_percentage': round(progress_percentage, 1), 'total_progress': total_progress, 'target_value': goal['target_value'], 'days_remaining': days_remaining, 'recent_progress': recent_progress, 'trend_data': trend_data, 'milestones': {'achieved': achieved_milestones, 'total': total_milestones, 'percentage': achieved_milestones / total_milestones * 100 if total_milestones > 0 else 0}, 'insights': generate_goal_insights(progress_percentage, days_remaining, goal['status'])}

def calculate_goal_statistics(goals):
    """Calculate overall goal statistics"""
    total_goals = len(goals)
    active_goals = len([g for g in goals if g['status'] == 'active'])
    completed_goals = len([g for g in goals if g['status'] == 'completed'])
    progress_percentages = []
    for goal in goals:
        if goal['progress_data']:
            total_progress = sum((entry['value'] for entry in goal['progress_data']))
            progress_percentage = min(total_progress / goal['target_value'] * 100, 100)
            progress_percentages.append(progress_percentage)
    average_progress = sum(progress_percentages) / len(progress_percentages) if progress_percentages else 0
    priority_stats = {}
    for goal in goals:
        priority = goal['priority']
        priority_stats[priority] = priority_stats.get(priority, 0) + 1
    category_stats = {}
    for goal in goals:
        category = goal['category']
        category_stats[category] = category_stats.get(category, 0) + 1
    return {'total_goals': total_goals, 'active_goals': active_goals, 'completed_goals': completed_goals, 'completion_rate': completed_goals / total_goals * 100 if total_goals > 0 else 0, 'average_progress': round(average_progress, 1), 'priority_stats': priority_stats, 'category_stats': category_stats}

def generate_goal_insights(progress_percentage, days_remaining, status):
    """Generate insights based on goal progress"""
    insights = []
    if status == 'completed':
        insights.append("Congratulations! You've achieved this goal!")
    elif progress_percentage >= 80:
        insights.append("Almost there! You're in the final stretch.")
    elif progress_percentage >= 50:
        insights.append("Great progress! You're halfway to your goal.")
    elif progress_percentage >= 25:
        insights.append('Good start! Keep building momentum.')
    else:
        insights.append('Just getting started. Every step counts!')
    if days_remaining is not None:
        if days_remaining < 0:
            insights.append('This goal is overdue. Consider adjusting the deadline.')
        elif days_remaining <= 7:
            insights.append('Deadline approaching! Focus on making progress.')
        elif days_remaining <= 30:
            insights.append('Good time remaining. Stay consistent with your efforts.')
    return insights