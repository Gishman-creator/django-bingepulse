FROM node:20-alpine AS base

WORKDIR /app

# Copy package manifests and install dependencies
COPY package.json package-lock.json ./
RUN npm install

# Copy application code
COPY . .

# Set environment variables for build
ENV NEXT_PUBLIC_API_BASE_URL=http://localhost:8000/api
ENV NEXT_PUBLIC_SHOW_TMDB_ID=true
ENV NEXT_PUBLIC_GOOGLE_CLIENT_ID=683239593836-vmfpft7q7646jkeuv1pqagt9el6vhnil.apps.googleusercontent.com

EXPOSE 3000

CMD ["npm", "run", "dev"]
