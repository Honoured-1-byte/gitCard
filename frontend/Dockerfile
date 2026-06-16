FROM nginx:alpine

# Install envsubst (included in default nginx image, but ensuring readiness)
RUN apk add --no-cache gettext

# Copy the index.html
COPY index.html /tmp/index.html

# Start script to replace env vars and run nginx
# We replace BACKEND_URL in index.html and put it in the serve directory
CMD ["sh", "-c", "envsubst '${BACKEND_URL}' < /tmp/index.html > /usr/share/nginx/html/index.html && nginx -g 'daemon off;'"]

EXPOSE 80
