# Infrastructure threat model

Draft. Completed by the end of Phase 1.

## Known residual risks

- Until Milestone 1.2 there is no client authorization: anyone with the address can connect.
- Processes on the Docker host can reach the app directly over the internal bridge, bypassing Tor.
- The onion service key is stored unencrypted in the `tor-data` volume. Host root, or anyone who
  can control Docker, can copy it and impersonate the service.
- Base images are pinned by tag, not digest, and the Tor package version is not pinned, so builds
  are not reproducible.
- Stem is mostly unmaintained. The version is pinned; it is used only for monitoring.
