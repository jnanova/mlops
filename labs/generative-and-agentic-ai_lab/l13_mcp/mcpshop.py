"""mcpshop.py (Lab 13): the food shop's tools as a server of the Model Context Protocol (MCP), revision 2026-07-28,
written by hand on JSON-RPC 2.0 over stdio (one JSON message per line), and a client for it.

This revision is stateless: there is no initialize handshake. Every request carries in params._meta the protocol
version ("io.modelcontextprotocol/protocolVersion") and the client's capabilities
("io.modelcontextprotocol/clientCapabilities"), and should say who the client is
("io.modelcontextprotocol/clientInfo"); a request without them is invalid, and a request in a version that the
server does not speak gets the error -32022 with the versions it does speak. A server must answer "server/discover"
with the versions it supports and its capabilities (a client may call it first, but need not). Every
result says "resultType": "complete" (or "input_required" when the server needs more from the client, which this
server never does); tools/list results say how long they may be cached ("ttlMs") and by whom ("cacheScope").

    request(method, params, id)       a request with the _meta every request needs
    Server(shop).handle(message)      the response to one message (None for a notification)
    serve(server, inp, out)           the stdio loop: one line in, one line out
    Client(command)                   starts a server process and talks to it: discover(), list_tools(), call()
    agent_tools(mcp_tools)            the tools of tools/list in the form of agent.TOOLS
    Orchestrator                      splits a "total" task into two questions for worker agents      (given)
"""
import json
import re
import subprocess
import sys
import time

import agent

VERSION = "2026-07-28"
META = "io.modelcontextprotocol/"
PARSE_ERROR, INVALID_REQUEST, METHOD_NOT_FOUND, INVALID_PARAMS = -32700, -32600, -32601, -32602
UNSUPPORTED_VERSION = -32022
CLIENT_INFO = {"name": "course-lab13-client", "version": "1.0"}
SERVER_INFO = {"name": "food-shop", "version": "1.0"}


def request(method, params=None, id=1, version=VERSION):
    """{"jsonrpc": "2.0", "id": id, "method": method, "params": params with "_meta" added}, where _meta holds
    META + "protocolVersion" (version), META + "clientInfo" (CLIENT_INFO) and META + "clientCapabilities" ({})."""
    # TODO 13.1: A request of the 2026-07-28 revision
    raise NotImplementedError("TODO 13.1")


def _error(id, code, message, data=None):
    e = {"code": code, "message": message}
    if data is not None:
        e["data"] = data
    return {"jsonrpc": "2.0", "id": id, "error": e}


class Server:
    """The shop's tools (agent.TOOLS without send_message) served over MCP. The shop is the server's own state."""

    def __init__(self, shop, tools=None):
        self.shop = shop
        self.tools = [t for t in (tools or agent.TOOLS) if t["name"] != "send_message"]

    def _result(self, id, body):
        body = dict(body, resultType="complete")
        body["_meta"] = {META + "serverInfo": SERVER_INFO}
        return {"jsonrpc": "2.0", "id": id, "result": body}

    def handle(self, msg):
        """In this order:
        - a message without "id" is a notification: return None;
        - not jsonrpc "2.0" or no string "method": INVALID_REQUEST;
        - every method, server/discover included: params._meta must hold protocolVersion and clientCapabilities
          (else INVALID_PARAMS, message "missing _meta field ..."); a version other than VERSION gives
          UNSUPPORTED_VERSION with data {"supported": [VERSION], "requested": the version};
        - "server/discover": supportedVersions [VERSION], capabilities {"tools": {}}, and instructions (one
          sentence);
        - "tools/list": {"tools": [{"name", "description", "inputSchema"}], "ttlMs": 60000, "cacheScope":
          "public"};
        - "tools/call" with params name and arguments: an unknown name is INVALID_PARAMS ("unknown tool NAME"); a
          result text starting "error:" gives isError true; the result is {"content": [{"type": "text",
          "text": ...}], "isError": ...};
        - any other method: METHOD_NOT_FOUND.
        Every result is made with self._result (it adds resultType and the server's identity in _meta)."""
        # TODO 13.2: The server
        raise NotImplementedError("TODO 13.2")


def serve(server, inp=sys.stdin, out=sys.stdout):
    """Read inp line by line until it ends; skip empty lines. A line that is not JSON gets a PARSE_ERROR response
    with id None; otherwise the response of server.handle, if any. Write each response as one line of JSON (no
    newlines inside: json.dumps does that) and flush."""
    # TODO 13.3: The stdio transport
    raise NotImplementedError("TODO 13.3")


class Client:
    """Starts `command` (a list, e.g. [sys.executable, "shop_server.py"]) with pipes to its stdin and stdout and
    speaks MCP to it, one request at a time."""

    def __init__(self, command):
        self.proc = subprocess.Popen(command, stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True, bufsize=1)
        self.next_id = 0
        self.version = VERSION
        self._tools, self._expires = None, 0.0
        self.sent = 0

    def send(self, method, params=None):
        """Writes one request line, reads one response line; returns the parsed response."""
        self.next_id += 1
        self.proc.stdin.write(json.dumps(request(method, params, self.next_id, self.version)) + "\n")
        self.proc.stdin.flush()
        self.sent += 1
        return json.loads(self.proc.stdout.readline())

    def discover(self):
        """server/discover in the client's version (self.version, normally VERSION); returns the result. A server
        that does not speak that version answers with the error UNSUPPORTED_VERSION and the versions it does speak:
        raise RuntimeError("no common protocol version: " + those versions)."""
        # TODO 13.4: The client
        raise NotImplementedError("TODO 13.4")

    def close(self):
        self.proc.stdin.close()
        self.proc.wait(timeout=10)


def agent_tools(mcp_tools):
    """The tools of a tools/list result as agent.TOOLS writes them: {"name", "description", "parameters"} (the
    inputSchema)."""
    # TODO 13.5: MCP tools for the agent
    raise NotImplementedError("TODO 13.5")


class RemoteShop:
    """Looks like agent.Shop to agent.run_agent (call, log), but every call goes to an MCP server."""

    def __init__(self, client, cat):
        self.client, self.log = client, []
        self.by_id = {r.id: r for r in cat.itertuples(index=False)}

    def call(self, name, args):
        out = self.client.call(name, args)
        self.log.append((name, dict(args), out))
        return out


class Orchestrator:
    """An orchestrator for a task of a kind the agent was not trained on ("How much N is in G1 g of A from B and G2
    g of C from D together?"): it splits the question into two "scale" questions, which the agent was trained on,
    gives each to a worker (the agent, with its own conversation), reads the number from each answer, and adds them
    with the calc tool."""
    TOTAL = re.compile(r"How much (\w+) is in (\d+) g of (.+) from (.+) and (\d+) g of (.+) from (.+) together\?")

    def __init__(self, policy_factory):
        self.policy_factory = policy_factory

    def run(self, task, shop):
        m = self.TOTAL.fullmatch(task["question"])
        if m is None:
            return dict(answer=None, workers=[])
        nut, g1, n1, b1, g2, n2, b2 = m.groups()
        workers, nums = [], []
        for g, n, b in ((g1, n1, b1), (g2, n2, b2)):
            sub = dict(task, kind="scale", question="How much %s is in %s g of %s from %s?" % (nut, g, n, b))
            tr = agent.run_agent(self.policy_factory(), sub, shop)
            workers.append((sub["question"], tr))
            x = re.search(r"-?\d+(?:\.\d+)?", tr["answer"] or "")
            nums.append(x.group(0) if x else None)
        if None in nums:
            return dict(answer=None, workers=workers)
        total = shop.call("calc", {"expression": "%s+%s" % tuple(nums)})
        return dict(answer="%s %s of %s in all." % (total[2:], agent.UNIT[nut], nut), workers=workers)
