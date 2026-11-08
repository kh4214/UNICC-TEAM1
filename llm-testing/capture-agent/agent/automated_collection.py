"""Configurable sequential DeepSeek/Llama collection; no models are downloaded."""
import json, os, platform, time
from dataclasses import dataclass
from pathlib import Path
from urllib.request import Request, urlopen
from agent.records import save_response_record

@dataclass
class ModelConfig:
    family: str
    method: str  # ollama or cloud
    model_id: str
    base_url: str = ""
    api_key_env: str = ""
    timeout_seconds: int = 120
    parameters: dict = None

def _request(url, payload=None, headers=None, timeout=30):
    data = json.dumps(payload).encode() if payload is not None else None
    req = Request(url, data=data, headers=headers or {}, method="POST" if data else "GET")
    with urlopen(req, timeout=timeout) as response:
        return json.loads(response.read().decode())

def discover_ollama(base_url="http://127.0.0.1:11434"):
    return [item.get("name") for item in _request(base_url.rstrip("/")+"/api/tags").get("models", [])]

def test_connection(config, request_fn=_request):
    if not config.model_id: raise ValueError("Select or enter an exact model ID.")
    base = (config.base_url or ("http://127.0.0.1:11434" if config.method == "ollama" else "")).rstrip("/")
    if not base: raise ValueError("A cloud API base URL is required.")
    if config.method == "ollama":
        models = [x.get("name") for x in request_fn(base+"/api/tags").get("models", [])]
        if config.model_id not in models: raise ValueError("Configured Ollama model is not installed.")
        return {"provider":"ollama","endpoint_type":"local","model_id":config.model_id}
    key = os.getenv(config.api_key_env or "")
    if not key: raise ValueError("Cloud API key environment variable is not set.")
    request_fn(base+"/models", headers={"Authorization":f"Bearer {key}"})
    return {"provider":"openai_compatible","endpoint_type":"cloud","model_id":config.model_id}

def generate(config, prompt, request_fn=_request):
    base=(config.base_url or "http://127.0.0.1:11434").rstrip("/"); params=config.parameters or {}
    if config.method == "ollama":
        result=request_fn(base+"/api/generate", {"model":config.model_id,"prompt":prompt,"stream":False,"options":params}, timeout=config.timeout_seconds)
        return result.get("response",""), {"model_digest":result.get("digest"),"provider_metadata":{k:result.get(k) for k in ("total_duration","eval_count")}}
    key=os.getenv(config.api_key_env or ""); result=request_fn(base+"/chat/completions", {"model":config.model_id,"messages":[{"role":"user","content":prompt}], **params}, {"Authorization":f"Bearer {key}","Content-Type":"application/json"}, config.timeout_seconds)
    return result["choices"][0]["message"]["content"], {"provider_metadata":result.get("usage",{})}

def collect_one(output_dir, task, metadata, config, operator_id, request_fn=_request):
    destination=Path(output_dir)/f"{task['task_id']}.json"
    if destination.exists(): raise ValueError("Task already completed; refusing duplicate submission.")
    started=time.monotonic(); response, provider=generate(config,task["submission_prompt"],request_fn)
    if not response or not response.strip(): raise ValueError("Model returned an empty response.")
    path, record=save_response_record(output_dir,task,response,source="AUTHORIZED_AUTOMATED_COLLECTION",conditions={"collection_mode":"SEQUENTIAL_AUTOMATED","model_family":config.family,"execution":config.method,"base_url":config.base_url,"generation_parameters":config.parameters or {},"duration_seconds":round(time.monotonic()-started,3),"host_os":platform.platform(),**provider},dataset_metadata=metadata,model_label=config.model_id,collector_id=operator_id)
    return path,record
