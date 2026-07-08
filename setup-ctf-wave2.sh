#!/usr/bin/env bash
# setup-ctf-wave2.sh — Prepara el estado local para los ejercicios 14, 17, 21-23.
set -euo pipefail
cd "$(dirname "$0")"
echo "=== Setup CTF Wave 2 ==="

# Exercise 14: stash
if git stash list | grep -q "WIP: trabajo temporal"; then
    echo "[ok] Stash (ej 14)"
else
    echo "[+] Creando stash (ej 14)..."
    echo "flag-14-stash" > stock/wip_temporal.py
    git add stock/wip_temporal.py
    git stash push -m "WIP: trabajo temporal"
fi

# Exercise 17: reflog
if git reflog | grep -q "flag-17-reflog"; then
    echo "[ok] Reflog (ej 17)"
else
    echo "[+] Creando commit perdido (ej 17)..."
    git commit --allow-empty -m "flag-17-reflog"
    git reset --hard HEAD~1
fi

# Exercises 21-23: hooks
echo "[+] Instalando hooks (ej 21-23)..."
for hook in hooks/post-commit hooks/post-rewrite hooks/post-checkout; do
    [[ -f "$hook" ]] && cp "$hook" ".git/hooks/$(basename "$hook")" && chmod +x ".git/hooks/$(basename "$hook")"
done
git config --local ctf.wave2.secreto "flag-18-config" 2>/dev/null || true

echo "=== Setup completo (23 ejercicios) ==="
