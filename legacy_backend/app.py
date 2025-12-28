from flask import Flask, request, jsonify, send_file
from flask_cors import CORS
import importlib
import os
import uuid
from datetime import datetime
import logging
from tool_registry import get_tool_module_path, get_tool_category, get_all_tools, get_tool_list
from models import db
from auth_api import auth_bp
from subscription_api import subscription_bp
from dashboard_api import dashboard_bp
from auth import token_required

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)
CORS(app, origins=['http://localhost:3000', 'https://aitoolhub.vercel.app'])

# Database configuration
basedir = os.path.abspath(os.path.dirname(__file__))
app.config['SQLALCHEMY_DATABASE_URI'] = os.getenv('DATABASE_URL', f'sqlite:///{os.path.join(basedir, "aitoolhub.db")}')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['JWT_SECRET'] = os.getenv('JWT_SECRET', 'your-secret-key-change-in-production')

# Configure file upload limits and timeouts
app.config['MAX_CONTENT_LENGTH'] = 500 * 1024 * 1024  # 500MB max file size
app.config['PERMANENT_SESSION_LIFETIME'] = 30  # 30 seconds timeout

# Initialize database
db.init_app(app)

# Register blueprints
app.register_blueprint(auth_bp)
app.register_blueprint(subscription_bp)
app.register_blueprint(dashboard_bp)

# Create necessary directories
os.makedirs('static', exist_ok=True)
os.makedirs('uploads', exist_ok=True)

# Initialize database tables
with app.app_context():
    db.create_all()

@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "version": "1.0.0"
    })

@app.route('/uploads/<filename>')
def uploaded_file(filename):
    """Serve uploaded files"""
    try:
        # Check if it's an HTML file for preview
        if filename.endswith('.html'):
            return send_file(os.path.join('uploads', filename), mimetype='text/html')
        else:
            return send_file(os.path.join('uploads', filename), as_attachment=True)
    except Exception as e:
        logger.error(f"Error serving file {filename}: {str(e)}")
        return jsonify({"error": "File not found"}), 404

@app.route('/download/<filename>')
def download_file(filename):
    """Download uploaded files"""
    try:
        return send_file(os.path.join('uploads', filename), as_attachment=True)
    except Exception as e:
        logger.error(f"Error downloading file {filename}: {str(e)}")
        return jsonify({"error": "File not found"}), 404

@app.route('/api/tools', methods=['GET'])
def list_tools():
    """List all available tools organized by category"""
    try:
        tools_by_category = get_all_tools()
        
        # Create tool list with category information
        tools = []
        for category, tool_names in tools_by_category.items():
            for tool_name in tool_names:
                # Get tool info from registry or use defaults
                tool_info = {
                    "name": tool_name.replace('_', ' ').title(),
                    "slug": tool_name,
                    "category": category.title(),
                    "description": f"{category.title()} tool: {tool_name.replace('_', ' ')}",
                    "icon": get_category_icon(category)
                }
                tools.append(tool_info)
        
        return jsonify({
            "tools": tools,
            "categories": list(tools_by_category.keys()),
            "total_tools": len(tools)
        })
    except Exception as e:
        logger.error(f"Error listing tools: {str(e)}")
        return jsonify({"error": str(e)}), 500

def get_category_icon(category):
    """Get icon for category"""
    icons = {
        'document': '📄',
        'image': '🖼️',
        'audio': '🎵',
        'video': '🎬',
        'network': '🌐',
        'security': '🔐',
        'data': '📊',
        'email': '📧',
        'web': '🌐',
        'finance': '💰',
        'productivity': '⚡',
        'developer': '🔧',
        'social': '📱',
        'content': '📝',
        'utility': '🛠️'
    }
    return icons.get(category, '🔧')

@app.route('/api/debug', methods=['GET'])
def debug_info():
    """Debug endpoint to check working directory and available modules"""
    try:
        import os
        import glob
        
        current_dir = os.getcwd()
        tools_dir = os.path.join(current_dir, 'tools')
        
        # Get all tools from registry
        all_tools = get_tool_list()
        tools_by_category = get_all_tools()
        
        # Check if tools exist in their new locations
        tool_status = {}
        for tool_name in all_tools:
            module_path = get_tool_module_path(tool_name)
            if module_path:
                try:
                    importlib.import_module(module_path)
                    tool_status[tool_name] = "OK"
                except ImportError as e:
                    tool_status[tool_name] = f"Import Error: {str(e)}"
            else:
                tool_status[tool_name] = "Not in registry"
        
        return jsonify({
            "current_directory": current_dir,
            "tools_directory": tools_dir,
            "tools_directory_exists": os.path.exists(tools_dir),
            "total_tools": len(all_tools),
            "tools_by_category": tools_by_category,
            "tool_status": tool_status,
            "registry_working": True
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/tools/<tool>', methods=['POST'])
def run_tool(tool):
    """Execute a specific tool"""
    try:
        # Try to get user from token (optional for now)
        user = None
        try:
            from auth import token_required
            auth_header = request.headers.get('Authorization', '')
            if auth_header.startswith('Bearer '):
                token = auth_header.split(' ')[1]
                from models import User
                user = User.verify_token(token)
        except:
            pass
        
        if user:
            logger.info(f"Executing tool: {tool} for user: {user.email}")
        else:
            logger.info(f"Executing tool: {tool} for anonymous user")
        
        # Check subscription if required
        # For now, allow free users but log usage
        from models import UsageLog
        import time
        
        start_time = time.time()
        file_size = 0
        
        # Get tool module path from registry
        module_path = get_tool_module_path(tool)
        if not module_path:
            logger.error(f"Tool '{tool}' not found in registry")
            return jsonify({
                "status": "error", 
                "message": f"Tool '{tool}' not found",
                "available_tools": get_tool_list()
            }), 404

        # Calculate file size (safely)
        try:
            logger.info("Accessing request.files for size calculation...")
            if request.files:
                for key, file in request.files.items():
                    logger.info(f"Found file key: {key}, filename: {file.filename}")
                    file.seek(0, os.SEEK_END)
                    file_size += file.tell()
                    file.seek(0)
            logger.info(f"Total upload size calculated: {file_size} bytes")
        except Exception as e:
            logger.error(f"Error calculating file size (non-fatal): {str(e)}")
            # Continue execution even if size calc fails (might be a stream issue)
        
        # Import the tool module
        try:
            logger.info(f"Attempting to import {module_path}")
            module = importlib.import_module(module_path)
            # logger.info(f"Successfully imported {module_path}") # Reduce noise
        except ImportError as e:
            logger.error(f"Failed to import {module_path}: {str(e)}")
            return jsonify({
                "status": "error", 
                "message": f"Tool '{tool}' not found",
                "debug": {
                    "import_error": str(e),
                    "module_path": module_path,
                    "current_dir": os.getcwd()
                }
            }), 404
        
        # Execute the tool
        logger.info(f"Running tool {tool}...")
        result = module.run_tool(request)
        logger.info(f"Tool {tool} finished execution.")
        
        processing_time = time.time() - start_time
        
        # Log usage (only if user is authenticated)
        if user:
            try:
                usage_log = UsageLog(
                    user_id=user.id,
                    tool_name=tool,
                    tool_category=get_tool_category(tool),
                    file_size=file_size,
                    processing_time=processing_time,
                    status='success'
                )
                db.session.add(usage_log)
                db.session.commit()
            except Exception as log_error:
                logger.error(f"Error logging usage: {str(log_error)}")
                # Don't fail the request if logging fails
        
        return jsonify({
            "status": "success", 
            "output": result,
            "tool": tool,
            "category": get_tool_category(tool),
            "timestamp": datetime.now().isoformat()
        })
        
    except Exception as e:
        # Log error usage (only if user is authenticated)
        if user:
            try:
                from models import UsageLog
                usage_log = UsageLog(
                    user_id=user.id,
                    tool_name=tool,
                    tool_category=get_tool_category(tool),
                    status='error',
                    error_message=str(e)
                )
                db.session.add(usage_log)
                db.session.commit()
            except:
                pass
        
        logger.error(f"Error executing tool {tool}: {str(e)}")
        return jsonify({
            "status": "error", 
            "message": str(e),
            "tool": tool
        }), 500

@app.route('/api/download/<filename>')
def download_static_file(filename):
    """Download generated files"""
    try:
        file_path = os.path.join('static', filename)
        if os.path.exists(file_path):
            return send_file(file_path, as_attachment=True)
        else:
            return jsonify({"error": "File not found"}), 404
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.errorhandler(404)
def not_found(error):
    return jsonify({"error": "Endpoint not found"}), 404

@app.errorhandler(413)
def too_large(error):
    return jsonify({"error": "File too large. Maximum size is 50MB."}), 413

@app.errorhandler(500)
def internal_error(error):
    return jsonify({"error": "Internal server error"}), 500

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
