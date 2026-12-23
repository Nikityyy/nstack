---
name: dev-tunnel
description: Put the local dev server at the owner's private https address (dev.nikitaberger.com) so they can test it on a phone or another device on any network, then stop it. Use when the owner asks to test on their phone, iPhone or another device, to open the dev tunnel, or for a private https link to what is running locally. Owner-only. It refuses on any machine without the tunnel's credentials.
---

# Dev tunnel

`dev_tunnel.py` (beside this file) runs the owner's named Cloudflare Tunnel. It sends `https://dev.nikitaberger.com` to one local port. Cloudflare Access sits in front of the address, so only the owner's email can sign in. https is what makes WebGPU, the microphone and the clipboard work on the phone.

## Who can run it

The skill is public, but the address is not. Starting the tunnel needs the credentials in `~/.dev-tunnel` (`DEV_TUNNEL_HOME`), and they exist only on the owner's machines. The script also refuses unless a request without a login is redirected to the Access sign-in, both before the tunnel starts and once it is up.

If `check` refuses with "No tunnel credentials", stop and say so. If the user says this is their own new PC, follow [New PC](#new-pc). Do not log in to Cloudflare, create a tunnel, write the files by hand, or ask for credentials. Never put the owner's email, tunnel id or credentials into this repository.

## Run it

Use Python 3.10+ on the machine that holds `~/.dev-tunnel`. On the owner's Windows PC this is Windows Python. From WSL, call `python.exe` with the script's Windows path, because cloudflared and the credentials are on Windows. Windows forwards `127.0.0.1` to servers inside WSL.

1. `python <skill dir>/dev_tunnel.py check`. Continue only on `ok:`. If the tunnel already has active connections, another thread or machine is running it. Report that and stop. Never start a second connector: requests would be split between two servers.
2. Start the project's dev server on `127.0.0.1:<port>`, and make it outlive your turn.
   - Use the project's own recipe if it has one. For nikitaberger.com that is `python dev_server.py` in the website folder, which listens on port 8768 and makes the tunnel host count as local so the weights load from the PC.
   - A static file server must not serve `.git` or other dotfiles. The script refuses a server that serves `.git/HEAD`.
   - Vite and similar servers reject unknown hosts. Allow the host (`server.allowedHosts: ['dev.nikitaberger.com']`), and for hot reload over the tunnel set `server.hmr.clientPort: 443`.
3. `python <skill dir>/dev_tunnel.py start <port>`. It starts cloudflared detached, waits for the connection, then checks the Access sign-in again. Anything other than `started:` means the tunnel is not up: report the refusal as printed.
4. Give the owner the full link to the page they want to test, for example `https://dev.nikitaberger.com/try/vienna/`. The first visit on a device asks for a one-time PIN sent to the owner's email. After that the device stays signed in.
5. When the owner is done, run `python <skill dir>/dev_tunnel.py stop`, then stop the dev server you started. `status` shows what is running.

`stop` ends only the cloudflared process that `start` recorded in `~/.dev-tunnel/run.json`. Never stop other cloudflared processes. T3 Code and other tools run their own.

## In T3 Code

- Start the dev server as a background command with the longest timeout, or detached, so it keeps serving after your turn. Do not call `t3_background_wait` for it or for the tunnel. They are left running for the owner, not awaited.
- Put the link in your final reply. Mention the tunnel's state there too, for example "still running, ask me to stop it".
- When the owner tests on a real device, ask what they see or for a screenshot. Browser preview on this machine does not show the phone's behaviour.

## New PC

Only when the owner asks to set up the tunnel on this machine. The tunnel already exists, so do not create another one. The owner's guide is [NEW-PC.md](../../NEW-PC.md).

1. Install cloudflared if it is missing.
2. The owner runs `cloudflared tunnel login` and picks the domain in the browser. Wait until they say it is done.
3. Run `python <skill dir>/dev_tunnel.py setup dev.nikitaberger.com`. It moves the certificate to `~/.dev-tunnel`, fetches the credentials of the tunnel named `dev`, and runs `check`. Never print the files it writes.
4. Continue on `ok:`. Report anything else as printed.

## First tunnel, once per owner

1. Install cloudflared, run `cloudflared tunnel login` and pick the domain.
2. Move `~/.cloudflared/cert.pem` to `~/.dev-tunnel/cert.pem`. The default folder would be picked up by other cloudflared runs, such as T3 Code's own tunnel.
3. Create the tunnel and its DNS record:
   - `cloudflared tunnel --origincert ~/.dev-tunnel/cert.pem create --credentials-file ~/.dev-tunnel/dev.json dev`
   - `cloudflared tunnel --origincert ~/.dev-tunnel/cert.pem route dns dev <hostname>`
4. Write `~/.dev-tunnel/tunnel.json` as `{"hostname": "<hostname>", "tunnel": "<tunnel id>"}`. Write `~/.dev-tunnel/cloudflared.yml` with `no-autoupdate: true` and no ingress rules.
5. In Cloudflare Zero Trust, add a self-hosted Access application for the hostname. Give it an Allow policy that includes only the owner's email, with one-time PIN login.
6. Run `check`.
