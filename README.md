# Purchase Register Cleaner

Built by [VisionQuantech](https://visionquantech.com) — AI agents, apps & tools for small businesses.

Paste a purchase-register CSV. Normalises (trim, case), finds duplicate rows, flags missing GSTIN/amount fields and inconsistent date formats, and outputs a cleaned CSV + issues report.

## Run

```bash
python3 app.py            # http://localhost:8000
PORT=9001 python3 app.py  # custom port
```

Stdlib only. No keys, no sign-in, nothing uploaded. Local JSON storage under `data/`.

## Tests

```bash
python3 test_sim.py    # engine tests, no server
python3 test_live.py   # live-server HTTP tests
```

## Rules

- Normalisation: trim + collapse spaces, GSTIN upper case, party title case, invoice no. upper case; dates parsed (DD/MM/YYYY, DD-MM-YYYY, DD-Mon-YYYY, YYYY-MM-DD) to ISO.
- Duplicate = exact match of the whole row after normalisation.
- GSTIN format check only: 15 chars — 2-digit state code + 10-char PAN + entity char + 'Z' + check char. Format-valid does NOT mean registered/active; only the GST portal's Search Taxpayer confirms that.

Sources (11 Nov 2026 search): GSTIN structure — godrejcapital.com, lookuptax.com, primoerp.com (Luhn mod-36 check char).