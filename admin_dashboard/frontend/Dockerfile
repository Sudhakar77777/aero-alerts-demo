# Use official Node.js image
# FROM node:20-alpine AS builder

# WORKDIR /app
# COPY admin_dashboard/frontend/ .

# # Install dependencies and build
# RUN npm install && npm run build

# # Serve static build with nginx
# FROM nginx:alpine
# COPY --from=builder /app/dist /usr/share/nginx/html

# # Minimal nginx config (optional but recommended)
# COPY admin_dashboard/frontend/nginx.conf /etc/nginx/conf.d/default.conf

# EXPOSE 80
# CMD ["nginx", "-g", "daemon off;"]
# ---------------------------------------
# admin_dashboard/frontend/Dockerfile
FROM node:20-alpine

WORKDIR /app

COPY admin_dashboard/frontend/package*.json ./
RUN npm install

COPY admin_dashboard/frontend/. .

EXPOSE 5173

CMD ["npm", "run", "dev"]
