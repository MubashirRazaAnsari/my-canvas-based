import os
import re
import ast
from tool_registry import TOOL_REGISTRY

# Paths
BACKEND_ROOT = os.path.dirname(os.path.abspath(__file__))
FRONTEND_COMPONENTS_DIR = os.path.abspath(os.path.join(BACKEND_ROOT, '..', 'frontend', 'src', 'components', 'tool-outputs'))

def extract_python_return_keys(file_path):
    """
    Parses a Python file to find the dictionary keys returned by run_tool.
    This is a heuristic and might not catch dynamic keys.
    """
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
            
        # Simplistic approach: find the return statement in run_tool
        # Better approach: AST parsing
        tree = ast.parse(content)
        keys = set()
        
        for node in ast.walk(tree):
            if isinstance(node, ast.FunctionDef) and node.name == 'run_tool':
                for subnode in ast.walk(node):
                    if isinstance(subnode, ast.Return):
                        if isinstance(subnode.value, ast.Dict):
                            for key in subnode.value.keys:
                                if isinstance(key, ast.Constant): # Python 3.8+
                                    keys.add(key.value)
                                elif isinstance(key, ast.Str): # Older Python
                                    keys.add(key.s)
        return keys
    except Exception as e:
        return set()

def extract_js_access_props(tool_slug):
    """
    Scans the frontend component directory for a file matching the tool slug
    and looks for 'result.prop' or 'stats.prop' usages.
    """
    # 1. Component naming convention: 'text_summarizer' -> 'TextSummarizerOutput.js'
    # We might need to look at index.js or just search recursively.
    
    pascal_case = ''.join(x.title() for x in tool_slug.split('_')) + 'Output.js'
    
    found_path = None
    for root, dirs, files in os.walk(FRONTEND_COMPONENTS_DIR):
        if pascal_case in files:
            found_path = os.path.join(root, pascal_case)
            break
            
    if not found_path:
        return None, set()
        
    accessed_props = set()
    try:
        with open(found_path, 'r', encoding='utf-8') as f:
            content = f.read()
            
        # Regex to find result.something or safeResult.something
        # Matches: result.xyz, safeResult.xyz
        matches = re.findall(r'(?:result|safeResult)(?:\.|\[["\'])(\w+)', content)
        accessed_props.update(matches)
        
        # Check for destructured props if common pattern used
        # const { summary, statistics } = result;
        # This is harder to regex reliably without a JS parser.
        
    except Exception:
        pass
        
    return found_path, accessed_props

def main():
    print("=" * 60)
    print("AI TOOL HUB - ALIGNMENT AUDIT")
    print("=" * 60)
    print(f"{'TOOL':<30} | {'STATUS':<10} | {'DETAILS'}")
    print("-" * 60)
    
    for tool_name, (category, module_path_dot) in TOOL_REGISTRY.items():
        # Resolve Python Path
        # tools.document.pdf_converter -> tools/document/pdf_converter.py
        rel_path = module_path_dot.replace('.', '/') + '.py'
        py_path = os.path.join(BACKEND_ROOT, rel_path)
        
        if not os.path.exists(py_path):
            print(f"{tool_name:<30} | MISSING    | Python file not found")
            continue
            
        # Get Python Keys
        returned_keys = extract_python_return_keys(py_path)
        
        # Get JS Props
        js_path, accessed_props = extract_js_access_props(tool_name)
        
        if not js_path:
             # Try generic match? No, let's just mark missing
             print(f"{tool_name:<30} | NO COMP    | Frontend component not found")
             continue
             
        # Analyze Mismatch
        # We check if 'accessed_props' are present in 'returned_keys'
        # Note: Frontend often accesses nested keys (statistics.word_count), our basic script 
        # only catches top-level returns. So we filter for top-level access.
        
        missing_keys = []
        for prop in accessed_props:
            # Ignore standard React stuff or common internal vars if any
            if prop in ['success', 'message', 'download_url', 'filename']:
                continue
            if prop not in returned_keys:
                missing_keys.append(prop)
                
        if missing_keys:
             print(f"{tool_name:<30} | WARNING    | Frontend uses {missing_keys} but Backend might not return them (Top-Level Check)")
        else:
             print(f"{tool_name:<30} | OK         | Alignment looks good")

if __name__ == "__main__":
    main()
