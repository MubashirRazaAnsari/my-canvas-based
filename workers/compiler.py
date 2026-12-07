import os
import io
import json
import uuid
import base64
import math
from typing import List, Dict, Any, Optional
import PyPDF2
from reportlab.pdfgen import canvas
from reportlab.lib.utils import ImageReader
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter

class PipelineCompiler:
    def __init__(self, document_state: Dict[str, Any], files: Dict[str, bytes]):
        self.document_id = document_state.get('documentId')
        self.operations = document_state.get('operations', [])
        self.files = files  # Maps sourceId -> file bytes
        self.source_map: Dict[str, PyPDF2.PdfReader] = {}
        # Identity-based state maps
        self.rotations: Dict[str, int] = {}
        self.redactions: Dict[str, List[Dict[str, float]]] = {}
        self.watermarks: Dict[str, List[Dict[str, Any]]] = {}
        self.annotations: Dict[str, List[Dict[str, Any]]] = {}
        self.deleted_identities: Set[str] = set()

    def _get_reader(self, source_id: str) -> PyPDF2.PdfReader:
        """Get or create a PDF reader for the given source ID.
        Assumes source_id has already been validated to exist in self.files."""
        if source_id not in self.source_map:
            self.source_map[source_id] = PyPDF2.PdfReader(io.BytesIO(self.files[source_id]))
        return self.source_map[source_id]

    def compile(self) -> bytes:
        """ Replays the operation log using identity-anchored projection """
        
        # No local maps here, use self

        # The sequence of page identities (sourceId, original_index, virtual_id)
        # Sequence item: (sourceId: str, original_index: int, virtual_id: str)
        virtual_sequence: List[tuple] = []

        def get_identity_key(source_id: str, orig_idx: int, virtual_id: str = None) -> str:
            key = f"{source_id}:{orig_idx}"
            if source_id == 'PROCEDURAL_BLANK' and virtual_id:
                key += f":{virtual_id}"
            return key

        # Pass 1: Operation Replay & Transformation Accumulation
        for op in self.operations:
            op_type = op.get('type')
            payload = op.get('payload', {})
            op_id = op.get('id', str(uuid.uuid4()))

            if op_type == 'MAP_PAGES':
                # Establish/Overload sequence with deterministic virtual IDs
                virtual_sequence = [
                    (item['sourceId'], item['index'], f"vpage-{op_id}-{i}") 
                    for i, item in enumerate(payload.get('sequence', []))
                ]
            
            elif op_type == 'INSERT_BLANK':
                target = payload.get('target', 0)
                v_id = f"blank-{op_id}"
                virtual_sequence.insert(target, ('PROCEDURAL_BLANK', -1, v_id))

            elif op_type == 'DELETE_PAGE':
                target = payload.get('target')
                if 0 <= target < len(virtual_sequence):
                    # Identify what we are deleting to support identity filtering
                    item = virtual_sequence[target]
                    identity = get_identity_key(item[0], item[1], item[2])
                    self.deleted_identities.add(identity)
                    virtual_sequence.pop(target)

            elif op_type == 'ROTATE_PAGE':
                target = payload.get('target')
                if 0 <= target < len(virtual_sequence):
                    item = virtual_sequence[target]
                    identity = get_identity_key(item[0], item[1], item[2])
                    self.rotations[identity] = (self.rotations.get(identity, 0) + payload.get('degrees', 0)) % 360

            elif op_type == 'APPLY_REDACTION':
                target = payload.get('target')
                if 0 <= target < len(virtual_sequence):
                    item = virtual_sequence[target]
                    identity = get_identity_key(item[0], item[1], item[2])
                    if identity not in self.redactions:
                        self.redactions[identity] = []
                    self.redactions[identity].extend(payload.get('regions', []))

            elif op_type == 'APPLY_WATERMARK':
                watermark_config = {
                    'mode': payload.get('mode'),
                    'content': payload.get('content'),
                    'opacity': payload.get('opacity', 1.0),
                    'position': payload.get('position', 'CENTER'),
                    'scale': payload.get('scale', 1.0),
                    'color': payload.get('color', '#000000'),
                    'rotation': payload.get('rotation', 0)
                }
                
                identities = payload.get('pageIdentities', [])
                if identities:
                    for id_spec in identities:
                        key = f"{id_spec['sourceId']}:{id_spec['sourceIndex']}"
                        if key not in self.watermarks:
                            self.watermarks[key] = []
                        self.watermarks[key].append(watermark_config)
                else:
                    targets = payload.get('pages', [])
                    for target in targets:
                        if 0 <= target < len(virtual_sequence):
                            item = virtual_sequence[target]
                            key = get_identity_key(item[0], item[1], item[2])
                            if key not in self.watermarks:
                                self.watermarks[key] = []
                            self.watermarks[key].append(watermark_config)

            elif op_type == 'ADD_TEXT':
                # ADD_TEXT is single-page
                if payload.get('pageIdentity'):
                    identity = get_identity_key(payload['pageIdentity']['sourceId'], payload['pageIdentity']['sourceIndex'])
                else:
                    target = payload.get('target', 0)
                    item = virtual_sequence[target]
                    identity = get_identity_key(item[0], item[1], item[2])
                
                if identity not in self.annotations: self.annotations[identity] = []
                self.annotations[identity].append({
                    'type': 'TEXT',
                    'payload': {
                        'text': payload.get('text'),
                        'fontSize': payload.get('fontSize', 14),
                        'color': payload.get('color', '#000000'),
                        'backgroundColor': payload.get('backgroundColor'),
                        'rect': payload.get('rect')
                    }
                })

            elif op_type == 'ADD_SHAPE':
                if payload.get('pageIdentity'):
                    identity = get_identity_key(payload['pageIdentity']['sourceId'], payload['pageIdentity']['sourceIndex'])
                else:
                    target = payload.get('target', 0)
                    item = virtual_sequence[target]
                    identity = get_identity_key(item[0], item[1], item[2])

                if identity not in self.annotations: self.annotations[identity] = []
                self.annotations[identity].append({
                    'type': 'SHAPE',
                    'payload': {
                        'shape': payload.get('shape'),
                        'rect': payload.get('rect'),
                        'color': payload.get('color', '#000000')
                    }
                })

        # Filter out deleted identities from current virtual sequence
        virtual_sequence = [item for item in virtual_sequence if get_identity_key(item[0], item[1], item[2]) not in self.deleted_identities]

        # Pass 2: Rendering & Assembly
        # Only render pages present in the final sequence that haven't been deleted
        output_pdf = PyPDF2.PdfWriter()
        
        # PRE-FLIGHT VALIDATION: Ensure assets exist for any source_id in the final sequence
        active_sources = set(item[0] for item in virtual_sequence if item[0] != 'PROCEDURAL_BLANK')
        for s_id in active_sources:
            if s_id not in self.files:
                available = list(self.files.keys())
                raise ValueError(f"Source asset {s_id} missing. Available: {available}")

        for s_id, orig_idx, v_id in virtual_sequence:
            identity = get_identity_key(s_id, orig_idx, v_id)
            
            # Skip if explicitly deleted
            if identity in self.deleted_identities:
                continue

            # Load Page
            if s_id == 'PROCEDURAL_BLANK':
                # Default blank dimensions (Letter)
                packet = io.BytesIO()
                can = canvas.Canvas(packet, pagesize=(612, 792))
                can.showPage()
                can.save()
                packet.seek(0)
                blank_reader = PyPDF2.PdfReader(packet)
                page = blank_reader.pages[0]
            else:
                reader = self._get_reader(s_id)
                # Clone the page to prevent mutation side-effects across sequence repeats
                page = reader.pages[orig_idx]

            # Apply Accumulated Rotation
            rotation = self.rotations.get(identity, 0)
            if rotation != 0:
                page.rotate(rotation)

            # Apply Accumulated Redactions
            page_redactions = self.redactions.get(identity, [])
            if page_redactions:
                page = self._apply_redactions_to_page(page, page_redactions)

            # Apply Accumulated Watermarks
            page_watermarks = self.watermarks.get(identity, [])
            if page_watermarks:
                page = self._apply_watermarks_to_page(page, page_watermarks)

            # Apply Accumulated Annotations
            page_annos = self.annotations.get(identity, [])
            if page_annos:
                page = self._apply_annotations_to_page(page, page_annos)
            
            output_pdf.add_page(page)

        output_buffer = io.BytesIO()
        output_pdf.write(output_buffer)
        return output_buffer.getvalue()

    def _apply_redactions_to_page(self, page: PyPDF2.PageObject, regions: List[Dict[str, float]]) -> PyPDF2.PageObject:
        """ Draws black rectangles over the page content """
        packet = io.BytesIO()
        
        # Get dimensions of the page (respecting current rotation)
        width = float(page.mediabox.width)
        height = float(page.mediabox.height)
        
        # If rotated 90 or 270, the dimensions are swapped for the user
        # But reportlab needs the actual page dimensions.
        # However, our percentage coordinates are relative to the "current view".
        # If page.rotate(90) happened, the PDF coordinate system shifts.
        # It's safer to merge BEFORE rotation if coordinates were absolute,
        # but since they are percentages of the VIEW, let's look at 
        # how PyPDF2 handles rotation vs redaction.
        
        can = canvas.Canvas(packet, pagesize=(width, height))
        can.setFillColorRGB(0, 0, 0) # Solid Black
        
        for rect in regions:
            # Percentage coordinates relative to current page dimensions
            rx = (rect['x'] / 100.0) * width
            ry = (1.0 - (rect['y'] / 100.0) - (rect['h'] / 100.0)) * height
            rw = (rect['w'] / 100.0) * width
            rh = (rect['h'] / 100.0) * height
            
            can.rect(rx, ry, rw, rh, fill=1, stroke=0)
        
        can.save()
        packet.seek(0)
        
        overlay_reader = PyPDF2.PdfReader(packet)
        overlay_page = overlay_reader.pages[0]
        page.merge_page(overlay_page)
        
        return page
        
    def _apply_watermarks_to_page(self, page: PyPDF2.PageObject, watermarks: List[Dict[str, Any]]) -> PyPDF2.PageObject:
        """ Overlay watermarks (text/image) on the page """
        packet = io.BytesIO()
        width = float(page.mediabox.width)
        height = float(page.mediabox.height)
        
        can = canvas.Canvas(packet, pagesize=(width, height))
        
        for wm in watermarks:
            mode = wm.get('mode')
            content = wm.get('content')
            opacity = wm.get('opacity', 1.0)
            pos = wm.get('position', 'CENTER')
            scale = wm.get('scale', 1.0)
            color_hex = wm.get('color', '#000000')
            rotation = wm.get('rotation', 0)
            
            can.saveState()
            can.setFillAlpha(opacity)
            
            # Parse Color
            c = colors.HexColor(color_hex)
            can.setFillColor(c)
            
            if mode == 'TEXT':
                # Dynamically size font based on page width
                # 60 pt at 600 width is 10%
                font_size = (width * 0.12) * scale
                can.setFont("Helvetica-Bold", font_size)
                
                if pos == 'CENTER':
                    can.translate(width/2, height/2)
                    can.rotate(-rotation) # Invert to match CSS
                    # Offset by font_size/3 to better center vertically (baseline adjustment)
                    can.drawCentredString(0, -font_size/3, content)
                elif pos == 'TILE':
                    # Complex Tiling with rotation
                    step_x = 240
                    step_y = 160
                    for tx in range(0, int(width) + step_x, step_x):
                        for ty in range(0, int(height) + step_y, step_y):
                            can.saveState()
                            can.translate(tx, ty)
                            can.rotate(-rotation) 
                            can.drawString(0, 0, content)
                            can.restoreState()
                elif isinstance(pos, dict):
                    px = (pos['x'] / 100.0) * width
                    py = (1.0 - (pos['y'] / 100.0)) * height
                    can.translate(px, py)
                    can.rotate(-rotation)
                    can.drawString(0, 0, content)
            
            elif mode == 'IMAGE':
                img_data = None
                if content in self.files:
                    img_data = io.BytesIO(self.files[content])
                elif content.startswith('data:image'):
                    header, encoded = content.split(",", 1)
                    img_data = io.BytesIO(base64.b64decode(encoded))
                
                if img_data:
                    img = ImageReader(img_data)
                    iw, ih = img.getSize()
                    
                    # Scale relative to page width (30% of width by default)
                    target_w = (width * 0.4) * scale
                    target_h = (ih / iw) * target_w
                    
                    if pos == 'CENTER':
                        can.translate(width/2, height/2)
                        can.rotate(-rotation)
                        can.drawImage(img, -target_w/2, -target_h/2, width=target_w, height=target_h, mask='auto')
                    elif isinstance(pos, dict):
                        px = (pos['x'] / 100.0) * width
                        py = (1.0 - (pos['y'] / 100.0)) * height
                        can.translate(px, py)
                        can.rotate(-rotation)
                        can.drawImage(img, 0, 0, width=target_w, height=target_h, mask='auto')
            
            can.restoreState()
            
        can.save()
        packet.seek(0)
        
        overlay_reader = PyPDF2.PdfReader(packet)
        overlay_page = overlay_reader.pages[0]
        page.merge_page(overlay_page)
        
        return page

    def _apply_annotations_to_page(self, page: PyPDF2.PageObject, annotations: List[Dict[str, Any]]) -> PyPDF2.PageObject:
        """ Overlay text/shape annotations on the page """
        packet = io.BytesIO()
        width = float(page.mediabox.width)
        height = float(page.mediabox.height)
        
        can = canvas.Canvas(packet, pagesize=(width, height))
        
        for anno in annotations:
            type = anno['type']
            payload = anno['payload']
            rect = payload['rect']
            color_hex = payload.get('color', '#000000')
            
            can.saveState()
            
            # Parse Color
            c = colors.HexColor(color_hex)
            
            # Coordinates
            rx = (rect['x'] / 100.0) * width
            ry = (1.0 - (rect['y'] / 100.0) - (rect['h'] / 100.0)) * height
            rw = (rect['w'] / 100.0) * width
            rh = (rect['h'] / 100.0) * height
            
            if type == 'TEXT':
                background_hex = payload.get('backgroundColor')
                if background_hex:
                    can.setFillColor(colors.HexColor(background_hex))
                    can.rect(rx, ry, rw, rh, fill=1, stroke=0)
                can.setFillColor(c)
                # Approximate vertical baseline adjustment for text in box
                font_size = payload.get('fontSize', 14)
                can.setFont("Helvetica-Bold", font_size)
                # ry in reportlab is bottom-left
                # Our rect['y'] is top-left.
                # So ry is already the bottom of the box.
                # We draw the text at ry + small offset or just ry if we want it at bottom of box.
                # Let's align to the top of the box for consistency with UI
                ty = (1.0 - (rect['y'] / 100.0)) * height - font_size
                can.drawString(rx, ty, payload.get('text', ''))
            
            elif type == 'SHAPE':
                shape = payload.get('shape')
                if shape == 'HIGHLIGHT':
                    can.setFillColor(c, alpha=0.3)
                    can.rect(rx, ry, rw, rh, fill=1, stroke=0)
                elif shape == 'RECT':
                    can.setStrokeColor(c)
                    can.setLineWidth(2)
                    can.rect(rx, ry, rw, rh, fill=0, stroke=1)
                elif shape == 'CIRCLE':
                    can.setStrokeColor(c)
                    can.setLineWidth(2)
                    can.ellipse(rx, ry, rx + rw, ry + rh)
                elif shape == 'ARROW':
                    can.setStrokeColor(c)
                    can.setFillColor(c)
                    can.setLineWidth(2)
                    
                    # Line from top-left to bottom-right of the rect
                    x1, y1 = rx, ry + rh
                    x2, y2 = rx + rw, ry
                    
                    can.line(x1, y1, x2, y2)
                    
                    # Arrow Head
                    angle = math.atan2(y2 - y1, x2 - x1)
                    head_size = 10
                    
                    can.saveState()
                    can.translate(x2, y2)
                    can.rotate(math.degrees(angle))
                    
                    p = can.beginPath()
                    p.moveTo(0, 0)
                    p.lineTo(-head_size, head_size / 2)
                    p.lineTo(-head_size, -head_size / 2)
                    p.close()
                    can.drawPath(p, fill=1, stroke=0)
                    can.restoreState()
            
            can.restoreState()
            
        can.save()
        packet.seek(0)
        
        overlay_reader = PyPDF2.PdfReader(packet)
        overlay_page = overlay_reader.pages[0]
        page.merge_page(overlay_page)
        
        return page
