#!/usr/bin/env python3
"""
DevOps Intern Assignment - Nginx Test Script

Verifies HTTP/HTTPS responses and rate limiting behavior.
Exits with 1 if any test fails, 0 on success.

Design: Python + requests for simplicity; one assert per test for clarity.
Assumption: Hostname "nginx" is the Docker Compose service name (resolved via
    default network DNS).
"""
import sys
import requests
from requests.exceptions import RequestException
import urllib3

# Trade-off: verify=False accepts self-signed cert; suitable for tests.
# Production would use CA-validated certs and verify=True.
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

NGINX_HOST = "nginx"
EXPECTED_CONTENT = "DevOps Intern Assignment"

# Session with verify=False for HTTPS (self-signed cert)
SESSION = requests.Session()
SESSION.verify = False


def test_http_8080_status():
    """Server 1 HTTP: expect 200."""
    r = SESSION.get(f"http://{NGINX_HOST}:8080/", timeout=5)
    assert r.status_code == 200, f"Expected 200, got {r.status_code}"
    print("PASS: HTTP 8080 returns 200")


def test_http_8080_content():
    """Server 1 HTTP: expect custom HTML content."""
    r = SESSION.get(f"http://{NGINX_HOST}:8080/", timeout=5)
    assert EXPECTED_CONTENT in r.text, f"Expected '{EXPECTED_CONTENT}' in response"
    print("PASS: HTTP 8080 returns expected content")


def test_http_8081():
    """Server 2 HTTP: expect 500."""
    r = SESSION.get(f"http://{NGINX_HOST}:8081/", timeout=5)
    assert r.status_code == 500, f"Expected 500, got {r.status_code}"
    print("PASS: HTTP 8081 returns 500")


def test_https_8443_status():
    """Server 1 HTTPS: expect 200."""
    r = SESSION.get(f"https://{NGINX_HOST}:8443/", timeout=5)
    assert r.status_code == 200, f"Expected 200, got {r.status_code}"
    print("PASS: HTTPS 8443 returns 200")


def test_https_8443_content():
    """Server 1 HTTPS: expect custom HTML content."""
    r = SESSION.get(f"https://{NGINX_HOST}:8443/", timeout=5)
    assert EXPECTED_CONTENT in r.text, f"Expected '{EXPECTED_CONTENT}' in response"
    print("PASS: HTTPS 8443 returns expected content")


def test_https_8444():
    """Server 2 HTTPS: expect 500."""
    r = SESSION.get(f"https://{NGINX_HOST}:8444/", timeout=5)
    assert r.status_code == 500, f"Expected 500, got {r.status_code}"
    print("PASS: HTTPS 8444 returns 500")


def test_rate_limiting():
    """
    Send 10+ rapid requests; expect at least one 503 when limit exceeded (5 req/s).
    Design: 12 requests sent as fast as possible to exceed 5 req/s; retry with 20
    if timing/CPU doesn't hit limit on first pass.
    """
    url = f"http://{NGINX_HOST}:8080/"
    responses = []
    # Send 12 requests as fast as possible to exceed 5 req/s
    for _ in range(12):
        try:
            r = SESSION.get(url, timeout=2)
            responses.append(r.status_code)
        except RequestException as e:
            print(f"Request failed: {e}")
            responses.append(None)
    if 503 in responses:
        print("PASS: Rate limiting works (received 503 as expected)")
        return
    # Fallback: retry with 20 requests if timing/CPU didn't hit limit
    responses = []
    for _ in range(20):
        try:
            r = SESSION.get(url, timeout=2)
            responses.append(r.status_code)
        except RequestException:
            pass
    assert 503 in responses, (
        f"Expected at least one 503 from rate limiting, got: {responses}"
    )
    print("PASS: Rate limiting works (received 503 as expected)")


def main():
    try:
        test_http_8080_status()
        test_http_8080_content()
        test_http_8081()
        test_https_8443_status()
        test_https_8443_content()
        test_https_8444()
        test_rate_limiting()
        print("\nAll tests passed.")
        sys.exit(0)
    except AssertionError as e:
        print(f"\nFAIL: {e}", file=sys.stderr)
        sys.exit(1)
    except RequestException as e:
        print(f"\nERROR: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
