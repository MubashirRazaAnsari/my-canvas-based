import os
import uuid
from datetime import datetime, timedelta
import json
import random
import string

def run_tool(request):
    """Task manager - Create and manage tasks with priorities and deadlines"""
    try:
        action = request.form.get('action', 'create')
        task_data = request.form.get('task_data', '{}')
        try:
            tasks = json.loads(task_data) if task_data else []
        except json.JSONDecodeError:
            return {'error': 'Invalid task data format', 'task': 'FIX_ME_AUTOMATED_PLACEHOLDER', 'tasks': tasks, 'statistics': 'FIX_ME_AUTOMATED_PLACEHOLDER'}
        if action == 'create':
            title = request.form.get('title', '').strip()
            description = request.form.get('description', '').strip()
            priority = request.form.get('priority', 'medium')
            category = request.form.get('category', 'general')
            due_date = request.form.get('due_date', '')
            tags = request.form.get('tags', '').strip()
            if not title:
                return {'error': 'Task title is required'}
            if priority not in ['low', 'medium', 'high', 'urgent']:
                return {'error': 'Invalid priority level'}
            new_task = {'id': str(uuid.uuid4()), 'title': title, 'description': description, 'priority': priority, 'category': category, 'due_date': due_date, 'tags': [tag.strip() for tag in tags.split(',') if tag.strip()], 'status': 'pending', 'created_at': datetime.now().isoformat(), 'updated_at': datetime.now().isoformat()}
            tasks.append(new_task)
            return {'success': True, 'message': f"Task '{title}' created successfully", 'task': new_task, 'tasks': tasks, 'statistics': calculate_task_statistics(tasks)}
        elif action == 'update':
            task_id = request.form.get('task_id', '')
            if not task_id:
                return {'error': 'Task ID is required'}
            task_found = False
            for task in tasks:
                if task['id'] == task_id:
                    task['title'] = request.form.get('title', task['title'])
                    task['description'] = request.form.get('description', task['description'])
                    task['priority'] = request.form.get('priority', task['priority'])
                    task['category'] = request.form.get('category', task['category'])
                    task['due_date'] = request.form.get('due_date', task['due_date'])
                    task['updated_at'] = datetime.now().isoformat()
                    task_found = True
                    break
            if not task_found:
                return {'error': 'Task not found'}
            return {'success': True, 'message': 'Task updated successfully', 'tasks': tasks, 'statistics': calculate_task_statistics(tasks)}
        elif action == 'complete':
            task_id = request.form.get('task_id', '')
            if not task_id:
                return {'error': 'Task ID is required'}
            task_found = False
            for task in tasks:
                if task['id'] == task_id:
                    task['status'] = 'completed'
                    task['completed_at'] = datetime.now().isoformat()
                    task['updated_at'] = datetime.now().isoformat()
                    task_found = True
                    break
            if not task_found:
                return {'error': 'Task not found'}
            return {'success': True, 'message': 'Task marked as completed', 'tasks': tasks, 'statistics': calculate_task_statistics(tasks)}
        elif action == 'list':
            status_filter = request.form.get('status_filter', 'all')
            priority_filter = request.form.get('priority_filter', 'all')
            category_filter = request.form.get('category_filter', 'all')
            filtered_tasks = tasks
            if status_filter != 'all':
                filtered_tasks = [t for t in filtered_tasks if t['status'] == status_filter]
            if priority_filter != 'all':
                filtered_tasks = [t for t in filtered_tasks if t['priority'] == priority_filter]
            if category_filter != 'all':
                filtered_tasks = [t for t in filtered_tasks if t['category'] == category_filter]
            priority_order = {'urgent': 4, 'high': 3, 'medium': 2, 'low': 1}
            filtered_tasks.sort(key=lambda x: (priority_order.get(x['priority'], 0), x['due_date'] if x['due_date'] else '9999-12-31'), reverse=True)
            return {'success': True, 'message': f'Found {len(filtered_tasks)} tasks', 'tasks': filtered_tasks, 'statistics': calculate_task_statistics(tasks), 'filters': {'status': status_filter, 'priority': priority_filter, 'category': category_filter}}
        else:
            return {'error': 'Invalid action'}
    except Exception as e:
        return {'error': f'Task management failed: {str(e)}'}

def calculate_task_statistics(tasks):
    """Calculate task statistics"""
    total_tasks = len(tasks)
    pending_tasks = len([t for t in tasks if t['status'] == 'pending'])
    completed_tasks = len([t for t in tasks if t['status'] == 'completed'])
    priority_stats = {}
    for task in tasks:
        priority = task['priority']
        priority_stats[priority] = priority_stats.get(priority, 0) + 1
    category_stats = {}
    for task in tasks:
        category = task['category']
        category_stats[category] = category_stats.get(category, 0) + 1
    overdue_tasks = 0
    today = datetime.now().date()
    for task in tasks:
        if task['status'] == 'pending' and task['due_date']:
            try:
                due_date = datetime.fromisoformat(task['due_date']).date()
                if due_date < today:
                    overdue_tasks += 1
            except:
                pass
    return {'total_tasks': total_tasks, 'pending_tasks': pending_tasks, 'completed_tasks': completed_tasks, 'completion_rate': round(completed_tasks / total_tasks * 100, 1) if total_tasks > 0 else 0, 'priority_stats': priority_stats, 'category_stats': category_stats, 'overdue_tasks': overdue_tasks}