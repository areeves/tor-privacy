# Decisions

Moved from Section 3 of the [project proposal](tor-privacy-projects-proposal.md). Resolve each one, or record it with its rationale, before or during the early milestones. Each lists pros, cons and a recommended default for a portfolio-focused effort.

## 1. Language / Runtime for the Application Backend

**Status:** Decided 2026-12-31: **Python + FastAPI**

| Option | Pros | Cons | Recommendation |
|--------|------|------|----------------|
| **Python (FastAPI or Flask)** | Fast development, excellent Stem integration, rich ecosystem, easy for most reviewers to read | Weaker default concurrency; packaging can be messier | Strong default if speed of iteration is prioritized |
| **Go** | Excellent concurrency, static binary, strong standard library, good crypto primitives, easy deployment | Slightly steeper learning curve for some; less “batteries-included” web framework than FastAPI | Preferred if demonstrating production-oriented engineering |
| **Rust (Axum / Actix)** | Memory safety, performance, strong crypto ecosystem | Highest development friction; longer time-to-working-prototype | Only if already proficient or wanting to showcase Rust |

**Recommendation:** Start with **Go** for the backend (clean deployment story + good crypto) or **Python + FastAPI** if maximizing iteration speed. The control-plane / monitoring scripts can stay in Python + Stem regardless of backend language.

## 2. Primary Application Variant for Project 4

**Status:** Decided 2026-12-31: **Encrypted file dead-drop**

| Option | Pros | Cons | Recommendation |
|--------|------|------|----------------|
| **Encrypted File Dead-Drop** | Clear data flow, easy to demonstrate E2E encryption + expiration + secure delete, tangible artifacts | Slightly more storage & cleanup logic | **Preferred** – more concrete for a portfolio |
| **Ephemeral Messaging** | Simpler data model, classic privacy pattern | Harder to make “impressive” without a polished client; easier to under-scope | Good alternative or stretch goal |
| **Hybrid (messages + small files)** | More complete | Scope creep risk | Avoid for first version |

**Recommendation:** Implement the **encrypted file dead-drop** as the primary Project 4 deliverable. Messaging can be added later as a stretch goal if time allows.

## 3. Client Authorization Strategy (Onion Service)

**Status:** Decided 2026-12-31: **Tor v3 client authorization, plus application-level auth**

| Option | Pros | Cons | Recommendation |
|--------|------|------|----------------|
| **TOR v3 Client Authorization** (`authorized_clients/*.auth` files) | Service is invisible to unauthorized clients; strongest network-level protection | Key distribution & rotation must be handled carefully; slightly more complex setup | **Strongly preferred** |
| **Application-level authentication only** | Simpler TOR configuration | Service still appears in the network; relies entirely on app auth | Acceptable as defense-in-depth only |
| **Both** | Defense in depth | More moving parts | Ideal end state |

**Recommendation:** Implement **TOR v3 client authorization** as the primary gate. Add lightweight application-level auth as defense-in-depth.

## 4. Encryption Library / Format (Project 4)

**Status:** Decided 2026-12-31: **age, via pyrage**

| Option | Pros | Cons | Recommendation |
|--------|------|------|----------------|
| **age** | Modern, simple, excellent UX, audited design, easy to use from CLI and libraries | Newer than some alternatives | **Preferred** for simplicity and clarity |
| **libsodium (secretbox / crypto_box)** | Battle-tested, widely available, flexible | More API surface; easier to misuse | Good if already familiar |
| **OpenPGP / GPG** | Ubiquitous | Complex, older design, larger attack surface | Avoid for this project |
| **Custom scheme** | Full control | Almost always a mistake | Do not do this |

**Recommendation:** Use **age** (or a well-maintained age library binding). Document the exact encryption parameters and key-handling rules.

## 5. Deployment Model

**Status:** Decided 2026-12-31: **Docker Compose**

| Option | Pros | Cons | Recommendation |
|--------|------|------|----------------|
| **Docker Compose (TOR + app)** | Highly reproducible, easy for reviewers, isolates TOR and application | Slightly more moving parts than bare metal | **Strongly preferred** for portfolio |
| **systemd units on a VPS / local machine** | Closer to “real” operations | Harder for others to reproduce; environment-specific | Secondary / stretch |
| **Bare TOR + process manager** | Minimal | Poor reproducibility | Avoid as primary |

**Recommendation:** Make **Docker Compose** the primary, documented way to run the system. Optionally provide systemd unit examples as an appendix.

## 6. Storage & Expiration Strategy (Project 4)

**Status:** Decided 2026-12-31: **Filesystem storage; delete at expiry or after a confirmed download**

| Option | Pros | Cons | Recommendation |
|--------|------|------|----------------|
| **Filesystem + periodic cleanup job** | Simple, easy to reason about, straightforward secure delete | Requires careful permissioning and cleanup reliability | Good default |
| **SQLite (or similar) with TTL** | Queryable, transactional | Harder to guarantee secure deletion of free space; more complex | Acceptable if metadata needs are higher |
| **In-memory only** | Maximal ephemerality | Lost on restart; limited practicality | Only for pure messaging demos |

**Recommendation:** Start with **filesystem storage + explicit expiration + secure deletion** (overwrite + unlink). Keep the data model extremely simple (random ID → ciphertext + expiry metadata).

**Note:** Overwriting a file does not reliably erase it on SSDs or on copy-on-write or journaling filesystems. Treat overwrite + unlink as best effort and list this as a residual risk. Client-side encryption is the stronger protection.

**Download and deletion rule:**
- A file is deleted at its expiry time, or once the client confirms a successful download and decryption, whichever comes first.
- A download request locks the file, so a second request cannot fetch it at the same time. The lock must be taken atomically.
- If no confirmation arrives before the lock times out, the file becomes available again.
- Residual risk: a client that never confirms can download the file again until it expires. Include this in the application threat model.
- Still to settle: the lock timeout and the default and maximum expiry times.

## 7. Client Interface

**Status:** Decided 2026-12-31: **CLI only for the first version**

| Option | Pros | Cons | Recommendation |
|--------|------|------|----------------|
| **CLI client** | Easy to force TOR (SOCKS), clear demonstration, scriptable, low attack surface | Less “polished” visually | **Preferred** for first version |
| **Minimal web UI** | More impressive demo | Must carefully force TOR or warn about clearnet use; larger surface | Stretch goal |
| **Both** | Best of both worlds | Extra work | Ideal later state |

**Recommendation:** Ship a solid **CLI client** that always uses the TOR SOCKS proxy. A minimal web UI can be a stretch goal.

## 8. Monitoring & Observability

**Status:** Decided 2026-12-31: **Stem scripts + structured logs**

| Option | Pros | Cons | Recommendation |
|--------|------|------|----------------|
| **Stem-based scripts + structured logs** | Directly exercises TOR control port; lightweight | Limited historical data | Minimum viable |
| **Prometheus exporter + simple dashboard** | More “production-like” | Additional components | Nice-to-have |
| **No monitoring** | Fastest | Weakens the operational story | Avoid |

**Recommendation:** Implement at least **Stem-based health / status scripts** and structured logging. Prometheus is optional.

**Note:** [Stem is mostly unmaintained](https://stem.torproject.org/) (latest release listed: 1.8.1, September 2022). Weigh this before depending on it. If using it, pin the version and record this as a risk.

## 9. Scope of Documentation & Threat Modeling

Must be treated as first-class deliverables, not afterthoughts.

- Infrastructure threat model (Project 2)
- Application threat model (Project 4)
- Explicit residual risks
- How to rotate keys / revoke clients
- How to run and verify the system

## 10. Python Version and Tooling

**Status:** Decided 2026-12-31: **Python 3.14, uv with a committed `uv.lock`, ruff and pytest**

- Python 3.14 rather than the newer 3.15.
- Direct dependencies are pinned in `pyproject.toml`; `uv.lock` pins the full dependency set.
- ruff handles linting and formatting; pytest runs the tests.

## 11. How the App Listens

**Status:** Decided 2027-01-01: **a fixed address on an internal Docker network**

Milestone 1.1 says the backend listens only on localhost. Tor and the app run in separate containers, so the app binds to one fixed address on an internal network with no published ports.

- Alternative considered: a Unix socket shared with Tor, which would leave the app with no network at all. Not chosen for now.
- Residual risk: processes on the Docker host can reach the app directly (see the infrastructure threat model).

## 12. Host Requirements

**Status:** Decided 2027-01-01: **everything runs in containers; the host needs only Docker commands**

Running, key management, lint and tests are all `docker compose` commands. Nothing needs Python or uv on the host. This applies to later milestones too, including the CLI client. Containers do not get the Docker socket.
