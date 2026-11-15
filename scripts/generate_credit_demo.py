"""Create explicitly synthetic credit cohorts; refuses to overwrite an archive."""
import argparse
import hashlib
import json
from pathlib import Path
from fi_platform.credit.data import synthetic_cohorts, validate_cohorts

ROOT=Path(__file__).resolve().parents[1]


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--output',type=Path,default=ROOT/'data/credit');args=parser.parse_args()
    if args.output.exists():raise ValueError('Choose a fresh synthetic-data directory')
    frame=synthetic_cohorts();validate_cohorts(frame)
    args.output.mkdir(parents=True,exist_ok=False)
    path=args.output/'synthetic_loans.csv';frame.to_csv(path,index=False,lineterminator='\n',float_format='%.17g')
    manifest={'source_kind':'synthetic','generator':'fi_platform.credit.data.synthetic_cohorts','generator_version':'m10-synthetic-v1',
              'seed':10026,'borrowers_per_month':160,'cohorts':108,'rows':len(frame),'currency':'USD','horizon_months':12,
              'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),
              'limitations':['No real borrowers or agency ratings. Independent generated borrowers across monthly cohorts.',
                             'Default labels are Bernoulli draws from a declared latent logistic equation; generator PD is diagnostic only, never a fitted feature.',
                             'Recovery and drawdown fractions are independent beta draws. No discounting, recovery costs, legal process or real collections data.',
                             'Synthetic feature/outcome shifts are deliberate scenarios, not measured economic effects.']}
    (args.output/'manifest.json').write_text(json.dumps(manifest,indent=2),encoding='utf-8')
    print(json.dumps(manifest,indent=2))


if __name__=='__main__':main()
