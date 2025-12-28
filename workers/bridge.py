import importlib
import sys
import os
from io import BytesIO

# Add legacy_backend to path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

class MockRequest:
    def __init__(self, files, form=None):
        self.files = MockFiles(files)
        self.form = form or {}

class MockFiles:
    def __init__(self, files):
        self._files = files
    
    def getlist(self, key):
        return self._files.get(key, [])
    
    def __getitem__(self, key):
        return self._files[key][0] if key in self._files else None
    
    def __contains__(self, key):
        return key in self._files

class MockFile:
    def __init__(self, name, content):
        self.filename = name
        self.stream = BytesIO(content)
        self.content_type = 'application/octet-stream'
    
    def seek(self, offset, whence=0):
        return self.stream.seek(offset, whence)
    
    def read(self, size=-1):
        return self.stream.read(size)
    
    def tell(self):
        return self.stream.tell()
    
    def save(self, path):
        # Ensure directory exists
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, 'wb') as f:
            self.stream.seek(0)
            f.write(self.stream.read())

def run_legacy_tool(module_path, files_data, form_data=None):
    """
    Dynamically imports and runs a legacy tool.
    :param module_path: e.g. "document.pdf_merger"
    :param files_data: dict of {key: [ (name, content_bytes) ]}
    """
    try:
        full_module_name = f"legacy_backend.tools.{module_path}"
        module = importlib.import_module(full_module_name)
        
        # Prepare mock files
        prepared_files = {}
        for key, items in files_data.items():
            prepared_files[key] = [MockFile(name, content) for name, content in items]
            
        request = MockRequest(prepared_files, form_data)
        
        # Execute
        result = module.run_tool(request)
        return result
    except Exception as e:
        return {"success": False, "error": str(e)}
