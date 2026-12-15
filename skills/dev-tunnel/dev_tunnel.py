"""Expose a local dev server at the owner's private tunnel address, and stop it again.

usage: python dev_tunnel.py check
       python dev_tunnel.py start PORT
       python dev_tunnel.py status
       python dev_tunnel.py stop

Only a machine that holds the tunnel's credentials can start it. They live in DEV_TUNNEL_HOME
(default ~/.dev-tunnel), which this repository never contains:

    cert.pem          from `cloudflared tunnel login`
    <name>.json       the tunnel credentials from `cloudflared tunnel create`
    tunnel.json       {"hostname": "dev.example.com", "tunnel": "<tunnel id>"}
    cloudflared.yml   cloudflared settings for this tunnel only

Every start also requires Cloudflare Access in front of the hostname: a request without a login must be
redirected to the Access sign-in page, before the tunnel starts and again once it is up.
"""

import json
import os
from pathlib import Path
import shutil
import socket
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

HOME = Path(os.environ.get("DEV_TUNNEL_HOME", Path.home() / ".dev-tunnel"))
RUN = HOME / "run.json"
LOG = HOME / "cloudflared.log"
WINDOWS = os.name == "nt"


class Refused(Exception):
    pass


def settings():
    """The owner's tunnel settings, or a refusal when this machine is not the owner's."""
    files = HOME / "tunnel.json", HOME / "cert.pem", HOME / "cloudflared.yml"
    if not all(path.is_file() for path in files):
        raise Refused(f"No tunnel credentials in {HOME}. This skill only runs on its owner's machine. "
                      "Do not log in, create a tunnel or ask for credentials.")
    config = json.loads((HOME / "tunnel.json").read_text(encoding="utf-8"))
    credentials = [path for path in HOME.glob("*.json") if path.name not in ("tunnel.json", "run.json")]
    if len(credentials) != 1:
        raise Refused(f"Expected exactly one tunnel credentials file in {HOME}, found {len(credentials)}.")
    return config["hostname"], config["tunnel"], credentials[0]


def cloudflared():
    found = os.environ.get("CLOUDFLARED") or shutil.which("cloudflared")
    fallback = Path(r"C:\Program Files (x86)\cloudflared\cloudflared.exe")
    if not found and WINDOWS and fallback.is_file():
        found = str(fallback)
    if not found:
        raise Refused("cloudflared is not installed or not on PATH (set CLOUDFLARED to its path).")
    return found


def base(binary):
    return [binary, "tunnel", "--origincert", str(HOME / "cert.pem"), "--config", str(HOME / "cloudflared.yml")]


def connections(binary, tunnel):
    out = subprocess.run(base(binary) + ["info", "--output", "json", tunnel],
                         capture_output=True, text=True, timeout=60)
    if out.returncode != 0:
        raise Refused("cloudflared could not read the tunnel with these credentials:\n" + out.stderr.strip())
    return json.loads(out.stdout).get("conns") or []


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


def guarded(hostname):
    """True when a request without a login is sent to the Cloudflare Access sign-in page."""
    opener = urllib.request.build_opener(NoRedirect)
    request = urllib.request.Request(f"https://{hostname}/", headers={"User-Agent": "dev-tunnel-check"})
    try:
        response = opener.open(request, timeout=20)
        status, location = response.status, response.headers.get("Location", "")
    except urllib.error.HTTPError as error:
        status, location = error.code, error.headers.get("Location", "")
    except OSError as error:
        raise Refused(f"Could not reach https://{hostname}/ to check Access: {error}")
    host = urllib.parse.urlsplit(location).hostname or ""
    return status in (301, 302, 303, 307, 308) and host.endswith(".cloudflareaccess.com")


def listening(port):
    try:
        with socket.create_connection(("127.0.0.1", port), timeout=3):
            return True
    except OSError:
        return False


def serves_git(port):
    try:
        with urllib.request.urlopen(f"http://127.0.0.1:{port}/.git/HEAD", timeout=5) as response:
            return response.status == 200 and response.read(64).startswith(b"ref:")
    except (OSError, ValueError):
        return False


def running():
    """The tunnel process this script started, if it is still alive."""
    if not RUN.is_file():
        return None
    run = json.loads(RUN.read_text(encoding="utf-8"))
    if WINDOWS:
        out = subprocess.run(["tasklist", "/FI", f"PID eq {run['pid']}", "/FO", "CSV", "/NH"],
                             capture_output=True, text=True).stdout
        alive = "cloudflared" in out.lower()
    else:
        try:
            os.kill(run["pid"], 0)
            alive = "cloudflared" in Path(f"/proc/{run['pid']}/cmdline").read_text(errors="replace")
        except (OSError, FileNotFoundError):
            alive = False
    if not alive:
        RUN.unlink(missing_ok=True)
        return None
    return run


def check():
    hostname, tunnel, _ = settings()
    binary = cloudflared()
    conns = connections(binary, tunnel)
    if not guarded(hostname):
        raise Refused(f"https://{hostname}/ is not behind Cloudflare Access. Set up the Access application "
                      "(Allow, the owner's email only) before starting the tunnel.")
    return hostname, tunnel, binary, conns


def start(port):
    if running():
        raise Refused("The tunnel is already running from this machine. Run `status`, or `stop` first.")
    hostname, tunnel, binary, conns = check()
    if conns:
        raise Refused(f"The tunnel already has {len(conns)} active connection(s) from another process or machine. "
                      "A second connector would split requests between two servers. Stop that one first.")
    if not listening(port):
        raise Refused(f"Nothing is listening on 127.0.0.1:{port}. Start the dev server first.")
    if serves_git(port):
        raise Refused(f"The server on port {port} serves .git/. Use a server that hides dotfiles.")

    _, _, credentials = settings()
    command = base(binary) + ["--logfile", str(LOG), "--loglevel", "info", "run",
                              "--credentials-file", str(credentials), "--url", f"http://127.0.0.1:{port}", tunnel]
    LOG.unlink(missing_ok=True)
    options = {"stdin": subprocess.DEVNULL, "stdout": subprocess.DEVNULL, "stderr": subprocess.DEVNULL}
    if WINDOWS:
        flags = subprocess.DETACHED_PROCESS | subprocess.CREATE_NEW_PROCESS_GROUP | subprocess.CREATE_NO_WINDOW
        try:
            process = subprocess.Popen(command, creationflags=flags | subprocess.CREATE_BREAKAWAY_FROM_JOB, **options)
        except OSError:
            process = subprocess.Popen(command, creationflags=flags, **options)
    else:
        process = subprocess.Popen(command, start_new_session=True, **options)
    RUN.write_text(json.dumps({"pid": process.pid, "port": port, "hostname": hostname,
                               "started": time.strftime("%Y-%m-%d %H:%M:%S")}), encoding="utf-8")

    deadline = time.time() + 60
    while time.time() < deadline:
        if process.poll() is not None:
            RUN.unlink(missing_ok=True)
            raise Refused(f"cloudflared exited with code {process.returncode}. See {LOG}.")
        if connections(binary, tunnel):
            break
        time.sleep(2)
    else:
        stop()
        raise Refused(f"The tunnel did not connect within 60 s. See {LOG}.")
    if not guarded(hostname):
        stop()
        raise Refused(f"https://{hostname}/ answered without the Access sign-in, so the tunnel was stopped.")
    return hostname


def stop():
    run = running()
    if not run:
        return False
    if WINDOWS:
        subprocess.run(["taskkill", "/PID", str(run["pid"]), "/T", "/F"], capture_output=True)
    else:
        os.kill(run["pid"], 15)
    RUN.unlink(missing_ok=True)
    return True


def main():
    action = sys.argv[1] if len(sys.argv) > 1 else ""
    try:
        if action == "check":
            hostname, _, _, conns = check()
            state = f"{len(conns)} active connection(s)" if conns else "not running"
            print(f"ok: this machine owns https://{hostname}/, Access is on, the tunnel is {state}.")
        elif action == "start" and len(sys.argv) == 3:
            port = int(sys.argv[2])
            print(f"started: https://{start(port)}/ -> http://127.0.0.1:{port} (Access sign-in checked)")
        elif action == "status":
            run = running()
            print(f"running since {run['started']}: https://{run['hostname']}/ -> http://127.0.0.1:{run['port']} "
                  f"(pid {run['pid']})" if run else "not running from this machine")
        elif action == "stop":
            print("stopped" if stop() else "not running from this machine")
        else:
            print(__doc__.strip().split("\n\n")[1])
            return 2
    except Refused as error:
        print(f"refused: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
