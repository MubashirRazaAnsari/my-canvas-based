from PIL import Image
import os
import uuid
from datetime import datetime

def run_tool(request):
    """Convert multiple images into a single PDF"""
    try:
        if 'files' not in request.files:
            return {"error": "No files provided"}
        
        files = request.files.getlist('files')
        if not files or all(f.filename == '' for f in files):
            return {"error": "No files selected"}
        
        # Get parameters
        page_size = request.form.get('page_size', 'A4')
        orientation = request.form.get('orientation', 'portrait')
        quality = request.form.get('quality', 95, type=int)
        fit_mode = request.form.get('fit_mode', 'fit')
        
        # Validate parameters
        if quality < 1 or quality > 100:
            return {"error": "Quality must be between 1 and 100"}
        
        # Generate output filename
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        unique_id = str(uuid.uuid4())[:8]
        output_filename = f"images_to_pdf_{timestamp}_{unique_id}.pdf"
        output_path = os.path.join('static', output_filename)
        
        # Process images
        processed_images = []
        total_size = 0
        
        for i, file in enumerate(files):
            if file.filename == '':
                continue
                
            try:
                # Open image
                with Image.open(file) as img:
                    # Convert to RGB if necessary
                    if img.mode in ('RGBA', 'LA', 'P'):
                        # Create white background for transparency
                        background = Image.new('RGB', img.size, (255, 255, 255))
                        if img.mode == 'P':
                            img = img.convert('RGBA')
                        background.paste(img, mask=img.split()[-1] if img.mode == 'RGBA' else None)
                        img = background
                    elif img.mode != 'RGB':
                        img = img.convert('RGB')
                    
                    # Resize image based on page size and fit mode
                    img = resize_image_for_pdf(img, page_size, orientation, fit_mode)
                    
                    processed_images.append(img)
                    total_size += img.size[0] * img.size[1]
                    
            except Exception as e:
                return {"error": f"Error processing image {file.filename}: {str(e)}"}
        
        if not processed_images:
            return {"error": "No valid images found"}
        
        # Create PDF
        try:
            processed_images[0].save(
                output_path,
                'PDF',
                save_all=True,
                append_images=processed_images[1:],
                quality=quality,
                optimize=True
            )
        except Exception as e:
            return {"error": f"PDF creation failed: {str(e)}"}
        
        # Get file size
        pdf_size = os.path.getsize(output_path)
        
        return {
            "success": True,
            "message": f"Successfully converted {len(processed_images)} images to PDF",
            "download_url": f"/api/download/{output_filename}",
            "filename": output_filename,
            "conversion_details": {
                "images_processed": len(processed_images),
                "page_size": page_size,
                "orientation": orientation,
                "fit_mode": fit_mode,
                "quality": quality
            },
            "statistics": {
                "total_images": len(processed_images),
                "pdf_size_bytes": pdf_size,
                "pdf_size_formatted": format_file_size(pdf_size),
                "average_image_size": total_size // len(processed_images) if processed_images else 0
            }
        }
    
    except Exception as e:
        return {"error": f"Image to PDF conversion failed: {str(e)}"}

def resize_image_for_pdf(img, page_size, orientation, fit_mode):
    """Resize image to fit PDF page size"""
    # Define page sizes in pixels (at 300 DPI)
    page_sizes = {
        'A4': (2480, 3508) if orientation == 'portrait' else (3508, 2480),
        'Letter': (2550, 3300) if orientation == 'portrait' else (3300, 2550),
        'Legal': (2550, 4200) if orientation == 'portrait' else (4200, 2550),
        'A3': (3508, 4961) if orientation == 'portrait' else (4961, 3508),
        'A5': (1748, 2480) if orientation == 'portrait' else (2480, 1748)
    }
    
    page_width, page_height = page_sizes.get(page_size, page_sizes['A4'])
    
    if fit_mode == 'fit':
        # Fit image within page bounds while maintaining aspect ratio
        img.thumbnail((page_width, page_height), Image.Resampling.LANCZOS)
    elif fit_mode == 'fill':
        # Fill entire page, may crop image
        img = img.resize((page_width, page_height), Image.Resampling.LANCZOS)
    elif fit_mode == 'stretch':
        # Stretch image to fill page exactly
        img = img.resize((page_width, page_height), Image.Resampling.LANCZOS)
    
    return img

def format_file_size(size_bytes):
    """Format file size in human readable format"""
    if size_bytes == 0:
        return "0 B"
    
    size_names = ["B", "KB", "MB", "GB", "TB"]
    i = 0
    while size_bytes >= 1024 and i < len(size_names) - 1:
        size_bytes /= 1024.0
        i += 1
    
    return f"{size_bytes:.1f} {size_names[i]}"
