# A webes felület konténerképe (14. modul): a Vite-tel épített statikus fájlok egy nem root nginx-ben.
# Az /api/ kéréseket az nginx továbbítja az API-nak, így a böngésző egyetlen eredetet lát (ADR-0003).

FROM node:22-bookworm-slim AS epites
RUN corepack enable
WORKDIR /web
COPY package.json pnpm-lock.yaml ./
RUN pnpm install --frozen-lockfile
COPY . .
RUN pnpm build

FROM nginxinc/nginx-unprivileged:1.29-alpine AS futtatas
COPY nginx.conf /etc/nginx/conf.d/default.conf
COPY --from=epites /web/dist /usr/share/nginx/html
EXPOSE 8080
