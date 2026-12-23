# Set up a new PC

For my own machines. You need Git, Python 3.10 or newer, T3 Code and a browser where you can sign in to Cloudflare.

## 1. Install nstack

Paste the prompt from [Setup in T3 Code](README.md#setup-in-t3-code) into an agent on the new PC.

## 2. Install cloudflared

On Windows:

```powershell
winget install --id Cloudflare.cloudflared
```

On macOS:

```bash
brew install cloudflared
```

On Linux, use [Cloudflare's packages](https://pkg.cloudflare.com/). Open a new terminal afterwards.

## 3. Log in to Cloudflare

```bash
cloudflared tunnel login
```

Pick `nikitaberger.com` in the browser. This saves a certificate in `~/.cloudflared`.

## 4. Set up the dev tunnel

Tell the agent "set up the dev tunnel on this PC", or run this in the nstack folder:

```bash
python skills/dev-tunnel/dev_tunnel.py setup dev.nikitaberger.com
```

It moves the certificate to `~/.dev-tunnel` and downloads the credentials of the existing `dev` tunnel. It's done when it prints `ok:`.

Only one PC can run the tunnel at a time. Stop it on the old one first.

## If it doesn't work

| Message | Fix |
|---|---|
| `No tunnel credentials` | Do steps 3 and 4. |
| `No Cloudflare login found` | Do step 3 again. |
| `No tunnel named dev` | You're in the wrong Cloudflare account, or the tunnel was deleted. To make a new one, follow [First tunnel](skills/dev-tunnel/SKILL.md#first-tunnel-once-per-owner). |
| `active connection(s)` | Stop the tunnel on the other PC. |

## Keep private

Never commit, paste or sync `~/.dev-tunnel`. Every PC gets its own login. If you lose a PC:

1. In Cloudflare, open My Profile > API Tokens and delete the "Cloudflare Tunnel API Token" or "Argo Tunnel API Token" entries.
2. Delete the `dev` tunnel and create a new one with [First tunnel](skills/dev-tunnel/SKILL.md#first-tunnel-once-per-owner).
