import os
import re
import ast
from tool_registry import TOOL_REGISTRY

# Paths
BACKEND_ROOT = os.path.dirname(os.path.abspath(__file__))
FRONTEND_COMPONENTS_DIR = os.path.abspath(os.path.join(BACKEND_ROOT, '..', 'frontend', 'src', 'components', 'tool-outputs'))

def get_frontend_expected_keys(tool_slug):
    """
    Scans the frontend component to find what props are accessed (e.g., result.summary).
    """
    pascal_case = ''.join(x.title() for x in tool_slug.split('_')) + 'Output.js'
    
    found_path = None
    for root, dirs, files in os.walk(FRONTEND_COMPONENTS_DIR):
        if pascal_case in files:
            found_path = os.path.join(root, pascal_case)
            break
            
    if not found_path:
        return set()
        
    expected_keys = set()
    try:
        with open(found_path, 'r', encoding='utf-8') as f:
            content = f.read()
            # Find usage of result.key, safeResult.key, or const { key } = result
            matches = re.findall(r'(?:result|safeResult)(?:\.|\[["\'])(\w+)', content)
            expected_keys.update(matches)
            
            # Simple destructuring detection: const { a, b } = result
            destructuring = re.search(r'const\s+\{([^}]+)\}\s*=\s*(?:result|safeResult)', content)
            if destructuring:
                props = [p.strip().split(':')[0] for p in destructuring.group(1).split(',')]
                expected_keys.update(props)
                
    except Exception:
        pass
        
    # Remove generic keys
    expected_keys.discard('success')
    expected_keys.discard('message')
    expected_keys.discard('error')
    expected_keys.discard('download_url')
    expected_keys.discard('filename')
    
    return expected_keys

class ReturnFixer(ast.NodeTransformer):
    def __init__(self, missing_keys, available_locals):
        self.missing_keys = missing_keys
        self.available_locals = available_locals
        self.fixed = False

    def visit_FunctionDef(self, node):
        if node.name == 'run_tool':
            self.generic_visit(node)
        return node

    def visit_Return(self, node):
        # We only modify the return statement if it returns a Dict
        if isinstance(node.value, ast.Dict) and not self.fixed:
            existing_keys = {k.value if hasattr(k, 'value') else k.s for k in node.value.keys}
            
            for key in self.missing_keys:
                if key not in existing_keys:
                    # Determine value for the new key
                    if key in self.available_locals:
                        # Use the local variable if it exists
                        val_node = ast.Name(id=key, ctx=ast.Load())
                        print(f"  -> Auto-mapping local variable '{key}' to return key '{key}'")
                    else:
                        # Create a placeholder
                        val_node = ast.Constant(value="FIX_ME_AUTOMATED_PLACEHOLDER")
                        print(f"  -> Adding placeholder for missing key '{key}'")

                    node.value.keys.append(ast.Constant(value=key))
                    node.value.values.append(val_node)
            
            self.fixed = True
        return node

def analyze_locals(code_content):
    """
    Rudimentary check for variable assignments in the code.
    """
    tree = ast.parse(code_content)
    locals_found = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Assign):
            for target in node.targets:
                if isinstance(target, ast.Name):
                    locals_found.add(target.id)
    return locals_found

def fix_tool(tool_name, py_path):
    print(f"\nProcessing {tool_name}...")
    
    # 1. Get Frontend Expectations
    expected_keys = get_frontend_expected_keys(tool_name)
    if not expected_keys:
        print("  No frontend requirements found (or component missing). Skipping.")
        return

    # 2. Analyze Backend Code
    with open(py_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Get local variables defined in the script (heuristically)
    available_locals = analyze_locals(content)
    
    # 3. Apply Transformations
    tree = ast.parse(content)
    fixer = ReturnFixer(expected_keys, available_locals)
    new_tree = fixer.visit(tree)
    
    if fixer.fixed:
        # 4. Write Back (using ast.unparse if available, else standard write)
        # Note: ast.unparse (Py3.9+) destroys comments. 
        # For production use, we'd use 'libcst' or 'redbaron' to preserve formatting.
        # For this demo, we will accept reformatting but warn user.
        
        try:
            # Try to format nicely
            if hasattr(ast, 'unparse'):
                 new_content = ast.unparse(new_tree)
                 
                 # Basic cleanup of unparse formatting
                 with open(py_path, 'w', encoding='utf-8') as f:
                     f.write(new_content)
                 print(f"  [SUCCESS] Updated {py_path}")
            else:
                 print("  [ERROR] Python 3.9+ required for AST unparsing. logic skipped.")
        except Exception as e:
            print(f"  [ERROR] Writing file failed: {e}")
    else:
        print("  No changes needed.")

def main():
    print("=" * 60)
    print("AUTO-FIX TOOL OUTPUTS")
    print("=" * 60)
    
    for tool_name, (category, module_path_dot) in TOOL_REGISTRY.items():
        rel_path = module_path_dot.replace('.', '/') + '.py'
        py_path = os.path.join(BACKEND_ROOT, rel_path)
        
        if os.path.exists(py_path):
            try:
                fix_tool(tool_name, py_path)
            except Exception as e:
                print(f"Failed to fix {tool_name}: {e}")

if __name__ == "__main__":
    main()
