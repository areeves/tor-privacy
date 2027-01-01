# Tor configuration

- `Dockerfile` installs Tor from the Tor Project's Debian repository.
- `torrc.example` is copied into the image as the live configuration.

- `client-auth.sh` adds, lists and revokes clients (`docker compose run --rm keys`).
- `require-client-auth.sh` stops Tor from starting without a valid authorized client.

Onion service keys live in the `tor-data` volume. Never commit them or client auth files.
