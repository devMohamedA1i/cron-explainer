"""CLI for cli-cron-explainer."""

from __future__ import annotations

import argparse
import json
import sys
from datetime import UTC, datetime

from . import __version__
from .core import parse_cron


def build_parser():
    p = argparse.ArgumentParser(
        prog="cli-cron-explainer",
        description="Translate cron expressions into English and print upcoming runs.",
    )
    sub = p.add_subparsers(dest="command", required=True)
    e = sub.add_parser("explain", help="describe a cron expression")
    e.add_argument("expression")
    e.add_argument("--next", type=int, default=5)
    e.add_argument("--timezone", default="UTC")
    e.add_argument("--json", action="store_true")
    p.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    return p


def main(argv=None):
    args = build_parser().parse_args(argv)
    try:
        schedule = parse_cron(args.expression)
        runs = schedule.next_runs(datetime.now(UTC), count=args.next, timezone_name=args.timezone)
        if args.json:
            print(
                json.dumps(
                    {
                        "expression": args.expression,
                        "description": schedule.describe(),
                        "next_runs": [r.isoformat() for r in runs],
                    },
                    indent=2,
                )
            )
        else:
            print(schedule.describe())
            for run in runs:
                print(run.isoformat())
        return 0
    except Exception as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
