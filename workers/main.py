from fastapi import FastAPI, UploadFile, File, Form, HTTPException, Request
from fastapi.responses import JSONResponse, FileResponse
from typing import List, Optional
import base64
import json
import os
from bridge import run_legacy_tool

from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(title="Stateless Worker API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/health")
def health():
    return {"status": "ok", "version": "2.0.0"}

@app.post("/compile")
async def compile_pipeline(
    request: Request
):
    """
    Stateless Compiler Endpoint.
    Replays the operation log against provided source assets.
    """
    try:
        form = await request.form()
        state_json = form.get('state')
        if not state_json:
            raise HTTPException(status_code=400, detail="Missing 'state' in form")
            
        document_state = json.loads(state_json)
        
        # Prepare files mapping (sourceId -> bytes)
        # Using explicit binding: key is 'file:UUID'
        files_data = {}
        
        # Use multi_items to capture ALL entries, even if keys are slightly different
        for key, value in form.multi_items():
            if "file:" in key:
                # Extract the sourceId (handle potential quoting like "file:uuid")
                source_id = key.split("file:")[1].strip('"') 
                
                print(f"Worker processing part: {key} -> {source_id}, type: {type(value)}")
                
                if hasattr(value, "read"):
                    files_data[source_id] = await value.read()
                elif isinstance(value, (bytes, str)):
                    files_data[source_id] = value if isinstance(value, bytes) else value.encode('utf-8')
            
        from compiler import PipelineCompiler
        compiler = PipelineCompiler(document_state, files_data)
        compiled_pdf_bytes = compiler.compile()
        
        return JSONResponse(content={
            'success': True,
            'file_data': base64.b64encode(compiled_pdf_bytes).decode('utf-8'),
            'file_size': len(compiled_pdf_bytes),
            'filename': f"compiled_{document_state.get('documentId', 'document')}.pdf"
        })
    except Exception as e:
        import traceback
        err_msg = str(e)
        
        # Diagnostic enrichment
        diag_info = {
            'received_files_count': len(files_data),
            'received_source_ids': list(files_data.keys()),
            'all_form_keys': list(form.keys()),
            'error_type': type(e).__name__
        }
        
        return JSONResponse(
            status_code=500,
            content={
                'success': False,
                'message': f'Compilation failed: {err_msg}',
                'diagnostics': diag_info,
                'trace': traceback.format_exc()
            }
        )

@app.get("/download/{filename}")
async def download_file(filename: str):
    """
    Download processed file from temp directory.
    """
    file_path = f'/tmp/{filename}'
    if not os.path.exists(file_path):
        raise HTTPException(status_code=404, detail="File not found")
    
    return FileResponse(
        path=file_path,
        filename=filename,
        media_type='application/octet-stream'
    )

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

