# DevOps Intern Assignment Rome Rachlin

A containerized setup with Nginx (custom HTML + error responses, HTTPS, rate limiting) and a Python test suite. Orchestrated with Docker Compose and automated via GitHub Actions.

## Implementation Overview

| Component | Purpose |
|-----------|---------|
| **Nginx** | Serves custom HTML on 8080/8443, returns HTTP 500 on 8081/8444; HTTPS via self-signed cert; rate limiting at 5 req/s |
| **Tester** | Python script that sends HTTP requests, verifies status codes and content, validates rate limiting; exits 0 on success, 1 on failure |
| **Docker Compose** | Builds both images, runs Nginx and tester; tester reaches Nginx via service name `nginx` |
| **GitHub Actions** | On push to main: build, run tests, upload `succeeded` or `fail` artifact |

## How to Build and Run

```bash
# Build both images
docker compose build

# Run Nginx and tests
docker compose up
```

Or in one command:

```bash
docker compose up --build
```

- **Nginx** exposes: HTTP 8080 (custom HTML), 8081 (HTTP 500), HTTPS 8443 (custom HTML), 8444 (HTTP 500)
- **Tests** run automatically and exit; the compose session stops when tests complete
- For local debugging: `docker compose up nginx` runs only Nginx; access http://localhost:8080, etc.

## Project Structure

```
├── .github/workflows/ci.yml   # GitHub Actions: build, test, artifact upload
├── nginx/                     # Nginx service
│   ├── Dockerfile
│   ├── nginx.conf
│   └── index.html
├── tests/                     # Test service
│   ├── Dockerfile
│   └── test_script.py
├── docker-compose.yml
└── README.md
```

## Design Decisions

- **Python for tests:** Simplicity, readability, and the `requests` library; faster iteration than Go for this scope
- **`depends_on`:** Ensures the tester starts after Nginx; shared network lets tester reach `nginx` by service name
- **Self-signed cert at build time:** OpenSSL runs in the Dockerfile; no runtime cert generation or mounts
- **Single Nginx process, two server blocks:** One container handles both HTTP and HTTPS for both endpoints; simpler orchestration than multiple Nginx containers

## Trade-offs

- **Ubuntu base vs Alpine:** Assignment requires Ubuntu. Alpine would reduce image size but is not used here
- **Python vs Go:** Python chosen for brevity and maintainability; Go would produce a smaller test image
- **`limit_req` burst=10:** Allows short spikes to pass tests; stricter `burst=0` could reject legitimate bursts

## Assumptions

- Docker and Docker Compose v2 are installed
- Ports 8080, 8081, 8443, and 8444 are free on the host
- Python 3.9+ is used for the test image (from `python:3.9-slim`)
- For CI: workflow triggers on push to `main`

## Rate Limiting (Advanced)

### How It Works

Nginx rate limiting uses `limit_req_zone` and `limit_req`:

- **Zone:** `limit_req_zone $binary_remote_addr zone=req_limit:10m rate=5r/s` defines a 10 MB zone keyed by client IP with a limit of 5 requests per second
- **Application:** `limit_req zone=req_limit burst=10 nodelay` applies the limit; `burst=10` allows up to 10 extra requests in queue; `nodelay` processes bursted requests immediately
- **Effect:** When the limit is exceeded, Nginx returns HTTP 503 by default

### Quick Reference

| Directive | Location | Purpose | How to Change |
|-----------|----------|---------|---------------|
| `limit_req_zone` | http block | Defines zone, rate, key | Edit `rate=5r/s` for new threshold; `10m` for zone size |
| `limit_req` | server/location | Applies zone to requests | Edit `burst=10` for queue size; remove `nodelay` to queue instead of reject |

### How to Change the Threshold

1. Edit `nginx/nginx.conf`
2. Change `rate=5r/s` to the desired rate (e.g. `rate=10r/s` for 10 requests per second)
3. Optionally adjust `burst=10` if you want a different burst size
4. Rebuild: `docker compose build nginx`

## CI/CD

Push to `main` triggers:

1. Checkout
2. `docker compose build`
3. `docker compose up --abort-on-container-exit nginx tester`
4. If tests pass: artifact `test-result` contains file `succeeded`
5. If tests fail: artifact `test-result` contains file `fail`; job fails
