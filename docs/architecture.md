# Architecture

Planned design. As of Milestone 1.2, the two Tor processes, client authorization, the internal network
and a static FastAPI page exist. The CLI client and storage do not.

The app is attached only to an internal network, with no published ports and no route out. Only the
Tor container also has outbound access.

```mermaid
flowchart LR
    CLI[CLI client] -->|SOCKS| CT[Client Tor]
    CT -->|Tor network, v3 client auth| ST[Service Tor]
    ST -->|internal Docker network| API[FastAPI app]
    API --> FS[(Ciphertext + expiry metadata)]
```
