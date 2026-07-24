import argparse
import json

from src.pipeline import run_pipeline
from src.quality import check


def main():
    parser = argparse.ArgumentParser(description="Supplier Risk Scorecard — Data Collection")
    parser.add_argument("company", help="Supplier company name")
    args = parser.parse_args()

    data = run_pipeline(args.company)
    print(json.dumps(data, indent=2, default=str))

    print("\n" + "=" * 60)
    print("DATA QUALITY REPORT")
    print("=" * 60)
    reports = check(data["sources"])
    for collector_name, report in reports.items():
        status = "PASS" if report.passed else "FAIL"
        print(f"\n{collector_name} [{status}]")
        print(f"  Source:       {report.source_name}")
        print(f"  Company:      {report.company}")
        print(f"  Collected:    {report.collected_at}")
        print(f"  Rows:         {report.row_count}")
        print(f"  Completeness: {report.completeness:.1%}")
        print(f"  Freshness:    {report.freshness_days} days" if report.freshness_days is not None else "  Freshness:    N/A")
        if report.errors:
            print(f"  Errors ({len(report.errors)}):")
            for err in report.errors:
                print(f"    - {err['field']}: {err['error']}")


if __name__ == "__main__":
    main()
