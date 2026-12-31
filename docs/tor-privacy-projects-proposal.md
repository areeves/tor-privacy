# Proposal: TOR Onion Service Foundation + Privacy-Preserving Application

**Version:** 1.0  
**Date:** 2026-12-31  
**Scope:** Educational / personal portfolio projects only. All work is intended for legitimate privacy engineering practice, authorized personal use, and demonstration of technical competence. No interaction with illicit services or content is planned or permitted.

---

## 1. Overview

This proposal defines a sequenced pair of projects:

1. **Project 2 – Personal/Private Onion Service (Foundation)**  
   Stand up, harden, and operate a v3 onion service with client authorization, monitoring, and clean operational practices.

2. **Project 4 – Privacy-Preserving Application (Built on the Foundation)**  
   Implement an ephemeral encrypted file dead-drop (primary) or self-destructing messaging service that runs exclusively (or primarily) over the onion service created in Project 2.

The projects are deliberately sequential: Project 2 produces a reusable, well-documented onion-service platform; Project 4 consumes that platform and focuses on application-level privacy design, threat modeling, and metadata minimization.

**Primary goals**
- Demonstrate operational competence with TOR hidden services.
- Demonstrate systems-level privacy engineering (threat modeling, E2E encryption, minimal metadata).
- Produce clean, reproducible, well-documented artifacts suitable for a software-engineering portfolio.
- Keep scope deliberately constrained so depth of engineering and clarity of design outweigh feature count.

---

## 2. High-Level Approach

```
Project 2 (Onion Service Platform)
        │
        ├── Key generation & torrc configuration
        ├── Client authorization
        ├── Local-only application binding
        ├── Monitoring / control-port integration
        ├── Reproducible deployment (Docker Compose preferred)
        └── Documentation + threat model (infrastructure)
                │
                ▼
Project 4 (Privacy Application)
        │
        ├── Client-side encryption
        ├── Short-lived identifiers & automatic expiration
        ├── Secure deletion
        ├── TOR-forced client
        ├── Application threat model
        └── Integration with the Project 2 service
```

Project 4 will treat the onion service from Project 2 as a stable platform. Where possible, shared components (Docker Compose, monitoring scripts, key-handling conventions) will be reused.

---

## 3. Decisions That Must Be Made

The following decisions should be resolved (or at least explicitly recorded with rationale) before or during early milestones. Each includes pros, cons, and a recommended default for a portfolio-focused effort.

### 3.1 Language / Runtime for the Application Backend

| Option | Pros | Cons | Recommendation |
|--------|------|------|----------------|
| **Python (FastAPI or Flask)** | Fast development, excellent Stem integration, rich ecosystem, easy for most reviewers to read | Weaker default concurrency & memory safety; packaging can be messier | Strong default if speed of iteration is prioritized |
| **Go** | Excellent concurrency, static binary, strong standard library, good crypto primitives, easy deployment | Slightly steeper learning curve for some; less “batteries-included” web framework than FastAPI | Preferred if demonstrating production-oriented engineering |
| **Rust (Axum / Actix)** | Memory safety, performance, strong crypto ecosystem | Highest development friction; longer time-to-working-prototype | Only if already proficient or wanting to showcase Rust |

**Recommendation:** Start with **Go** for the backend (clean deployment story + good crypto) or **Python + FastAPI** if maximizing iteration speed. The control-plane / monitoring scripts can stay in Python + Stem regardless of backend language.

### 3.2 Primary Application Variant for Project 4

| Option | Pros | Cons | Recommendation |
|--------|------|------|----------------|
| **Encrypted File Dead-Drop** | Clear data flow, easy to demonstrate E2E encryption + expiration + secure delete, tangible artifacts | Slightly more storage & cleanup logic | **Preferred** – more concrete for a portfolio |
| **Ephemeral Messaging** | Simpler data model, classic privacy pattern | Harder to make “impressive” without a polished client; easier to under-scope | Good alternative or stretch goal |
| **Hybrid (messages + small files)** | More complete | Scope creep risk | Avoid for first version |

**Recommendation:** Implement the **encrypted file dead-drop** as the primary Project 4 deliverable. Messaging can be added later as a stretch goal if time allows.

### 3.3 Client Authorization Strategy (Onion Service)

| Option | Pros | Cons | Recommendation |
|--------|------|------|----------------|
| **TOR v3 Client Authorization** (HiddenServiceExportCircuitID / authorized clients) | Service is invisible to unauthorized clients; strongest network-level protection | Key distribution & rotation must be handled carefully; slightly more complex setup | **Strongly preferred** |
| **Application-level authentication only** | Simpler TOR configuration | Service still appears in the network; relies entirely on app auth | Acceptable as defense-in-depth only |
| **Both** | Defense in depth | More moving parts | Ideal end state |

**Recommendation:** Implement **TOR v3 client authorization** as the primary gate. Add lightweight application-level auth as defense-in-depth.

### 3.4 Encryption Library / Format (Project 4)

| Option | Pros | Cons | Recommendation |
|--------|------|------|----------------|
| **age** | Modern, simple, excellent UX, audited design, easy to use from CLI and libraries | Newer than some alternatives | **Preferred** for simplicity and clarity |
| **libsodium (secretbox / crypto_box)** | Battle-tested, widely available, flexible | More API surface; easier to misuse | Good if already familiar |
| **OpenPGP / GPG** | Ubiquitous | Complex, older design, larger attack surface | Avoid for this project |
| **Custom scheme** | Full control | Almost always a mistake | Do not do this |

**Recommendation:** Use **age** (or a well-maintained age library binding). Document the exact encryption parameters and key-handling rules.

### 3.5 Deployment Model

| Option | Pros | Cons | Recommendation |
|--------|------|------|----------------|
| **Docker Compose (TOR + app)** | Highly reproducible, easy for reviewers, isolates TOR and application | Slightly more moving parts than bare metal | **Strongly preferred** for portfolio |
| **systemd units on a VPS / local machine** | Closer to “real” operations | Harder for others to reproduce; environment-specific | Secondary / stretch |
| **Bare TOR + process manager** | Minimal | Poor reproducibility | Avoid as primary |

**Recommendation:** Make **Docker Compose** the primary, documented way to run the system. Optionally provide systemd unit examples as an appendix.

### 3.6 Storage & Expiration Strategy (Project 4)

| Option | Pros | Cons | Recommendation |
|--------|------|------|----------------|
| **Filesystem + periodic cleanup job** | Simple, easy to reason about, straightforward secure delete | Requires careful permissioning and cleanup reliability | Good default |
| **SQLite (or similar) with TTL** | Queryable, transactional | Harder to guarantee secure deletion of free space; more complex | Acceptable if metadata needs are higher |
| **In-memory only** | Maximal ephemerality | Lost on restart; limited practicality | Only for pure messaging demos |

**Recommendation:** Start with **filesystem storage + explicit expiration + secure deletion** (overwrite + unlink). Keep the data model extremely simple (random ID → ciphertext + expiry metadata).

### 3.7 Client Interface

| Option | Pros | Cons | Recommendation |
|--------|------|------|----------------|
| **CLI client** | Easy to force TOR (SOCKS), clear demonstration, scriptable, low attack surface | Less “polished” visually | **Preferred** for first version |
| **Minimal web UI** | More impressive demo | Must carefully force TOR or warn about clearnet use; larger surface | Stretch goal |
| **Both** | Best of both worlds | Extra work | Ideal later state |

**Recommendation:** Ship a solid **CLI client** that always uses the TOR SOCKS proxy. A minimal web UI can be a stretch goal.

### 3.8 Monitoring & Observability

| Option | Pros | Cons | Recommendation |
|--------|------|------|----------------|
| **Stem-based scripts + structured logs** | Directly exercises TOR control port; lightweight | Limited historical data | Minimum viable |
| **Prometheus exporter + simple dashboard** | More “production-like” | Additional components | Nice-to-have |
| **No monitoring** | Fastest | Weakens the operational story | Avoid |

**Recommendation:** Implement at least **Stem-based health / status scripts** and structured logging. Prometheus is optional.

### 3.9 Scope of Documentation & Threat Modeling

Must be treated as first-class deliverables, not afterthoughts.

- Infrastructure threat model (Project 2)
- Application threat model (Project 4)
- Explicit residual risks
- How to rotate keys / revoke clients
- How to run and verify the system

---

## 4. Milestones

### Phase 0 – Project Setup & Decision Lock (1–2 days)

- Create repository with clear structure and LICENSE (recommend MIT or Apache-2.0 for portfolio code).
- Record all decisions from Section 3 in a `DECISIONS.md` (or in this document).
- Choose and pin language/runtime, encryption library, and deployment approach.
- Set up basic CI (lint, test, build) skeleton.
- Write initial README outline and architecture diagram placeholder.

**Exit criteria:** Decisions documented; repository skeleton exists; CI runs a trivial check.

---

### Phase 1 – Project 2 Foundation: Basic Onion Service (3–5 days)

**Milestone 1.1 – Minimal working onion service**
- TOR daemon runs (Docker or native).
- Simple backend (Hello World or static response) listens only on localhost.
- `torrc` configured with a v3 HiddenService.
- Service is reachable via its `.onion` address from a TOR client.

**Milestone 1.2 – Client authorization**
- Enable TOR v3 client authorization.
- Generate and distribute (securely) client keys.
- Verify that unauthorized clients cannot connect.
- Document key generation, distribution, and revocation procedures.

**Milestone 1.3 – Hardening & operational basics**
- Application binds only to localhost / internal Docker network.
- Basic rate limiting or connection limits at application or TOR level.
- Structured logging (no sensitive data).
- Simple health endpoint or status script.

**Milestone 1.4 – Monitoring & control**
- Stem (or equivalent) script that can:
  - Report current onion address
  - Check whether the service appears published
  - Optionally trigger a clean reload
- Basic documentation of the control-port interactions used.

**Milestone 1.5 – Reproducible packaging & documentation**
- Docker Compose (or equivalent) that brings up TOR + application cleanly.
- Comprehensive README: architecture, how to run, how client auth works, threat model (infrastructure).
- Example `torrc` and key-handling notes.
- Short demo / verification steps a reviewer can follow.

**Phase 1 Exit criteria:**  
A third party can clone the repo, follow the README, start the stack, and successfully connect only when possessing the client authorization key. Infrastructure threat model is written.

---

### Phase 2 – Project 4: Privacy-Preserving Dead-Drop (5–8 days)

**Milestone 2.1 – Core data model & storage**
- Define minimal schema: random high-entropy ID → ciphertext + expiry timestamp (+ optional metadata).
- Implement storage backend (filesystem recommended).
- Implement secure deletion (overwrite + unlink or equivalent).
- Automatic expiration / cleanup job or on-access expiry check.

**Milestone 2.2 – Client-side encryption**
- Integrate chosen encryption library (age recommended).
- Client encrypts file content before upload.
- Server never sees plaintext.
- Document exact encryption parameters and key management expectations.

**Milestone 2.3 – Upload & retrieval API**
- Authenticated (or client-auth-protected) upload endpoint.
- Retrieval by token/ID.
- Enforce size limits, rate limits, and expiry.
- Clear error handling that does not leak existence information beyond what is necessary.

**Milestone 2.4 – TOR-forced client**
- CLI client that:
  - Always routes through TOR SOCKS proxy
  - Performs encryption locally
  - Uploads and retrieves via the onion service
- Verification that clearnet fallback is impossible or explicitly disabled.

**Milestone 2.5 – Application threat model & hardening**
- Full application threat model covering:
  - Network adversary
  - Compromised server
  - Malicious client
  - Residual metadata
- Additional hardening: minimal headers, no directory listings, careful logging, secure defaults.
- Integration testing against the Project 2 onion service.

**Milestone 2.6 – Documentation, demo & polish**
- End-to-end usage guide.
- Updated architecture diagrams showing both infrastructure and application layers.
- Side-by-side notes on what TOR protects vs what E2E encryption protects.
- Demo script or recorded walkthrough.
- Final README that tells a coherent story across both projects.

**Phase 2 Exit criteria:**  
A reviewer can start the full stack, use the CLI client over TOR to upload an encrypted file, retrieve it (once or within the TTL), and observe that the data is gone after expiry. Both infrastructure and application threat models are present and clear.

---

### Phase 3 – Polish, Stretch Goals & Portfolio Packaging (2–4 days)

**Optional / stretch items (prioritize based on remaining time)**
- Key rotation procedure with minimal downtime.
- Prometheus metrics exporter for basic TOR + application stats.
- Minimal web UI (with strong warnings or TOR-only enforcement).
- Messaging variant in addition to file dead-drop.
- Automated tests for expiration and secure deletion behavior.
- Formal “operations runbook”.
- Comparison of onion-only vs clearnet front-end (for educational contrast only).

**Final packaging**
- Single coherent repository (or clearly linked pair) with high-quality README.
- Architecture diagrams.
- Decision log.
- Threat models.
- Reproducible run instructions.
- Clear statement of educational / personal-use intent.

---

## 5. Suggested Repository Structure (Initial)

```
tor-privacy-projects/
├── README.md
├── DECISIONS.md
├── LICENSE
├── docs/
│   ├── architecture.md
│   ├── threat-model-infrastructure.md
│   ├── threat-model-application.md
│   └── runbook.md
├── docker-compose.yml
├── tor/
│   └── torrc.example
├── service/                  # Project 2 + Project 4 backend
│   ├── cmd/ or main
│   ├── internal/
│   └── ...
├── client/                   # CLI client (Project 4)
├── scripts/
│   ├── generate-client-auth.sh
│   ├── healthcheck.py        # Stem-based
│   └── cleanup-expired.sh
└── tests/
```

Exact layout will depend on the language chosen in Decision 3.1.

---

## 6. Risks & Mitigations

| Risk | Mitigation |
|------|------------|
| Scope creep | Strict milestone exit criteria; prefer depth over features |
| Key management mistakes | Document procedures; never commit private keys; use client auth correctly |
| Accidental clearnet exposure | Bind application to localhost only; force TOR in the client; test |
| Incomplete threat models | Treat threat models as required deliverables, not optional docs |
| Poor reproducibility | Prioritize Docker Compose + pinned dependencies + clear README |
| Overly complex crypto | Stick to age (or equivalent well-reviewed library); avoid custom schemes |

---

## 7. Success Criteria (Portfolio Lens)

The projects are successful when:

1. A technical reviewer can reproduce the full system from the repository with modest effort.
2. Client authorization demonstrably works (unauthorized clients cannot connect).
3. The application never handles plaintext on the server.
4. Expiration and deletion behave as documented.
5. Both an infrastructure and an application threat model exist and are honest about residual risks.
6. The README tells a clear engineering story rather than a feature list.
7. The work stays firmly within legitimate privacy-engineering practice.

---

## 8. Next Actions

1. Review and lock the decisions in Section 3 (especially language, application variant, encryption library, and deployment model).
2. Create the repository skeleton and `DECISIONS.md`.
3. Begin Phase 1 / Milestone 1.1 (minimal working onion service).

Once the major decisions are confirmed, the milestone list above can be turned into GitHub issues or a project board for tracking.
