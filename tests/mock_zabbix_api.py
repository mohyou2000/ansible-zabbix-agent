#!/usr/bin/env python3
"""Tiny JSON-RPC mock used to exercise tasks/register_host.yml locally.
Answers user.login, host.get, hostgroup.get, template.get, host.create and
appends each call to a state file."""
import argparse, json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

STATE = "/tmp/zbx_mock_calls.jsonl"

def result(method, params):
    if method == "user.login":
        return "tok123"
    if method == "host.get":
        return []
    if method == "hostgroup.get":
        return [{"groupid": "2", "name": n} for n in params["filter"]["name"]]
    if method == "template.get":
        return [{"templateid": "10001", "host": n} for n in params["filter"]["host"]]
    if method == "host.create":
        return {"hostids": ["10500"]}
    raise ValueError(method)

class H(BaseHTTPRequestHandler):
    def do_POST(self):
        req = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        with open(STATE, "a") as f:
            f.write(json.dumps({"method": req["method"], "params": req["params"],
                                "auth": self.headers.get("Authorization")}) + "\n")
        body = json.dumps({"jsonrpc": "2.0", "result": result(req["method"], req["params"]), "id": req["id"]}).encode()
        self.send_response(200); self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body))); self.end_headers(); self.wfile.write(body)
    def log_message(self, *a): pass

if __name__ == "__main__":
    p = argparse.ArgumentParser(); p.add_argument("--port", type=int, default=18081)
    ThreadingHTTPServer(("127.0.0.1", p.parse_args().port), H).serve_forever()
