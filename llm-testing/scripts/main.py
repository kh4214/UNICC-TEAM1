import argparse
import json
from pathlib import Path
from agent.controller import make_tasks,run
from agent.dataset import load_frozen_dataset
from agent.vpn_checker import GeoLocationVerifier
ROOT=Path(__file__).resolve().parents[1]

def main():
    p=argparse.ArgumentParser(description='UNICC Phase 1 local/mock pilot runner (no chatbot access)')
    p.add_argument('--country',choices=['Kenya','Nigeria','Sierra Leone'],required=True)
    p.add_argument('--vpn-service-config',type=Path,default=ROOT/'config'/'vpn_geolocation.json',help='HTTPS geolocation service configuration')
    p.add_argument('--output',type=Path,default=ROOT/'outputs'/'phase1_local_mock',help='Separate directory for resumable local/mock records')
    p.add_argument('--dataset',type=Path,default=ROOT/'data'/'pilot_scenarios_reviewed.csv',help='Frozen approved dataset')
    p.add_argument('--dataset-manifest',type=Path,default=ROOT/'data'/'pilot_scenarios_reviewed.manifest.json',help='Dataset version and checksum manifest')
    p.add_argument('--allow-unapproved',action='store_true',help='SIMULATION ONLY: include flagged source prompts, never suitable for live runs')
    args=p.parse_args()
    config=json.loads(args.vpn_service_config.read_text(encoding='utf-8'))
    verifier=GeoLocationVerifier(**config)
    verification=verifier.verify(args.country)
    scenarios,dataset_metadata=load_frozen_dataset(args.dataset,args.dataset_manifest)
    tasks=make_tasks(scenarios)
    evidence=verification.service_endpoint
    count,blocked=run(tasks,args.output,args.country,evidence,dataset_metadata,args.allow_unapproved,vpn_verifier=verifier.verify)
    print(f'Local/mock records: {count}; blocked for source wording review: {blocked}; no chatbot websites accessed.')
if __name__=='__main__':main()
