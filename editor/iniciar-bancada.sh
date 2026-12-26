#!/usr/bin/env bash
# Sobe a Bancada do Set — http://localhost:8765
# Uso: ./iniciar-bancada.sh   (ou: bash iniciar-bancada.sh)
# Parar: Ctrl+C neste terminal.
cd "$(dirname "$0")/.." || exit 1
if curl -s -o /dev/null http://localhost:8765/ 2>/dev/null; then
  echo "A bancada já está no ar: http://localhost:8765"
  exit 0
fi
echo "Subindo a bancada em http://localhost:8765 (Ctrl+C pra parar)"
exec python3 editor/editor.py
