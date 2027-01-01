# Infrastructure threat model

Draft. Completed by the end of Phase 1.

## Known residual risks

- Client private keys are generated on the service host and printed once. Terminal scrollback,
  session logs or a copied file can keep them; anyone who reads one can connect until it is revoked.
- Client authorization identifies a key, not a person. A shared key cannot be revoked for one user.
- Client names are stored as file names in the Tor volume, so host access reveals them. Use
  pseudonyms.
- The startup check covers Tor starts made through the container's default command. Editing the
  volume or overriding the command bypasses it.
- Revocation takes effect only after you restart Tor, which interrupts every client.
- Processes on the Docker host can reach the app directly over the internal bridge, bypassing Tor.
- The onion service key is stored unencrypted in the `tor-data` volume. Host root, or anyone who
  can control Docker, can copy it and impersonate the service.
- Base images are pinned by tag, not digest, and the Tor package version is not pinned, so builds
  are not reproducible.
- Stem is mostly unmaintained. The version is pinned; it is used only for monitoring.
