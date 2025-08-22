import json
import os
import time
import socket
from datetime import datetime, timezone
 
import psutil
import requests
 
CONFIG_PATHS = [
    os.path.join(os.path.dirname(__file__), "config.json"),  # alongside script/exe
    os.path.join(os.getcwd(), "config.json"),
]
 
 
def load_config():
    cfg = {
    "backend_url": "http://127.0.0.1:8001/api/v1/ingest/",
            "api_key": "change-this-agent-key",
            "interval_seconds": 0,
            "verify_tls": True,
        }
    for p in CONFIG_PATHS:
        if os.path.exists(p):
            try:
                with open(p, "r", encoding="utf-8") as f:
                    cfg.update(json.load(f))
            except Exception:
                pass
    return cfg
 
 
def collect_processes():
    # first call to cpu_percent establishes measurement baseline
    for proc in psutil.process_iter(attrs=["pid", "ppid", "name"]):
        try:
            proc.cpu_percent(None)
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            continue
    time.sleep(0.2)  # small interval to sample CPU usage
 
    procs = []
    for proc in psutil.process_iter(attrs=["pid", "ppid", "name", "memory_info"]):
        try:
            info = proc.info
            cpu = proc.cpu_percent(None)
            mem = info.get("memory_info")
            procs.append({
                "pid": info.get("pid"),
                "ppid": info.get("ppid"),
                "name": info.get("name") or "",
                "cpu_percent": float(cpu) if cpu is not None else None,
                "mem_rss": int(mem.rss) if mem else None,
                "mem_percent": float(proc.memory_percent()) if proc else None,
            })
        except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
            continue
    return procs
 
 
def send_snapshot(cfg):
    payload = {
        "hostname": socket.gethostname(),
"captured_at": datetime.now(timezone.utc).isoformat(),
        "processes": collect_processes(),
    }
    headers = {"Content-Type": "application/json", "X-API-KEY": cfg["api_key"]}
    resp = requests.post(cfg["backend_url"], headers=headers, json=payload, verify=cfg.get("verify_tls", True), timeout=20)
    resp.raise_for_status()
    return resp.json()
 
 
def main():
    cfg = load_config()
    interval = max(0, int(cfg.get("interval_seconds", 0)))
    while True:
        try:
            res = send_snapshot(cfg)
            print("Sent snapshot:", res)
        except Exception as e:
            print("Error sending snapshot:", e)
        if interval <= 0:
            break
        time.sleep(interval)
 
 
if __name__ == "__main__":
    main()