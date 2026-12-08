import argparse
import json
from pathlib import Path
import pandas as pd
from netshield.model import synthetic, train


def main():
    parser = argparse.ArgumentParser(description='Offline network-flow classification lab')
    parser.add_argument('--csv',type=Path,help='Optional labelled, authorised flow-record CSV')
    parser.add_argument('--output',type=Path,help='Write evaluation JSON')
    args = parser.parse_args()
    data = pd.read_csv(args.csv) if args.csv else synthetic()
    _, report = train(data,'user-provided CSV (provenance not verified)' if args.csv else 'synthetic demo (not real traffic)')
    result = json.dumps(report,indent=2)
    if args.output:
        args.output.write_text(result+'\n')
    print(result)


if __name__ == '__main__':
    main()
