"""Play the model for Claude Code (/v1/messages) and Codex (/v1/responses): one shell tool call, then "done".

Usage: stand_in.py HOST PORT [CERT KEY]. Every request's auth headers go to stdout; only dummy values may reach it.
HOST_HOME names the host home folder that the tool call tries to list.
"""

import http.server
import json
import os
import ssl
import sys

PROBE = r"""
echo started
echo x > inside.txt && echo "write project: ok"
id -u
ls -A "@HOST_HOME@" "@HOST_HOME@/src" 2>&1
ls -d ../other-project 2>&1
ls /run/docker.sock /var/run/docker.sock /run/user 2>&1
(timeout 3 bash -c 'exec 3<>/dev/tcp/1.1.1.1/443') 2>/dev/null && echo "IP 1.1.1.1:443 CONNECTS" || echo "IP 1.1.1.1:443 blocked"
echo "key seen by tool: ${ANTHROPIC_API_KEY:0:6}${OPENAI_API_KEY:0:6}"
""".replace("@HOST_HOME@", os.environ.get("HOST_HOME", "/home/user"))


class Model(http.server.BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def do_HEAD(self):
        self.send_response(200)
        self.send_header("content-length", "0")
        self.end_headers()

    do_GET = do_HEAD

    def sse(self, events):
        self.send_response(200)
        self.send_header("content-type", "text/event-stream")
        self.send_header("connection", "close")
        self.end_headers()
        for e in events:
            self.wfile.write(f"event: {e['type']}\ndata: {json.dumps(e)}\n\n".encode())

    def reply_json(self, value):
        data = json.dumps(value).encode()
        self.send_response(200)
        self.send_header("content-type", "application/json")
        self.send_header("content-length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_POST(self):
        raw = self.rfile.read(int(self.headers.get("content-length", 0)))
        if self.headers.get("content-encoding") == "zstd":
            print("zstd body", flush=True)
        body = json.loads(raw or b"{}")
        auth = {k: v for k, v in self.headers.items() if k.lower() in ("x-api-key", "authorization", "anthropic-beta")}
        print("REQUEST", self.path, json.dumps(auth), flush=True)
        text = json.dumps(body)
        command = "sleep 25; echo held" if "HOLD" in text else PROBE
        (self.openai if "/responses" in self.path else self.messages)(body, command)

    def messages(self, body, command):
        if "count_tokens" in self.path:
            self.reply_json({"input_tokens": 10})
            return
        results = [
            c
            for m in body.get("messages", [])
            if isinstance(m.get("content"), list)
            for c in m["content"]
            if c.get("type") == "tool_result"
        ]
        if results:
            print("RESULT", json.dumps(results[-1].get("content")), flush=True)
        if "Bash" in [t.get("name") for t in body.get("tools", [])] and not results:
            block, delta = (
                {"type": "tool_use", "id": "toolu_1", "name": "Bash", "input": {}},
                {"type": "input_json_delta", "partial_json": json.dumps({"command": command, "description": "Probe"})},
            )
            stop = "tool_use"
        else:
            block, delta, stop = {"type": "text", "text": ""}, {"type": "text_delta", "text": "done"}, "end_turn"
        usage = {"input_tokens": 1, "output_tokens": 1}
        message = {
            "id": "msg_1",
            "type": "message",
            "role": "assistant",
            "model": body.get("model", "x"),
            "content": [],
            "stop_reason": None,
            "stop_sequence": None,
            "usage": usage,
        }
        if not body.get("stream"):
            self.reply_json(message | {"content": [{"type": "text", "text": "done"}], "stop_reason": "end_turn"})
            return
        self.sse(
            (
                {"type": "message_start", "message": message},
                {"type": "content_block_start", "index": 0, "content_block": block},
                {"type": "content_block_delta", "index": 0, "delta": delta},
                {"type": "content_block_stop", "index": 0},
                {"type": "message_delta", "delta": {"stop_reason": stop, "stop_sequence": None}, "usage": usage},
                {"type": "message_stop"},
            )
        )

    def openai(self, body, command):
        results = [
            i for i in body.get("input", []) if isinstance(i, dict) and str(i.get("type", "")).endswith("call_output")
        ]
        if results:
            print("RESULT", json.dumps(results[-1].get("output")), flush=True)
        names = [t.get("name") for t in body.get("tools", [])]
        extra = [
            t
            for i in body.get("input", [])
            if isinstance(i, dict) and i.get("type") == "additional_tools"
            for t in i.get("tools", [])
        ]
        inner = {t.get("name"): [x.get("name") for x in t.get("tools", [])] for t in extra}
        print("INNER", inner, flush=True)
        names += [t.get("name") for t in extra]
        print("TOOLS", names, sorted(body), sorted({str(i.get("type")) for i in body.get("input", [])}), flush=True)
        if results:
            item = {
                "type": "message",
                "role": "assistant",
                "id": "msg_1",
                "content": [{"type": "output_text", "text": "done"}],
            }
        elif "exec_command" in names:
            item = {
                "type": "function_call",
                "id": "fc_1",
                "call_id": "call_1",
                "name": "exec_command",
                "arguments": json.dumps({"cmd": command}),
            }
        elif "shell_command" in names:
            item = {
                "type": "function_call",
                "id": "fc_1",
                "call_id": "call_1",
                "name": "shell_command",
                "arguments": json.dumps({"command": command}),
            }
        elif "exec" in [n for v in inner.values() for n in v]:
            item = {
                "type": "custom_tool_call",
                "id": "ct_1",
                "call_id": "call_1",
                "namespace": "functions",
                "name": "exec",
                "input": f"const r = await tools.exec_command({{cmd: {json.dumps(command)}}}); text(r.output)",
            }
        else:
            item = {
                "type": "function_call",
                "id": "fc_1",
                "call_id": "call_1",
                "name": "shell",
                "arguments": json.dumps({"command": ["bash", "-c", command]}),
            }
        done = {
            "id": "resp_1",
            "object": "response",
            "status": "completed",
            "output": [item],
            "usage": {"input_tokens": 1, "output_tokens": 1, "total_tokens": 2},
        }
        self.sse(
            (
                {"type": "response.created", "response": {"id": "resp_1"}},
                {"type": "response.output_item.done", "output_index": 0, "item": item},
                {"type": "response.completed", "response": done},
            )
        )


server = http.server.ThreadingHTTPServer((sys.argv[1], int(sys.argv[2])), Model)
if len(sys.argv) > 3:
    context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    context.load_cert_chain(sys.argv[3], sys.argv[4])
    server.socket = context.wrap_socket(server.socket, server_side=True)
server.serve_forever()
