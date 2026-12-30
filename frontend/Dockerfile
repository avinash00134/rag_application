FROM node:22-slim
WORKDIR /web
COPY package.json ./
RUN npm install --no-audit --no-fund
COPY . .
ARG API_URL=http://api:8000
RUN API_URL=$API_URL npm run build
USER node
CMD ["npm", "start"]
