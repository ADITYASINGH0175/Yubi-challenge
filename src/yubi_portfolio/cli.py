import argparse

from .engine import PortfolioOrchestrator


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Run the autonomous portfolio simulation")
    parser.add_argument("--accounts", type=int, default=50)
    parser.add_argument("--days", type=int, default=504)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--benchmark", action="store_true")
    return parser


def main() -> None:
    args = build_parser().parse_args()
    if args.accounts < 1 or args.days < 1:
        raise SystemExit("--accounts and --days must be positive")

    result = PortfolioOrchestrator(args.accounts, args.days, args.seed).run()
    print(f"Simulation complete: {result['accounts']} accounts, {result['days']} trading days")
    print(f"Approved trades: {result['approved_trades']}")
    print(f"Rejected trades: {result['rejected_trades']}")
    print(f"Compliance breaches: {result['compliance_breaches']}")
    print(f"Mean ending value: ${result['mean_ending_value']:,.2f}")
    print(f"Runtime: {result['elapsed_seconds']:.3f}s")
    if args.benchmark:
        import json
        print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
