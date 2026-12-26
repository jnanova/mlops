"""Tests of mcpshop.py (Lab 13). Run: make test (or python3 test_mcpshop.py)."""
import io
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "common"))
from labtest import check, report  # noqa: E402
import agent  # noqa: E402
import mcpshop as M  # noqa: E402

V = "io.modelcontextprotocol/"

# 13.1
r = M.request("tools/list", None, 7)
check(r["jsonrpc"] == "2.0" and r["id"] == 7 and r["method"] == "tools/list", "the JSON-RPC envelope")
check(r["params"]["_meta"][V + "protocolVersion"] == "2026-07-28" and r["params"]["_meta"][V + "clientCapabilities"]
      == {} and r["params"]["_meta"][V + "clientInfo"]["name"], "the _meta of every request")
p = {"name": "calc", "arguments": {"expression": "1+1"}}
r = M.request("tools/call", p, 8)
check(r["params"]["name"] == "calc" and "_meta" not in p, "params kept; the caller's dict not changed")

# 13.2
cat = agent.catalogue()
srv = M.Server(agent.Shop(cat))
d = srv.handle(M.request("server/discover", None, 1))
check(d["result"]["supportedVersions"] == ["2026-07-28"] and "tools" in d["result"]["capabilities"], "discover")
e = srv.handle({"jsonrpc": "2.0", "id": 10, "method": "server/discover"})
check(e["error"]["code"] == -32602, "discover needs _meta too")
e = srv.handle(M.request("server/discover", None, 11, version="2025-11-25"))
check(e["error"]["code"] == -32022 and e["error"]["data"]["supported"] == ["2026-07-28"],
      "discover in a version the server does not speak: the error lists the versions it does")
check(d["result"]["resultType"] == "complete" and d["result"]["_meta"][V + "serverInfo"]["name"], "resultType, serverInfo")
t = srv.handle(M.request("tools/list", None, 2))["result"]
check([x["name"] for x in t["tools"]] == ["search", "nutrition", "calc", "basket_add"], "four tools, in order")
check(t["ttlMs"] == 60000 and t["cacheScope"] == "public" and "inputSchema" in t["tools"][0], "cacheable list")
c = srv.handle(M.request("tools/call", {"name": "calc", "arguments": {"expression": "2*21"}}, 3))["result"]
check(c["content"] == [{"type": "text", "text": "= 42"}] and c["isError"] is False, "a call")
c = srv.handle(M.request("tools/call", {"name": "nutrition", "arguments": {"id": "P9999"}}, 4))["result"]
check(c["isError"] is True, "a tool's error is a result with isError")
e = srv.handle(M.request("tools/call", {"name": "send_message", "arguments": {"to": "x", "text": "y"}}, 5))
check(e["error"]["code"] == -32602 and "unknown tool" in e["error"]["message"], "a tool not served: invalid params")
e = srv.handle({"jsonrpc": "2.0", "id": 6, "method": "tools/list", "params": {}})
check(e["error"]["code"] == -32602, "no _meta: invalid params")
e = srv.handle(M.request("tools/list", None, 7, version="2025-11-25"))
check(e["error"]["code"] == -32022 and e["error"]["data"] == {"supported": ["2026-07-28"], "requested": "2025-11-25"},
      "an unsupported version")
e = srv.handle(M.request("initialize", None, 8))
check(e["error"]["code"] == -32601, "no initialize in this revision: method not found")
check(srv.handle({"jsonrpc": "2.0", "method": "notifications/cancelled", "params": {}}) is None, "notifications")
check(srv.handle({"jsonrpc": "1.0", "id": 9, "method": "tools/list"})["error"]["code"] == -32600, "invalid request")

# 13.3
inp = io.StringIO(json.dumps(M.request("server/discover", None, 1)) + "\n\nnot json\n" +
                  json.dumps({"jsonrpc": "2.0", "method": "notifications/x"}) + "\n" +
                  json.dumps(M.request("tools/call", {"name": "calc", "arguments": {"expression": "1+2"}}, 2)) + "\n")
out = io.StringIO()
M.serve(M.Server(agent.Shop(cat)), inp, out)
lines = out.getvalue().splitlines()
check(len(lines) == 3, "one line per response; nothing for blank lines and notifications")
check(json.loads(lines[1])["error"]["code"] == -32700 and json.loads(lines[1])["id"] is None, "parse error")
check(json.loads(lines[2])["result"]["content"][0]["text"] == "= 3", "the call's response")

# 13.4 and 13.5 with a real server process
cl = M.Client([sys.executable, os.path.join(HERE, "shop_server.py")])
check(cl.discover()["supportedVersions"] == ["2026-07-28"], "discover through the pipe")
cl.version = "2025-11-25"
try:
    cl.discover()
    told = False
except RuntimeError as ex:
    told = "2026-07-28" in str(ex)
cl.version = M.VERSION
check(told, "no common version: RuntimeError naming the versions the server speaks")
tools = cl.list_tools()
n = cl.sent
cl.list_tools()
check(cl.sent == n, "a fresh list comes from the cache")
check(cl.call("calc", {"expression": "6*7"}) == "= 42", "a call through the pipe")
check(cl.call("fly", {}).startswith("error: unknown tool"), "a JSON-RPC error read as text")
at = M.agent_tools(tools)
check(at == [x for x in agent.TOOLS if x["name"] != "send_message"], "the same schemas as agent.TOOLS")
task = agent.make_tasks(agent.catalogue("test"), 1, seed=13, kinds=("basket",))[0]
shop = M.RemoteShop(cl, cat)
tr = agent.run_agent(agent.expert_policy(task, agent.Shop(cat)), task, shop)
check(tr["answer"].startswith("Added") and shop.log[-1][2].startswith("added"), "the expert through MCP")
cl.close()
check(cl.proc.returncode == 0, "the server ends when its input ends")

report("test_mcpshop")
