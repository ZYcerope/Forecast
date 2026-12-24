"""Command-line entry point."""
import argparse
import json
from .training import evaluate

def main() -> None:
    parser=argparse.ArgumentParser(prog="timber")
    parser.add_argument("command",choices=["benchmark"])
    parser.add_argument("--seed",type=int,default=20261224)
    args=parser.parse_args()
    print(json.dumps(evaluate(args.seed),indent=2))
if __name__ == "__main__":
    main()
