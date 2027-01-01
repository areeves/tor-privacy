# Application threat model

Draft. Completed in Milestone 2.5.

## Known residual risks

- A client that never confirms a download can fetch the file again until it expires.
- Overwrite + unlink does not reliably erase data on SSDs or copy-on-write or journaling
  filesystems. Client-side encryption is the stronger protection.
