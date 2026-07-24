import argparse
import json

from src.pipeline import run_pipeline


def main():
    parser = argparse.ArgumentParser(description="Supplier Risk Scorecard — Data Collection")
    parser.add_argument("company", help="Supplier company name")
    args = parser.parse_args()

    data = run_pipeline(args.company)
    print(json.dumps(data, indent=2, default=str))


if __name__ == "__main__":
    main()
