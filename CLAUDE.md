# CLAUDE.md — AI Collaboration Guide

This file tells Claude (and other AI assistants) how to work effectively in this repository.

---

## What This Repo Is

A **patronage points (PP) ledger prototype** for networked cooperatives. It tracks member contributions and awards PP using:

```
PP = Hours × PP Rate/hr × Multiplier
```

The source of truth for rates and logic is the NAOG1 PP Ledger (`NAOG1_PP_Ledger_v2.xlsx`), from which this codebase is derived.

---

## Core Files

| File | Role |
|------|------|
| `patronage.py` | Core library. Contains `Patron`, `Ledger`, and `RATE_TABLE`. Start here. |
| `play.py` | CLI entrypoint. Interactive mode + `--demo` flag. |
| `CLAUDE.md` | This file. |
| `README.md` | User-facing documentation. |

---

## Conventions

### Rate Table
Defined in `patronage.py` as `RATE_TABLE`. Each entry has:
- `pp_rate` — PP awarded per hour
- `cap_mult` — the cap multiplier (default 12 for most tasks)

When adding new rate types, add them to `RATE_TABLE` only — do not hardcode rates elsewhere.

### PP Calculation
Always use: `PP = hours × pp_rate × multiplier`

For flat (non-hourly) awards, use `Patron.award_flat()` and flag the reason in notes. These correspond to "Hardcoded" entries in the ledger and should be treated as exceptional.

### Queries
In the real ledger, entries marked `Query: Y` have an issue (e.g. missing multiplier, non-standard rate). In code, raise a `ValueError` for invalid rate types rather than silently falling back.

---

## What Good Looks Like

- PP math is always explicit and auditable.
- No magic numbers — rates come from `RATE_TABLE`, multipliers are named constants.
- Flat awards are rare and documented.
- The leaderboard and report are human-readable without any tooling.

---

## What To Avoid

- Don't add a database or ORM yet — this is a prototype; keep it in-memory.
- Don't compute PP in multiple places — keep the formula in `Patron.log_work()`.
- Don't remove the `summary()` method — it's the primary audit trail.

---

## Likely Next Steps (when asked)

1. **Persistence** — serialize `Ledger` to/from JSON or CSV
2. **Web UI** — a simple Flask or FastAPI frontend with a leaderboard view
3. **Import from spreadsheet** — parse the NAOG1 ledger XLSX into `Patron`/`Ledger` objects
4. **Multi-closing** — track PP across multiple closing periods with carry-over
5. **Governance rules** — cap enforcement, dispute flags, query resolution workflow

---

## Tone

This is a cooperative project. Prefer clear, plain language over jargon. Code should be readable by non-developers who understand the domain (hours, rates, cooperatives) even if they don't write Python.
