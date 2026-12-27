FROM node:24-alpine AS construction
WORKDIR /interface
COPY package.json package-lock.json ./
RUN npm ci
COPY . .
RUN npm run build

FROM nginxinc/nginx-unprivileged:alpine
COPY nginx.conf /etc/nginx/conf.d/default.conf
COPY --from=construction /interface/dist /usr/share/nginx/html
EXPOSE 8080
