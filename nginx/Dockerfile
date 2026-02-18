# DevOps Intern Assignment - Nginx Service
#
# Design decision: Ubuntu base is a strict assignment requirement.
# Design decision: OpenSSL at build time avoids runtime cert generation;
#   cert is baked into image, no mounts or init scripts needed.
#
# Trade-off: rm -rf /var/lib/apt/lists/* keeps image smaller by clearing apt cache.
#   Ubuntu is larger than Alpine; Alpine would reduce size but is not permitted here.
#
# Assumption: Ports 8080/8081/8443/8444 are the standard ports for this service.
FROM ubuntu:latest

# Install Nginx and OpenSSL (for self-signed certificate generation)
RUN apt-get update && apt-get install -y nginx openssl \
    && rm -rf /var/lib/apt/lists/*

# Generate self-signed certificate at build time for HTTPS support
RUN mkdir -p /etc/nginx/ssl \
    && openssl req -x509 -nodes -days 365 -newkey rsa:2048 \
        -keyout /etc/nginx/ssl/key.pem \
        -out /etc/nginx/ssl/cert.pem \
        -subj "/CN=localhost/O=DevOpsAssignment"

# Copy custom configuration and static content
COPY nginx.conf /etc/nginx/nginx.conf
COPY index.html /usr/share/nginx/html/index.html

# Expose HTTP and HTTPS ports
# 8080/8081: HTTP | 8443/8444: HTTPS
EXPOSE 8080 8081 8443 8444

# Run Nginx in foreground
CMD ["nginx", "-g", "daemon off;"]
