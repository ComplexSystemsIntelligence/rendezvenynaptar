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
# Sablon: induláskor az nginx a környezeti változókat behelyettesíti (API_CIM: az API belső címe)
COPY nginx.conf /etc/nginx/templates/default.conf.template
COPY biztonsag.conf /etc/nginx/biztonsag.conf
COPY --from=epites /web/dist /usr/share/nginx/html
ENV API_CIM=api:8000
EXPOSE 8080
