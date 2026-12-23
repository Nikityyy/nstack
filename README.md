# nstack

My working rules and the agent skills I use every day. One install gives them to every coding agent and account on
a machine.

## Skills

| Skill | Say | What it does |
|---|---|---|
| `stop-slop` | "stop slop" (automatic for docs) | Writes text that doesn't read as AI and learns from your rewrites. |
| `verify-work` | (automatic) | Checks a fix on the build, device or editor you actually use. |
| `resume-work` | "resume" | Picks a task back up after a pause and checks what's really running first. |
| `dev-tunnel` | "test it on my phone" | Puts your local dev server at your private https address. Only works on my machines. |

## Working rules

[`rules/nstack.md`](rules/nstack.md) has five rules every agent follows. Claude Code imports them into `CLAUDE.md`, so
they're loaded in every session. The other agents get a line that points to the file.

## Setup in T3 Code

Paste this into a T3 Code agent on the environment you want to set up.

```text
Install nstack from https://github.com/Nikityyy/nstack for every enabled provider and account in this T3 Code environment. Follow INSTALL.md. Find the configured profile paths yourself, use one shared checkout, and verify which accounts picked up the skills and working rules.
```

One install serves every account on that machine. Run the same request in each linked environment that runs its own agents.

### My own new PC

[NEW-PC.md](NEW-PC.md) also covers the Cloudflare login and certificate for `dev-tunnel`.

### Updates

Ask a T3 agent to **update my nstack installation**. It can refresh the shared checkout and pick up new skills or accounts. If you enable **Automatically pull** for the nstack project, edits to existing linked skills arrive with the checkout. Use **Restart agent session** for a chat that already loaded older instructions. [Agent setup instructions](INSTALL.md)
