# DevOps Intern Assignment - Test Service
#
# Design decision: python:3.9-slim for smaller image than full python:3.9.
#
# Assumption: requests is the HTTP client; no other dependencies needed for tests.
FROM python:3.9-slim

# Install requests for HTTP calls
RUN pip install --no-cache-dir requests

# Copy test script
COPY test_script.py /test_script.py

# Run tests on startup
ENTRYPOINT ["python", "/test_script.py"]
