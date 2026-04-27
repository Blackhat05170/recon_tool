import argparse
import json
import sys
from pathlib import Path

try:
    from .banner import print_startup_banner
    from .engine import run_recon
    from .planner import build_recon_plan
    from .result_utils import print_json_report, print_structured_report
except ImportError:
    PROJECT_ROOT = Path(__file__).resolve().parent.parent
    if str(PROJECT_ROOT) not in sys.path:
        sys.path.insert(0, str(PROJECT_ROOT))
    from banner import print_startup_banner
    from engine import run_recon
    from planner import build_recon_plan
    from result_utils import print_json_report, print_structured_report


def build_parser():
    parser = argparse.ArgumentParser(
        description="Black Recon CLI for domain, URL, IP, username, and phone analysis."
    )
    parser.add_argument(
        "target",
        nargs="?",
        help="Target to analyze: domain, URL, IP, username, or phone number",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="Print structured JSON output",
    )
    parser.add_argument(
        "--plan",
        action="store_true",
        help="Print a planning-agent task plan instead of running enrichment",
    )
    parser.add_argument(
        "--autonomous",
        action="store_true",
        help="Enable one-click autonomous recon flow",
    )
    return parser


def main(argv=None):
    parser = build_parser()
    args = parser.parse_args(argv)

    if not args.target:
        parser.print_help()
        return

    if not args.json and not args.plan:
        print_startup_banner()

    if args.plan:
        plan = build_recon_plan(args.target.strip(), autonomous=args.autonomous)
        print(json.dumps(plan, indent=2))
        return

    report = run_recon(args.target.strip(), autonomous=args.autonomous)
    if args.json:
        print_json_report(report)
    else:
        print_structured_report(report)


if __name__ == "__main__":
    main()
