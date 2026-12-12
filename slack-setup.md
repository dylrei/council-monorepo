---
status: AGENT-IGNORE
---


## Creating the Slack app

**1. Create it from a manifest.** Go to https://api.slack.com/apps, then **Create New App** → **From a manifest**. Pick the workspace and paste this:

```yaml
display_information:
  name: Council
  description: Council Interactions for the Council Methodology
features:
  bot_user:
    display_name: Council
    always_online: false
oauth_config:
  scopes:
    bot:
      - chat:write          # post the request and replies (INTR D3, D8)
      - channels:history    # receive messages in a public channel
settings:
  event_subscriptions:
    bot_events:
      - message.channels    # thread replies arrive as message events
  socket_mode_enabled: true # INFRA D2: no public URL
  interactivity:
    is_enabled: false       # INTR D4: exact phrase, no buttons
  org_deploy_enabled: false
  token_rotation_enabled: false
```

This assumes a **public** channel, which matches the Intent's reason for using a channel: the conversation stays visible. If you want a private channel, swap `channels:history` for `groups:history` and `message.channels` for `message.groups`.

**2. Create the app-level token, which Socket Mode needs.** Go to **Basic Information** → **App-Level Tokens** → **Generate Token and Scopes**. Name it `socket`, add the `connections:write` scope, and copy the `xapp-…` token.

**3. Install the app.** Go to **Install App** → **Install to Workspace**, then copy the **Bot User OAuth Token** (`xoxb-…`).

**4. Create the channel and invite the app.** Create a public channel, for example `#council`, and run `/invite @Council` in it. The app can only read and post in channels it has joined.

**5. Collect the IDs:**
- **Channel ID:** open the channel name → bottom of the **About** tab (`C…`).
- **Your member ID:** your profile → **⋮** → **Copy member ID** (`U…`).

**6. Set the tokens in your shell before starting the session:**

```sh
export SLACK_BOT_TOKEN=xoxb-…
export SLACK_APP_TOKEN=xapp-…
```

Put these in your shell profile or a secrets manager, not in a `.env` file in the repo. The sandbox blocks reading `**/.env`, so code I run couldn't load it. Variables you export before starting the session are passed down to my commands.

## Proposed `council/slack.yaml`

```yaml
# Operator-maintained. Agents read this file; they MUST NOT edit it.
# No secrets: tokens come from SLACK_BOT_TOKEN and SLACK_APP_TOKEN.

channel:
  name: council            # for people reading this file; the code uses the id
  id: C0123456789

operators:                 # Operator Handle -> Slack user ID (INTR D2)
  "@dylrei": U0123456789

approvers:                 # who may approve completing a Release (Intent: only @dylrei)
  - "@dylrei"
```

**Why each part:**
- **`operators` is separate from `approvers`.** The map says who someone *is*, and `approvers` says who *counts*. A second Operator can join the conversation without being able to approve. A general approver rule (the Approver column in `ROLES.md`) can replace `approvers` later.
- **No bot user ID.** The code gets it at startup from Slack's `auth.test` call, so the file can't go stale. That ID is what the adapter uses to drop the app's own messages (INFRA D7).
- **No timeout.** The 60-minute default lives in code and can be overridden per request (INTR D5), so it's a run setting rather than workspace config.
- **No env var names.** The names are fixed in code. Putting them in the file adds a setting without adding any flexibility.

Do you want `approvers` in the file? I recommend it. Without it, "only @dylrei counts" has to be hard-coded. If you agree, I'll add the file's layout to INTR D2.

When the app, `council/slack.yaml` and the prototype branch exist, tell me and I'll build the round-trip prototype.