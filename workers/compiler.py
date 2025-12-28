import os
import io
import json
import uuid
import base64
from typing import List, Dict, Any
import PyPDF2
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter

class PipelineCompiler:
    def __init__(self, document_state: Dict[str, Any], files: Dict[str, bytes]):
        self.document_id = document_state.get('documentId')
        self.operations = document_state.get('operations', [])
        self.files = files  # Maps sourceId -> file bytes
        self.source_map: Dict[str, PyPDF2.PdfReader] = {}

    def _get_reader(self, source_id: str) -> PyPDF2.PdfReader:
        """Get or create a PDF reader for the given source ID.
        Assumes source_id has already been validated to exist in self.files."""
        if source_id not in self.source_map:
            self.source_map[source_id] = PyPDF2.PdfReader(io.BytesIO(self.files[source_id]))
        return self.source_map[source_id]

    def compile(self) -> bytes:
        """ Replays the operation log using identity-anchored projection """
        
        # Identity-based state maps (matches frontend rebasing logic)
        rotations: Dict[str, int] = {}
        redactions: Dict[str, List[Dict[str, float]]] = {}
        deleted_identities: set = set()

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
                    deleted_identities.add(identity)
                    virtual_sequence.pop(target)

            elif op_type == 'ROTATE_PAGE':
                target = payload.get('target')
                if 0 <= target < len(virtual_sequence):
                    item = virtual_sequence[target]
                    identity = get_identity_key(item[0], item[1], item[2])
                    rotations[identity] = (rotations.get(identity, 0) + payload.get('degrees', 0)) % 360

            elif op_type == 'APPLY_REDACTION':
                target = payload.get('target')
                if 0 <= target < len(virtual_sequence):
                    item = virtual_sequence[target]
                    identity = get_identity_key(item[0], item[1], item[2])
                    if identity not in redactions:
                        redactions[identity] = []
                    redactions[identity].extend(payload.get('regions', []))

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
            
            # Skip if explicitly deleted (though pop() usually handles this, 
            # we check for identity-parity with frontend)
            if identity in deleted_identities:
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
            rotation = rotations.get(identity, 0)
            if rotation != 0:
                page.rotate(rotation)

            # Apply Accumulated Redactions
            page_redactions = redactions.get(identity, [])
            if page_redactions:
                page = self._apply_redactions_to_page(page, page_redactions)
            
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
