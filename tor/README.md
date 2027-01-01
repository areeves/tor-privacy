# Tor configuration

- `Dockerfile` installs Tor from the Tor Project's Debian repository.
- `torrc.example` is copied into the image as the live configuration.

- `require-client-auth.sh` stops Tor from starting without a valid authorized client.

Onion service keys live in the `tor-data` volume. Never commit them or client auth files.
