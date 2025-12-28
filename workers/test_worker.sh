#!/bin/bash

# Test script for worker connection
echo "==================================="
echo "Worker Connection Test"
echo "==================================="

# Check if worker is running
echo -e "\n1. Testing worker health endpoint..."
curl -s http://localhost:8000/health | jq '.' || echo "❌ Worker not responding on port 8000"

# Test file upload
echo -e "\n2. Testing file processing endpoint..."
echo "Creating test file..."
echo "This is a test file" > /tmp/test.txt

# Test the process endpoint
curl -X POST http://localhost:8000/process \
  -F "tool_path=document.text_to_pdf" \
  -F "files=@/tmp/test.txt" \
  -F "options={}" \
  | jq '.' || echo "❌ Process endpoint failed"

echo -e "\n==================================="
echo "Test Complete"
echo "==================================="
