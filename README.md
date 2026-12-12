# cli-cron-explainer

Translate cron expressions into plain English and print the next N run times across timezones.

Built in Python for developer CLI workflows and media automation—fast, scriptable, and offline-testable.

## Problem

Cron syntax is compact but error-prone, especially DOM/DOW interactions and ranges. This tool explains each field and previews concrete run times.

## Quickstart

1. Install:

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
```

2. Explain an expression:

```bash
cli-cron-explainer explain '*/15 9-17 * * MON-FRI' --next 5 --timezone Europe/London
```

3. Emit JSON:

```bash
cli-cron-explainer explain '0 3 * * SUN' --json
```

## Architecture

Fields support lists, ranges, steps, wildcard, month/weekday names, and Sunday as 0 or 7. Matching follows standard cron DOM/DOW OR semantics when both are restricted. Next runs are found by minute iteration in the requested `zoneinfo` timezone.

## Usage

```python
from cli_cron_explainer import parse_cron
from datetime import datetime, timezone

schedule = parse_cron("0 12 * * *")
print(schedule.next_runs(datetime.now(timezone.utc), count=3))
```

CLI command: `explain EXPRESSION [--next N] [--timezone ZONE] [--json]`.

## License

Apache-2.0. See [LICENSE](LICENSE).
