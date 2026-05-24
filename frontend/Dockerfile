# Build stage
FROM node:18-alpine as build
WORKDIR /app
COPY package*.json ./
RUN npm ci
COPY . .
RUN npm run build

# We do not need a final stage here for production serving 
# because Nginx inside docker-compose mounts the /app/dist folder 
# or we can just copy it out. Actually, since docker-compose mounts ./frontend/dist, 
# running this Dockerfile inside compose will output the dist locally if configured with volumes, 
# but a better approach is a standalone container.
# For standalone frontend container if not using compose volume:
# CMD ["npm", "run", "preview", "--", "--host"]

CMD ["npm", "run", "build"]
