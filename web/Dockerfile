# Builds the container for the website.
# nginx is a web server: it hands the browser our HTML/CSS/JS
# files, and (see nginx.conf) forwards any /api/... request on
# to the backend container.

FROM nginx:alpine

COPY nginx.conf /etc/nginx/conf.d/default.conf
COPY site/ /usr/share/nginx/html/
