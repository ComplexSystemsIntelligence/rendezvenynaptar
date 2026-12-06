# A rendezvénynaptár előre elkészített fejlesztői képe (ghcr.io/complexsystemsintelligence/rendezvenynaptar-fejlesztoi).
# Csak nyílt forrású eszközöket tartalmaz; a Claude Code a konténer létrehozásakor, a hivatalos
# Dev Container Feature-rel kerül fel (lásd ../devcontainer.json), a képbe nem csomagoljuk.
FROM mcr.microsoft.com/devcontainers/python:3.12
LABEL org.opencontainers.image.source="https://github.com/ComplexSystemsIntelligence/rendezvenynaptar" \
      org.opencontainers.image.description="A rendezvénynaptár fejlesztői képe: Python 3.12 + uv, Node.js 22, GitHub CLI" \
      org.opencontainers.image.licenses="MIT"
RUN pip install --no-cache-dir uv
