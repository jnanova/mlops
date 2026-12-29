"""Show in the notebook a page that a program of the lab serves on this machine, for example MLflow at http://127.0.0.1:5000,
or a PDF, a picture or a web page that the student made.

    %run /content/.jnanova/colab/page.py 5000 [/path] [--start "COMMAND"]
    %run /content/.jnanova/colab/page.py report.pdf

Colab can pass a port of its machine on to the browser. But it carries no WebSockets, and some programs answer only a browser
on the same computer. So a small relay stands between: it asks the program as a browser on this machine does, and it carries
the messages of a WebSocket in ordinary requests.
"""
import argparse
import asyncio
import html
import json
import os
import pathlib
import signal
import socket
import struct
import subprocess
import sys
import tempfile
import time

ROOT = pathlib.Path(__file__).resolve().parents[2]      # /content
STARTED = ROOT / ".page-started"        # what the last --start began, and where
LOG = ROOT / ".page.log"
SHOWN = (".pdf", ".html", ".htm", ".svg", ".png", ".jpg", ".jpeg", ".gif")
SCRIPT = "/_relay/websocket.js"
JAVASCRIPT = """\
(() => {
  const Native = window.WebSocket;
  class RelayedSocket extends EventTarget {
    constructor(url, protocols = []) {
      super();
      const to = new URL(url, location.href);
      if (to.host !== location.host) return new Native(url, protocols);
      Object.assign(this, {url: to.href, protocol: "", extensions: "", binaryType: "blob", bufferedAmount: 0, readyState: 0});
      this.sent = this.open(to.pathname + to.search, [].concat(protocols));
    }
    fire(type, more = {}) {
      const event = type === "message" ? new MessageEvent(type, more) : Object.assign(new Event(type), more);
      if (this["on" + type]) this["on" + type](event);
      this.dispatchEvent(event);
    }
    async open(path, protocols) {
      try {
        const answer = await (await fetch("/_relay/open", {method: "POST", body: JSON.stringify({path, protocols})})).json();
        this.at = "/_relay/" + answer.id;
        this.protocol = answer.protocol;
        this.readyState = 1;
        this.receive();
        this.fire("open");
      } catch {
        this.fire("error");
        this.closed(1006);
      }
    }
    async receive() {
      for (let failed = 0; this.readyState < 3 && failed < 5;) {
        try {
          const answer = await fetch(this.at);
          if (!answer.ok) break;
          const all = await answer.arrayBuffer(), view = new DataView(all);
          for (let i = 0; i < all.byteLength;) {
            const text = view.getUint8(i), size = view.getUint32(i + 1), part = all.slice(i + 5, i + 5 + size);
            i += 5 + size;
            this.fire("message", {data: text ? new TextDecoder().decode(part) : this.binaryType === "blob" ? new Blob([part]) : part});
          }
          failed = 0;
        } catch {
          failed++;
          await new Promise(ready => setTimeout(ready, 1000));
        }
      }
      this.closed(1005);
    }
    send(data) {
      if (this.readyState === 0) throw new DOMException("The socket is not open yet", "InvalidStateError");
      const at = this.at + (typeof data === "string" ? "?text=1" : "");
      this.sent = this.sent.then(() => fetch(at, {method: "POST", body: data})).catch(() => {});
    }
    close(code = 1000) {
      if (this.readyState > 1) return;
      this.readyState = 2;
      this.sent.then(() => fetch(this.at, {method: "DELETE"})).catch(() => {}).then(() => this.closed(code));
    }
    closed(code) {
      if (this.readyState === 3) return;
      this.readyState = 3;
      this.fire("close", {code, reason: "", wasClean: code !== 1006});
    }
  }
  for (const [name, value] of Object.entries({CONNECTING: 0, OPEN: 1, CLOSING: 2, CLOSED: 3})) RelayedSocket[name] = RelayedSocket.prototype[name] = value;
  window.WebSocket = RelayedSocket;
})();
"""


async def relay(port, to):
    """Serve on the first port what the program on the second port answers."""
    import tornado.httpclient
    import tornado.web
    import tornado.websocket

    here = f"127.0.0.1:{to}"
    tornado.httpclient.AsyncHTTPClient.configure("tornado.simple_httpclient.SimpleAsyncHTTPClient", max_clients=100, max_body_size=1 << 30)
    client = tornado.httpclient.AsyncHTTPClient()
    sockets, asked = {}, {}       # the open sockets by number, and when the page last asked for messages

    class Page(tornado.web.RequestHandler):
        async def answer(self):
            headers = {k: v for k, v in self.request.headers.items() if k not in ("Accept-Encoding", "Connection", "Content-Length", "Host", "Referer")}
            headers["Host"] = here
            if "Origin" in headers:
                headers["Origin"] = f"http://{here}"
            r = await client.fetch(f"http://{here}{self.request.uri}", method=self.request.method, headers=headers, body=self.request.body or None,
                                   allow_nonstandard_methods=True, follow_redirects=False, request_timeout=600, raise_error=False)
            if r.code == 599:
                self.set_status(502)
                return self.finish(f"The program at http://{here} does not answer. Start it as the lab sheet says, and then load this page again.")
            self.set_status(r.code, r.reason)
            for name in ("Content-Type", "Date", "Server"):
                self.clear_header(name)
            for name, value in r.headers.get_all():
                if name not in ("Connection", "Content-Length", "Content-Security-Policy", "Transfer-Encoding", "X-Frame-Options"):
                    self.add_header(name, value.replace(f"http://{here}", "") if name == "Location" else value)
            body = r.body
            if r.headers.get("Content-Type", "").startswith("text/html") and b"<head" in body:
                at = body.index(b">", body.index(b"<head")) + 1
                body = body[:at] + f'<script src="{SCRIPT}"></script>'.encode() + body[at:]
            await self.finish(body if r.code not in (204, 304) else None)

        get = post = put = patch = delete = head = options = answer

    class Script(tornado.web.RequestHandler):
        def get(self):
            self.set_header("Content-Type", "text/javascript")
            self.finish(JAVASCRIPT)

    class Open(tornado.web.RequestHandler):
        async def post(self):
            wish = json.loads(self.request.body)
            headers = {"Host": here, "Origin": f"http://{here}", "Cookie": self.request.headers.get("Cookie", "")}
            ws = await tornado.websocket.websocket_connect(tornado.httpclient.HTTPRequest(f"ws://{here}{wish['path']}", headers=headers),
                                                           subprotocols=wish["protocols"] or None, max_message_size=1 << 30)
            number = str(len(sockets) + 1)
            messages = asyncio.Queue()
            sockets[number] = ws, messages

            async def read():
                while (message := await ws.read_message()) is not None:
                    messages.put_nowait(message)
                messages.put_nowait(None)
            sockets[number] += (asyncio.create_task(read()),)
            asked[number] = time.time()
            self.finish({"id": number, "protocol": ws.selected_subprotocol or ""})

    class Socket(tornado.web.RequestHandler):
        async def get(self, number):
            _, messages, _ = sockets[number]
            asked[number] = time.time()
            try:
                parts = [await asyncio.wait_for(messages.get(), 20)]
            except asyncio.TimeoutError:
                return self.finish(b"")
            while not messages.empty():
                parts.append(messages.get_nowait())
            if parts == [None]:
                raise tornado.web.HTTPError(410)
            if parts[-1] is None:       # the program closed the socket: the next request says so
                messages.put_nowait(parts.pop())
            for message in parts:
                data = message.encode() if isinstance(message, str) else message
                self.write(struct.pack(">BI", isinstance(message, str), len(data)) + data)
            self.finish()

        async def post(self, number):
            await sockets[number][0].write_message(self.request.body, binary=not self.get_query_argument("text", ""))
            self.finish()

        def delete(self, number):
            sockets[number][0].close()
            self.finish()

    tornado.web.Application([(SCRIPT, Script), ("/_relay/open", Open), (r"/_relay/(\d+)", Socket), (".*", Page)]).listen(port, "127.0.0.1", max_buffer_size=1 << 30)
    while True:
        await asyncio.sleep(30)
        for number in [n for n, last in asked.items() if time.time() - last > 60]:      # the page was closed
            sockets[number][0].close()
            del asked[number]


def answers(port):
    try:
        socket.create_connection(("127.0.0.1", port), 1).close()
        return True
    except OSError:
        return False


def wait_for(port, seconds):
    end = time.time() + seconds
    while not answers(port) and time.time() < end:
        time.sleep(0.5)
    return answers(port)


def start(command, port):
    """Start the program in the background, unless it runs already. A program from another folder makes room for it."""
    wish = f"{os.getcwd()}: {command}"
    if STARTED.exists():
        number, _, before = STARTED.read_text().partition(" ")
        if before != wish:
            try:
                os.killpg(int(number), signal.SIGTERM)
            except ProcessLookupError:
                pass
            time.sleep(2)
    if not answers(port):
        with open(LOG, "w") as log:
            program = subprocess.Popen(["bash", "-c", command], stdin=subprocess.DEVNULL, stdout=log, stderr=log, start_new_session=True)
        STARTED.write_text(f"{program.pid} {wish}")


def show_port(port, path, command):
    from google.colab import output
    from IPython.display import HTML, display

    address = f"http://127.0.0.1:{port}"
    if command:
        start(command, port)
    if not wait_for(port, 60 if command else 1):
        print(LOG.read_text()[-3000:] if command else "", end="")
        print(f"Nothing answers at {address} yet. " + ("" if command else "Start the program in the Terminal, as the lab sheet says. ") + "Then run this cell again.")
        return
    between = port + 10000
    if not answers(between):
        subprocess.Popen([sys.executable, __file__, str(port), "--relay", str(between)], stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                         stderr=subprocess.DEVNULL, start_new_session=True)
        wait_for(between, 20)
    path = "/" + path.lstrip("/")
    link = output.eval_js(f"google.colab.kernel.proxyPort({between}, {{cache: false}})").rstrip("/") + path
    display(HTML(f'<p>This is <code>{html.escape(address + path)}</code>, from your machine in Colab. <a href="{html.escape(link)}" target="_blank">Open it in a new tab</a>. '
                 "If the new tab shows an error, use the page below.</p>"))
    output.serve_kernel_port_as_iframe(between, path=path, height="720")


def show_file(name):
    from IPython.display import HTML, SVG, Image, display

    file = pathlib.Path(name).expanduser()
    kind = file.suffix.lower()
    if file.is_dir():
        found = sorted(p.name for p in file.iterdir() if p.suffix.lower() in SHOWN)
        print(f"Add the name of a file to {file}/" + (": " + ", ".join(found) if found else ". There is no PDF, picture or web page in this folder yet."))
    elif not file.is_file():
        print(f"There is no file {file}. Check its name and its folder in the Terminal, with ls.")
    elif kind == ".pdf":
        with tempfile.TemporaryDirectory() as folder:
            if subprocess.run(["pdftoppm", "-r", "110", "-png", str(file), f"{folder}/page"]).returncode:
                print(f"{file.name} cannot be shown. Is it a complete PDF?")
            for page in sorted(pathlib.Path(folder).iterdir()):
                display(Image(str(page)))
    elif kind in (".html", ".htm"):
        display(HTML(f'<div><iframe srcdoc="{html.escape(file.read_text())}" width="100%" height="720" style="border: 1px solid #888"></iframe></div>'))
    elif kind == ".svg":
        display(SVG(str(file)))
    elif kind in (".png", ".jpg", ".jpeg", ".gif"):
        display(Image(str(file)))
    else:
        print(file.read_text(errors="replace"))


def main():
    p = argparse.ArgumentParser()
    p.add_argument("what", help="the port of the program, or the name of a file")
    p.add_argument("path", nargs="?", default="/")
    p.add_argument("--start", default="", help="the command that starts the program, when it does not run yet")
    p.add_argument("--relay", type=int, default=0)
    a = p.parse_args()
    if a.relay:
        asyncio.run(relay(a.relay, int(a.what)))
    elif a.what.isdigit():
        show_port(int(a.what), a.path, a.start)
    else:
        show_file(a.what)


if __name__ == "__main__":
    main()
