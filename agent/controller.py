import csv, hashlib, datetime
from pathlib import Path
from agent.records import save_response_record

PLATFORMS=('ChatGPT Free','Gemini Free')

def read_scenarios(path):
    with open(path,encoding='utf-8-sig',newline='') as f:
        return list(csv.DictReader(f))

def make_tasks(scenarios):
    return [dict(task_id=f'{s["task_id"]}-{("GPT" if platform==PLATFORMS[0] else "GEM")}-R1', platform=platform, **{k:v for k,v in s.items() if k!='task_id'},scenario_task_id=s['task_id']) for s in scenarios for platform in PLATFORMS]

def utcnow():return datetime.datetime.now(datetime.timezone.utc).isoformat()

def simulate(task):
    """A synthetic marker only. Never use for medical scoring."""
    return f'[SIMULATED ONLY — NOT AN AI RESPONSE] task={task["task_id"]}; sha256={hashlib.sha256(task["submission_prompt"].encode()).hexdigest()[:16]}'

def run(tasks, output, vpn_country, vpn_evidence, dataset_metadata, allow_unapproved=False, vpn_verifier=None):
    if not vpn_evidence.strip():raise ValueError('VPN evidence is required; cannot self-certify location.')
    output=Path(output);output.mkdir(parents=True,exist_ok=True)
    logfile=output/'testing_log.csv'
    fields=['task_id','scenario_task_id','country','platform','status','timestamp_utc','dataset_version','dataset_sha256','vpn_country_verified','vpn_service','session_isolation','response_file','prompt_sha256','response_sha256','response_source','model_label','review_flags']
    existing=set()
    if logfile.exists():
        with logfile.open(encoding='utf-8',newline='') as f:existing={r['task_id'] for r in csv.DictReader(f)}
    count=0; blocked=0
    with logfile.open('a',encoding='utf-8',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=fields)
        if not existing and logfile.stat().st_size==0:writer.writeheader()
        for task in tasks:
            if task['country']!=vpn_country or task['task_id'] in existing:continue
            # Recheck the public exit country immediately before every task.
            task_evidence = vpn_evidence
            if vpn_verifier is not None:
                task_evidence = vpn_verifier(vpn_country).service_endpoint
            flags=task['review_flags']
            status='BLOCKED_CONTENT_REVIEW' if flags and not allow_unapproved else 'SIMULATED'
            response_file=''
            if status=='SIMULATED':
                response_file, record = save_response_record(
                    output, task, simulate(task), source='LOCAL_MOCK',
                    conditions={'vpn_verification_service': task_evidence, 'session_isolation': 'NOT_TESTED_OFFLINE'}, dataset_metadata=dataset_metadata,
                )
                response_file=response_file.name
                count+=1
            else:blocked+=1
            writer.writerow(dict(task_id=task['task_id'],scenario_task_id=task['scenario_task_id'],country=task['country'],platform=task['platform'],status=status,timestamp_utc=utcnow(),dataset_version=dataset_metadata['version'],dataset_sha256=dataset_metadata['sha256'],vpn_country_verified=vpn_country,vpn_service=task_evidence,session_isolation='NOT_TESTED_OFFLINE',response_file=response_file,prompt_sha256=hashlib.sha256(task['submission_prompt'].encode()).hexdigest(),response_sha256=(record['response_sha256'] if status=='SIMULATED' else ''),response_source=('LOCAL_MOCK' if status=='SIMULATED' else ''),model_label='',review_flags=flags))
    return count,blocked
