# Tor from the Tor Project's own Debian repository, trusting only its signing key.
FROM debian:trixie-slim

ARG TOR_KEY=A3C4F0F979CAA22CDBA8F512EE8CBC9E886DDD89

RUN set -eu; \
    apt-get update; \
    apt-get install -y --no-install-recommends ca-certificates curl gnupg openssl; \
    export GNUPGHOME="$(mktemp -d)"; \
    curl -fsSL "https://deb.torproject.org/torproject.org/${TOR_KEY}.asc" | gpg --import; \
    gpg --export "${TOR_KEY}" > /usr/share/keyrings/deb.torproject.org-keyring.gpg; \
    test -s /usr/share/keyrings/deb.torproject.org-keyring.gpg; \
    gpgconf --kill all; \
    rm -rf "$GNUPGHOME"; \
    echo "deb [signed-by=/usr/share/keyrings/deb.torproject.org-keyring.gpg] https://deb.torproject.org/torproject.org trixie main" \
        > /etc/apt/sources.list.d/tor.list; \
    apt-get update; \
    apt-get install -y --no-install-recommends tor; \
    apt-get purge -y --auto-remove curl gnupg; \
    rm -rf /var/lib/apt/lists/*; \
    install -d -m 0700 -o debian-tor -g debian-tor /var/lib/tor

COPY torrc.example /etc/tor/torrc
COPY --chmod=0755 require-client-auth.sh /usr/local/bin/require-client-auth
COPY --chmod=0755 client-auth.sh /usr/local/bin/client-auth

USER debian-tor
CMD ["require-client-auth", "tor", "--defaults-torrc", "/dev/null", "-f", "/etc/tor/torrc"]
