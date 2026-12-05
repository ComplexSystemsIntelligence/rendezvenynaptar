# Rendezvénynaptár – webes felület (web/)

React 19 + TypeScript + Vite. Az API-kliens típusai a szerződésből készülnek
([`docs/api/openapi.yaml`](../docs/api/openapi.yaml) → `src/api/schema.d.ts`, `pnpm api-tipusok`).

```bash
pnpm install
pnpm dev            # http://localhost:5173 – az /api kéréseket a backendhez (localhost:8000) továbbítja
pnpm test           # Vitest + Testing Library + MSW + axe-core
pnpm build          # típusellenőrzés és éles csomag (dist/)
```

| Útvonal | Nézet | Követelmények |
|---|---|---|
| `/` | nyilvános naptár, lista és havi nézet, egységszűrő | REQ-040…043, REQ-027 |
| `/belepes` | fejlesztői bejelentkezés (élesben: egyetemi SSO) | REQ-050 |
| `/rendezvenyek`, `/rendezvenyek/uj`, `/rendezvenyek/:id` | lista, űrlap, adatlap műveletekkel | REQ-001…027 |
| `/jovahagyas` | jóváhagyásra váró rendezvények | REQ-023…025 |
| `/media` | kommunikációs feladatlista | REQ-030, REQ-031 |

Megjegyzés: a TypeScript 7 (natív fordító) nem ad JavaScript-API-t, ezért az `openapi-typescript`
generátor a `pnpm api-tipusok` parancsban egy TypeScript 6-os környezetben fut.
