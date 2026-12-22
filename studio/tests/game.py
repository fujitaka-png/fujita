"""Exercise the public fixture on loopback using Playwright and a local browser."""
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import os
import shutil
from threading import Thread
from playwright.sync_api import sync_playwright

target = Path(__file__).resolve().parents[1] / ".local/game"
if not (target / "index.html").is_file():
    raise SystemExit("Run python studio.py game first")


class Handler(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


def check(page, base):
    problems = []
    page.on("pageerror", lambda e: problems.append(str(e)))
    page.on("response", lambda r: problems.append(r.status) if r.status >= 400 else None)
    page.route("**/*", lambda r: r.continue_() if r.request.url.startswith(base) else r.abort())
    page.goto(base)

    def expect(beacon, port):
        page.wait_for_function("""([flag, route]) => {
          const state = window.TYRANO?.kag?.stat;
          return state?.is_strong_stop && state.f.beacon === flag && state.f.port === route;
        }""", arg=[beacon, port], timeout=6000)
        print("OK", beacon, port)

    def click(name):
        # Tyrano suppresses physical clicks for 1s after hiding its virtual pointer.
        page.wait_for_function("""() => {
          const key = TYRANO.kag.key_mouse;
          return !key.vmouse.is_visible && key.util.getTime() - key.vmouse.last_hide_time >= 1030;
        }""", timeout=6000)
        page.locator(".glink_button." + name + ":visible").click(timeout=4500)

    for name, flag, route, label in [("on", 1, "north", "北の港"), ("off", 0, "south", "南の港")]:
        expect(-1, "select")
        click(name)
        expect(flag, route)
        if label not in page.locator(".caption:visible").first.inner_text():
            raise RuntimeError("Result text mismatch")
        click("retry")
    expect(-1, "select")
    if problems:
        raise RuntimeError(problems)


with ThreadingHTTPServer(("127.0.0.1", 0), partial(Handler, directory=str(target))) as server:
    Thread(target=server.serve_forever, daemon=True).start()
    try:
        with sync_playwright() as pw:
            exe = os.getenv("STUDIO_CHROME") or shutil.which("chromium") or shutil.which("google-chrome")
            browser = pw.chromium.launch(executable_path=exe)
            try:
                check(browser.new_page(viewport={"width": 1280, "height": 720}, service_workers="block"),
                      f"http://127.0.0.1:{server.server_port}/")
            finally:
                browser.close()
    finally:
        server.shutdown()
