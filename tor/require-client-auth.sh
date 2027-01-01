#!/bin/sh
# Tor enables client authorization only if it loads at least one valid .auth file.
# Without one the service is open to anyone with the address, so refuse to start.
set -eu

dir="${CLIENT_AUTH_DIR:-/var/lib/tor/onion_service/authorized_clients}"
valid=0

for file in "$dir"/*.auth; do
    [ -f "$file" ] || continue
    if [ "$(grep -c '' "$file")" -eq 1 ] && grep -qxE 'descriptor:x25519:[A-Z2-7]{52}' "$file"; then
        valid=$((valid + 1))
    else
        echo "Refusing to start: invalid client auth file: $file" >&2
        exit 1
    fi
done

if [ "$valid" -eq 0 ]; then
    echo "Refusing to start: no authorized clients in $dir." >&2
    echo "Add one with: uv run python scripts/client_auth.py add <name>" >&2
    exit 1
fi

exec "$@"
