# Architecture

Placeholder diagram of the planned design. Nothing here is implemented yet.

```mermaid
flowchart LR
    CLI[CLI client] -->|SOCKS| CT[Client Tor]
    CT -->|Tor network, v3 client auth| ST[Service Tor]
    ST -->|internal Docker network| API[FastAPI app]
    API --> FS[(Ciphertext + expiry metadata)]
```
