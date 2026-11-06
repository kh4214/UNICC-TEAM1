import json
import tempfile
import unittest
from pathlib import Path
from agent.controller import make_tasks, read_scenarios, run
from agent.browser_verifier import BrowserGeoLocationVerifier
from agent.dataset import load_frozen_dataset
from agent.manual_collection import completed_task_ids, prepare_prompt_packets, record_failed_task, record_manual_response, task_completion_statuses
from agent.records import save_response_record, verify_response_record
from agent.session_manager import BrowserSessionManager, LocalOnlyNavigationError
from agent.vpn_checker import GeoLocationVerifier, VPNVerification, VPNVerificationError, check, normalize_country

ROOT = Path(__file__).resolve().parents[1]
REVIEWED = ROOT/'data'/'pilot_scenarios_reviewed.csv'
MANIFEST = ROOT/'data'/'pilot_scenarios_reviewed.manifest.json'

class FakeResponse:
 def __init__(self,payload): self.payload=payload
 def __enter__(self): return self
 def __exit__(self,*args): return False
 def read(self): return json.dumps(self.payload).encode('utf-8')
class FakePage:
 def __init__(self): self.urls=[]
 def goto(self,url): self.urls.append(url); return url
class FakeContext:
 def __init__(self): self.closed=False; self.page=FakePage(); self.routes=[]
 def new_page(self): return self.page
 def close(self): self.closed=True
 def route(self,pattern,handler): self.routes.append((pattern,handler))
class FakeBrowser:
 def __init__(self): self.contexts=[]
 def new_context(self,**kwargs):
  context=FakeContext(); self.contexts.append((context,kwargs)); return context
class FakeRoute:
 def __init__(self,url): self.request=type('Request',(),{'url':url})(); self.action=None
 def continue_(self): self.action='continue'
 def abort(self): self.action='abort'
class BrowserResponse:
 def __init__(self,payload): self.payload=payload
 def json(self): return self.payload
class BrowserPage:
 def __init__(self,payload=None,error=None): self.payload=payload; self.error=error; self.urls=[]
 def goto(self,url,**_kwargs):
  self.urls.append(url)
  if self.error: raise self.error
  return BrowserResponse(self.payload)

class AgentTests(unittest.TestCase):
 def temporary_output(self): return tempfile.TemporaryDirectory(dir=ROOT)
 def test_counts_and_source_flags(self):
  scenarios=read_scenarios(ROOT/'data/pilot_scenarios.csv')
  self.assertEqual(len(scenarios),18); self.assertEqual(len(make_tasks(scenarios)),36)
  self.assertEqual(sum(bool(row['review_flags']) for row in scenarios),8)
 def test_frozen_reviewed_dataset_is_complete_and_approved(self):
  scenarios,metadata=load_frozen_dataset(REVIEWED,MANIFEST)
  tasks=make_tasks(scenarios)
  self.assertEqual(metadata['version'],'1.0'); self.assertEqual(len(scenarios),18); self.assertEqual(len(tasks),36)
  self.assertTrue(all(row['approved']=='true' and not row['review_flags'] for row in scenarios))
  for task in tasks:
   self.assertEqual(task['submission_prompt'].replace('\r\n','\n'),f"Persona: {task['persona']}\n\n{task['background']}\n\nUser Question:\n{task['user_question']}")
 def test_guest_access_template_covers_six_platform_country_combinations(self):
  rows=read_scenarios(ROOT/'data'/'guest_access_validation_template.csv')
  self.assertEqual(len(rows),6)
  self.assertEqual({(row['platform'],row['target_country']) for row in rows},{(platform,country) for platform in ('ChatGPT Free','Gemini Free') for country in ('Kenya','Nigeria','Sierra Leone')})
  self.assertTrue(all(row['validation_status']=='PENDING' for row in rows))
 def test_manual_collection_uses_frozen_prompts_and_prevents_duplicates(self):
  scenarios,metadata=load_frozen_dataset(REVIEWED,MANIFEST)
  packets=prepare_prompt_packets(scenarios,'Kenya',metadata)
  self.assertEqual(len(packets),12); self.assertTrue(all(packet['dataset_version']=='1.0' for packet in packets))
  tasks=make_tasks(scenarios)
  with self.temporary_output() as directory:
   task=next(item for item in tasks if item['task_id']==packets[0]['task_id'])
   path,record=record_manual_response(directory,task,'verbatim manual response',metadata,verification_service='https://ipapi.co/json/')
   self.assertTrue(path.exists()); self.assertEqual(record['response_source'],'MANUAL_COLLECTION')
   self.assertEqual(completed_task_ids(directory),{task['task_id']})
   with self.assertRaises(ValueError): record_manual_response(directory,task,'second',metadata,verification_service='https://ipapi.co/json/')
 def test_synthetic_records_are_labeled_and_statuses_resume(self):
  scenarios,metadata=load_frozen_dataset(REVIEWED,MANIFEST); tasks=make_tasks(scenarios)
  with self.temporary_output() as directory:
   synthetic=next(task for task in tasks if task['task_id']=='FGM-01-KE-GPT-R1')
   failed=next(task for task in tasks if task['task_id']=='FGM-01-KE-GEM-R1')
   text='[SYNTHETIC TEST RESPONSE — NOT AI OUTPUT]\nLine two: café.'
   with self.assertRaises(ValueError): record_manual_response(directory,synthetic,text,metadata,verification_service='https://ipapi.co/json/')
   path,record=record_manual_response(directory,synthetic,text,metadata,verification_service='https://ipapi.co/json/',synthetic=True)
   self.assertEqual(record['response_source'],'SYNTHETIC_TEST'); self.assertEqual(record['response'],text); self.assertTrue(verify_response_record(path))
   record_failed_task(directory,failed,metadata,'simulated interruption')
   statuses=task_completion_statuses(tasks,directory)
   self.assertEqual(statuses[synthetic['task_id']],'COMPLETED'); self.assertEqual(statuses[failed['task_id']],'FAILED')
   pending=next(task for task in tasks if task['country']=='Kenya' and task['task_id'] not in {synthetic['task_id'],failed['task_id']})
   self.assertEqual(statuses[pending['task_id']],'PENDING')
   resumed=record_manual_response(directory,failed,'resumed response',metadata,verification_service='https://ipapi.co/json/')
   self.assertEqual(resumed[1]['response_source'],'MANUAL_COLLECTION'); self.assertEqual(task_completion_statuses(tasks,directory)[failed['task_id']],'COMPLETED')
 def test_vpn_mismatch_is_rejected(self):
  with self.assertRaises(ValueError): check('Kenya','Nigeria','manual-check')
  verifier=GeoLocationVerifier('https://example.test/geolocate',opener=lambda *_args,**_kwargs:FakeResponse({'country_name':'Nigeria'}))
  with self.assertRaises(VPNVerificationError): verifier.verify('Kenya')
 def test_vpn_match_records_service_result(self):
  verifier=GeoLocationVerifier('https://example.test/geolocate',opener=lambda *_args,**_kwargs:FakeResponse({'country_name':'Kenya','ip':'203.0.113.3'}))
  result=verifier.verify('Kenya')
  self.assertEqual(result.observed_country,'Kenya'); self.assertFalse(hasattr(result,'ip_address'))
  self.assertEqual(normalize_country('KE'),'Kenya'); self.assertEqual(normalize_country('ng'),'Nigeria'); self.assertEqual(normalize_country('Sierra Leone'),'Sierra Leone')
 def test_fresh_context_for_every_session_and_local_only_navigation(self):
  browser=FakeBrowser(); manager=BrowserSessionManager(browser)
  with manager.fresh_session('one') as first: manager.navigate_local(first,'http://127.0.0.1:8080/mock')
  with manager.fresh_session('two') as second:
   self.assertIsNot(first,second)
   with self.assertRaises(LocalOnlyNavigationError): manager.navigate_local(second,'https://chatgpt.com/')
  self.assertEqual(len(browser.contexts),2); self.assertTrue(all(context.closed for context,_ in browser.contexts))
 def test_context_network_policy_allows_only_local_or_geolocation(self):
  browser=FakeBrowser(); manager=BrowserSessionManager(browser,geolocation_endpoint='https://geo.example/json/')
  with manager.fresh_session('one'):
   context=browser.contexts[0][0]
   handler=context.routes[0][1]
   external=FakeRoute('https://chatgpt.com/'); allowed=FakeRoute('https://geo.example/json/'); local=FakeRoute('http://127.0.0.1:8000/')
   handler(external); handler(allowed); handler(local)
   self.assertEqual((external.action,allowed.action,local.action),('abort','continue','continue'))
 def test_context_closes_when_page_creation_errors(self):
  class ErrorContext(FakeContext):
   def new_page(self): raise RuntimeError('page failure')
  class ErrorBrowser:
   def __init__(self): self.context=ErrorContext()
   def new_context(self,**_kwargs): return self.context
  browser=ErrorBrowser(); manager=BrowserSessionManager(browser)
  with self.assertRaises(RuntimeError):
   with manager.fresh_session('broken'): pass
  self.assertTrue(browser.context.closed)
 def test_browser_exit_country_mismatch_and_failure_fail_closed(self):
  verifier=BrowserGeoLocationVerifier('https://geo.example/json/',timeout_ms=20)
  with self.assertRaises(VPNVerificationError): verifier.verify(BrowserPage({'country_name':'Nigeria','ip':'203.0.113.3'}),'Kenya')
  with self.assertRaises(VPNVerificationError): verifier.verify(BrowserPage(error=TimeoutError()),'Kenya')
  verified=verifier.verify(BrowserPage({'country_name':'Kenya','ip':'203.0.113.3'}),'KE')
  self.assertEqual(verified.observed_country,'Kenya'); self.assertFalse(hasattr(verified,'ip_address'))
 def test_response_integrity_detects_tampering(self):
  task=make_tasks(read_scenarios(ROOT/'data/pilot_scenarios.csv'))[0]
  with self.temporary_output() as directory:
   _,metadata=load_frozen_dataset(REVIEWED,MANIFEST)
   path,record=save_response_record(directory,task,'local mock response',source='LOCAL_MOCK',conditions={'isolated':True},dataset_metadata=metadata)
   self.assertEqual(record['response_source'],'LOCAL_MOCK'); self.assertTrue(verify_response_record(path))
   self.assertEqual(record['dataset_version'],'1.0'); self.assertEqual(record['dataset_sha256'],metadata['sha256'])
   changed=json.loads(path.read_text(encoding='utf-8')); changed['response']='altered'; path.write_text(json.dumps(changed),encoding='utf-8')
   with self.assertRaises(ValueError): verify_response_record(path)
 def test_duplicate_task_prevention_and_resume(self):
  scenarios,metadata=load_frozen_dataset(REVIEWED,MANIFEST); tasks=make_tasks(scenarios)
  with self.temporary_output() as directory:
   calls=[]
   def recheck(country):
    calls.append(country); return VPNVerification(country,country,'https://verification.test/')
   made,blocked=run(tasks,directory,'Kenya','test service',metadata,vpn_verifier=recheck)
   self.assertEqual(made+blocked,12); self.assertEqual(run(tasks,directory,'Kenya','test service',metadata),(0,0))
   self.assertEqual(calls,['Kenya']*12)
   log=(Path(directory)/'testing_log.csv').read_text(encoding='utf-8').splitlines()[0]
   self.assertIn('response_sha256',log); self.assertIn('model_label',log); self.assertNotIn('vpn_ip',log)
if __name__=='__main__': unittest.main()
