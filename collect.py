import argparse

from src.pipeline import run_pipeline


def main():
    parser = argparse.ArgumentParser(description="Supplier Risk Scorecard — Data Collection")
    parser.add_argument("company", help="Supplier company name")
    parser.add_argument("--output-dir", default="data", help="Output directory (default: data)")
    parser.add_argument("--validate", action="store_true", help="Run schema validation")
    args = parser.parse_args()

    data = run_pipeline(args.company, output_dir=args.output_dir, validate=args.validate)

    print("\n" + "=" * 60)
    print("SAVED FILES")
    print("=" * 60)
    for collector_name, source in data["sources"].items():
        if source.bronze_path:
            print(f"  Bronze: {source.bronze_path}")
        if source.silver_path:
            print(f"  Silver: {source.silver_path}")

    print("\n" + "=" * 60)
    print("DATA QUALITY REPORT")
    print("=" * 60)
    if "quality" in data:
        reports = data["quality"]
    else:
        from src.quality import check
        reports = check(data["sources"])

    for collector_name, report in reports.items():
        status = "PASS" if report.passed else "FAIL"
        print(f"\n{collector_name} [{status}]")
        print(f"  Source:       {report.source_name}")
        print(f"  Company:      {report.company}")
        print(f"  Collected:    {report.collected_at}")
        print(f"  Rows:         {report.row_count}")
        print(f"  Completeness: {report.completeness:.1%}")
        print(f"  Coverage:     {report.coverage:.1%}")
        print(f"  Freshness:    {report.freshness_days} days" if report.freshness_days is not None else "  Freshness:    N/A")
        if report.errors:
            print(f"  Errors ({len(report.errors)}):")
            for err in report.errors:
                print(f"    - {err['field']}: {err['error']}")


if __name__ == "__main__":
    main()
