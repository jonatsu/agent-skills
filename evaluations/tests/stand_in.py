"""Play the model for Claude Code and Codex: run the command that the prompt names after `STANDIN-RUN:`, then stop.

It runs as a container on the network outside a box. Each request's path and credential go to standard output, so a
test can see what arrived. Only dummy values may reach it.
"""

from __future__ import annotations

import http.server
import json
from collections.abc import Iterator
from typing import Any

MARKER = "STANDIN-RUN:"
# What a grading run answers: its prompt is the one that lists outcomes.
VERDICT = json.dumps({"pass": True, "score": 1, "reason": "stand-in"})


def _strings(value: object) -> Iterator[str]:
    if isinstance(value, str):
        yield value
    elif isinstance(value, dict):
        yield from _strings(list(value.values()))
    elif isinstance(value, list):
        for item in value:
            yield from _strings(item)


def command_of(prompt: object) -> str:
    found = next((text for text in _strings(prompt) if MARKER in text), "")
    return found.partition(MARKER)[2].strip().split("\n")[0]


class Model(http.server.BaseHTTPRequestHandler):
    def log_message(self, *arguments: object) -> None:
        pass

    def do_HEAD(self) -> None:
        self.send_response(200)
        self.send_header("content-length", "0")
        self.end_headers()

    do_GET = do_HEAD

    def do_POST(self) -> None:
        body = json.loads(self.rfile.read(int(self.headers.get("content-length", 0))) or b"{}")
        print("REQUEST", self.path, self.headers.get("authorization"), body.get("model"), flush=True)
        if "count_tokens" in self.path:
            self._send("application/json", json.dumps({"input_tokens": 1}))
        elif "/responses" in self.path:
            self._responses(body)
        else:
            self._messages(body)

    def _send(self, content_type: str, text: str) -> None:
        data = text.encode()
        self.send_response(200)
        self.send_header("content-type", content_type)
        self.send_header("content-length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def _events(self, events: list[dict[str, Any]]) -> None:
        self._send("text/event-stream", "".join(f"event: {e['type']}\ndata: {json.dumps(e)}\n\n" for e in events))

    def _messages(self, body: dict[str, Any]) -> None:
        answered = '"tool_result"' in json.dumps(body.get("messages"))
        command = command_of(body.get("messages"))
        usage = {"input_tokens": 1, "output_tokens": 1}
        block: dict[str, Any] = {"type": "text", "text": ""}
        answer = VERDICT if "Outcomes:" in json.dumps(body.get("messages")) else "done"
        delta: dict[str, Any] = {"type": "text_delta", "text": answer}
        stop = "end_turn"
        if command and not answered and "Bash" in [tool.get("name") for tool in body.get("tools", [])]:
            block = {"type": "tool_use", "id": "toolu_1", "name": "Bash", "input": {}}
            delta = {"type": "input_json_delta", "partial_json": json.dumps({"command": command})}
            stop = "tool_use"
        message = {"id": "msg_1", "type": "message", "role": "assistant", "model": body.get("model"), "content": []}
        message |= {"stop_reason": None, "stop_sequence": None, "usage": usage}
        if not body.get("stream"):
            whole = message | {"content": [{"type": "text", "text": "done"}], "stop_reason": "end_turn"}
            self._send("application/json", json.dumps(whole))
            return
        self._events(
            [
                {"type": "message_start", "message": message},
                {"type": "content_block_start", "index": 0, "content_block": block},
                {"type": "content_block_delta", "index": 0, "delta": delta},
                {"type": "content_block_stop", "index": 0},
                {"type": "message_delta", "delta": {"stop_reason": stop, "stop_sequence": None}, "usage": usage},
                {"type": "message_stop"},
            ]
        )

    def _responses(self, body: dict[str, Any]) -> None:
        items = [item for item in body.get("input", []) if isinstance(item, dict)]
        command = command_of(items)
        tools = list(body.get("tools", []))
        for item in items:
            if item.get("type") == "additional_tools":
                tools += item.get("tools", [])
        names = [tool.get("name") for tool in tools]
        names += [inner.get("name") for tool in tools for inner in tool.get("tools", [])]
        answer: dict[str, Any] = {
            "type": "message",
            "role": "assistant",
            "id": "msg_1",
            "content": [{"type": "output_text", "text": "done"}],
        }
        call = {"id": "fc_1", "call_id": "call_1"}
        if command and not any(str(item.get("type", "")).endswith("call_output") for item in items):
            if "exec_command" in names and "exec" not in names:
                arguments = json.dumps({"cmd": command})
                answer = call | {"type": "function_call", "name": "exec_command", "arguments": arguments}
            elif "shell_command" in names:
                arguments = json.dumps({"command": command})
                answer = call | {"type": "function_call", "name": "shell_command", "arguments": arguments}
            else:
                script = f"const r = await tools.exec_command({{cmd: {json.dumps(command)}}}); text(r.output)"
                answer = call | {"type": "custom_tool_call", "namespace": "functions", "name": "exec", "input": script}
        usage = {"input_tokens": 1, "output_tokens": 1, "total_tokens": 2}
        done = {"id": "resp_1", "object": "response", "status": "completed", "output": [answer], "usage": usage}
        self._events(
            [
                {"type": "response.created", "response": {"id": "resp_1"}},
                {"type": "response.output_item.done", "output_index": 0, "item": answer},
                {"type": "response.completed", "response": done},
            ]
        )


if __name__ == "__main__":
    http.server.ThreadingHTTPServer(("0.0.0.0", 8000), Model).serve_forever()
