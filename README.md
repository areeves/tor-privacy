# tor-privacy

A hardened Tor v3 onion service, then an encrypted file dead-drop that runs on it.

**For education and personal use only.**

> Status: Phase 0 (setup). Nothing is deployable yet.

## Documentation

- [Proposal and milestones](docs/tor-privacy-projects-proposal.md)
- [Decisions](docs/decisions.md)
- [Architecture](docs/architecture.md)
- [Infrastructure threat model](docs/threat-model-infrastructure.md)
- [Application threat model](docs/threat-model-application.md)

## Layout

| Path | Contents |
|------|----------|
| `service/` | FastAPI backend |
| `client/` | CLI client |
| `tor/` | Tor configuration |
| `scripts/` | Key handling and monitoring |
| `tests/` | Tests |

## Development

Requires [uv](https://docs.astral.sh/uv/).

```sh
uv sync --locked
uv run ruff check .
uv run ruff format --check .
uv run pytest
uv build
```

## How to run

Added in Milestone 1.5.

## License

MIT
