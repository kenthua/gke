FROM node:22-alpine
WORKDIR /usr/src/app
COPY package*.json ./
RUN apk upgrade --no-cache \
    && npm ci --omit=dev \
    && rm -rf /usr/local/lib/node_modules/npm /usr/local/bin/npm /usr/local/bin/npx
COPY --chown=node:node . .
USER node
EXPOSE 8080
CMD ["node", "app.js"]
