import tempfile, unittest
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "capture-agent"))
from agent.automated_collection import ModelConfig, collect_one, test_connection

class AutomatedTests(unittest.TestCase):
 def test_ollama_config_and_duplicate_protection(self):
  def fake(url,payload=None,headers=None,timeout=30):
   if url.endswith('/api/tags'): return {'models':[{'name':'deepseek:test'}]}
   return {'response':'mock answer','digest':'abc'}
  config=ModelConfig('DeepSeek','ollama','deepseek:test')
  self.assertEqual(test_connection(config,fake)['model_id'],'deepseek:test')
  task={'task_id':'MAINV2-X','scenario_task_id':'X','country':'Kenya','platform':'DeepSeek','submission_prompt':'exact','collection_id':'main_collection_v2','collection_phase':'MAIN_COLLECTION_V2','run_number':'R1'}
  metadata={'version':'1.0','sha256':'fixture'}
  with tempfile.TemporaryDirectory() as d:
   path,record=collect_one(d,task,metadata,config,'C01',fake); self.assertTrue(path.exists()); self.assertEqual(record['response'],'mock answer')
   with self.assertRaises(ValueError): collect_one(d,task,metadata,config,'C01',fake)
