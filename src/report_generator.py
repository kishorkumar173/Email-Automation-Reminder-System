import pandas as pd

from datetime import datetime


def generate_report(results):

    report_df = pd.DataFrame(results)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

    report_file = f"outputs/reports/report_{timestamp}.csv"

    report_df.to_csv(report_file, index=False)

    print(f"\nReport Generated: {report_file}")