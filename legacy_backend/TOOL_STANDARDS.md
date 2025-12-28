# Tool Development Standards & Integration Guide

This guide defines the standard interface between the Backend (Python) and Frontend (React) for the AI Tool Hub. Following these standards ensures that all tools work consistently and display rich results.

## The Core Philosophy
The Backend exists to serve the Frontend. If the Frontend expects a pie chart, the Backend must return data formatted for a pie chart. Always check the **Frontend Component** first to see what data it needs.

## 1. Standard API Response Structure

Every tool in `backend/tools/` must return a dictionary with the following structure:

```python
def run_tool(request):
    # ... processing logic ...
    
    return {
        # REQUIRED: Status and Feedback
        "success": True,  # Boolean: True for success, False for handled failure
        "message": "Operation completed successfully",  # User-facing message
        
        # REQUIRED (for File Tools): Download Info
        "download_url": f"/api/download/{filename}",
        "filename": filename,
        
        # CORE DATA: The actual result payload
        # Structure this EXACTLY as the frontend component expects
        "data": {
            "summary": "...",
            "keywords": ["..."],
            "colors": ["#fff", "#000"]
        },
        
        # METADATA: Statistics for the UI Cards
        # These populate the "Statistics Panel" in the frontend
        "statistics": {
            "original_size": "2MB",
            "new_size": "1MB",
            "savings": "50%",
            "processing_time": "0.5s"
        },
        
        # DEBUG/EXTRA: Any other tech details
        "meta": {
            "algorithm": "genetic_v2",
            "timestamp": "2024-01-01T00:00:00"
        }
    }
```

## 2. Error Handling Standard

If a tool fails, return a standard error object. Do **not** let the script crash (catch all exceptions).

```python
except Exception as e:
    return {
        "success": False,
        "error": str(e), # Technical error for debugging
        "message": "Failed to process file. Please check if the format is valid." # User-friendly message
    }
```

## 3. Workflow for Fixing/Adding Tools

### Step 1: Check the Frontend Expectation
Go to `frontend/src/components/tool-outputs/<Group>/<ToolName>Output.js`.
Look for `result.X` or `result.data.X`.

**Example:**
```javascript
// Frontend: TextSummarizerOutput.js
const { summary, statistics } = result;
return <div>{statistics.word_count} words</div>
```

### Step 2: Implement the Backend Logic
Ensure your Python script returns keys that match those expectations.

**Example:**
```python
# Backend: text_summarizer.py
return {
    "success": True,
    "summary": "...",        # Matches frontend
    "statistics": { 
        "word_count": 500    # Matches frontend
    }
}
```

## 4. Category-Specific Guidelines

### 📄 Document Tools (PDF, Text)
*   **Must Return**: `download_url`, `filename`
*   **Stats**: `page_count`, `word_count`, `file_size`
*   **Preview**: If possible, return a text preview string.

### 🖼️ Image Tools (Resizer, Converter)
*   **Must Return**: `download_url` (processed image), `original_url` (optional, for comparison)
*   **Stats**: `original_dimensions`, `new_dimensions`, `size_reduction_%`

### 📊 Data Tools (JSON, CSV)
*   **Must Return**: `download_url`
*   **Data**: Return a `preview` list (first 5-10 rows) for the frontend table.
*   **Stats**: `row_count`, `column_count`
*   **Structure**: If generating JSON/Data, wrap it in a dictionary (e.g., `{"json_data": [...]}`) rather than a raw list.

## 5. Deployment Checklist
1.  [ ] Frontend Component exists and imports correctly in `tool-outputs/index.js`.
2.  [ ] Backend Script exists in `backend/tools/<category>/`.
3.  [ ] Tool Registry (`backend/tool_registry.py`) maps the slug to the script.
4.  [ ] **CRITICAL**: The Dictionary Keys returned by Python match the Props used in React.
