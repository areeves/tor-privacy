#!/bin/sh
# Add, list and revoke onion service clients. Runs in the `keys` container.
set -eu
umask 077

dir="${CLIENT_AUTH_DIR:-/var/lib/tor/onion_service/authorized_clients}"
hostname_file="${HOSTNAME_FILE:-/var/lib/tor/onion_service/hostname}"

die() {
    echo "client-auth: $*" >&2
    exit 1
}

usage() {
    die "usage: add <name> | list | revoke <name>"
}

check_name() {
    printf '%s' "$1" | LC_ALL=C grep -qz '^[a-z0-9][a-z0-9_-]\{0,31\}$' ||
        die "name must be 1-32 characters: a-z, 0-9, '_' or '-'"
}

# The last 32 bytes of a DER-encoded x25519 key are the raw key.
raw_base32() {
    tail -c 32 | basenc --base32 -w 0 | tr -d '='
}

add() {
    check_name "$1"
    [ ! -e "$dir/$1.auth" ] || die "client '$1' already exists"

    work=$(mktemp -d)
    trap 'rm -rf "$work"' EXIT
    openssl genpkey -algorithm x25519 -outform DER -out "$work/key"
    private=$(raw_base32 <"$work/key")
    public=$(openssl pkey -inform DER -in "$work/key" -pubout -outform DER | raw_base32)
    [ "${#private}" -eq 52 ] && [ "${#public}" -eq 52 ] || die "key generation failed"

    mkdir -p "$dir"
    printf 'descriptor:x25519:%s\n' "$public" >"$dir/$1.auth"

    echo "Added '$1'. Restart Tor to apply it." >&2
    echo "This private key is shown once and is not stored:" >&2
    echo "$private"
    if [ -f "$hostname_file" ]; then
        address=$(cat "$hostname_file")
        echo "Line for a .auth_private file:" >&2
        echo "${address%.onion}:descriptor:x25519:$private"
    fi
}

list() {
    for file in "$dir"/*.auth; do
        [ -f "$file" ] || continue
        basename "$file" .auth
    done
}

revoke() {
    check_name "$1"
    [ -f "$dir/$1.auth" ] || die "no client named '$1'"
    rm -- "$dir/$1.auth"
    echo "Revoked '$1'. It keeps access until you restart Tor." >&2
}

case "${1:-}" in
add) [ $# -eq 2 ] || usage; add "$2" ;;
list) [ $# -eq 1 ] || usage; list ;;
revoke) [ $# -eq 2 ] || usage; revoke "$2" ;;
*) usage ;;
esac
