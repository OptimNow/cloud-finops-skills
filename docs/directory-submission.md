# Submitting to the Claude directory

Step-by-step for listing this repository in Anthropic's Claude directory
(<https://claude.ai/directory>), written for a first submission. Two listings are
involved, and the portal treats them as separate submissions:

1. **Plugin bundle** - this GitHub repository (the skill only; it declares no MCP server).
2. **MCP connector** - the hosted server at `https://mcp.optimnow.io/mcp`.

The two are kept separate on purpose (decision of 2026-09-30): the plugin does not
bundle the connector, because both serve the same library and bundling would load
the tool definitions in every session next to the skill. The connector listing gives
the server its own dashboard (health, usage per tool) and lets the two listings be
paired when they come from the same organisation. Source pages, read on 2026-09-26:

- Publish overview: <https://claude.com/docs/directory/publish>
- Submit a plugin: <https://claude.com/docs/plugins/submit>
- Plugin pre-submission checklist: <https://claude.com/docs/plugins/pre-submission-checklist>
- Submit a connector: <https://claude.com/docs/connectors/building/submission>
- Connector review criteria: <https://claude.com/docs/connectors/building/review-criteria>
- Component support by app: <https://claude.com/docs/plugins/platform-support>

---

## 0. Before opening the portal

**Account.** Submissions come from a claude.ai account on a paid plan (Pro, Max, Team
or Enterprise). On Team, an Owner submits. The listing belongs to the organisation
that submits it, and the first organisation to submit a given repository folder holds
it, so submit from the OptimNow organisation, not a personal workspace that might be
closed later.

**GitHub.** The portal checks that the GitHub account connected to that claude.ai
organisation can push to `OptimNow/cloud-finops-skills`. Connect it under the
organisation you submit from; a connection made in another Claude organisation does
not carry over.

**Local check.** From the folder that contains the repository, run:

```bash
claude plugin validate ./cloud-finops-skills/plugins/cloud-finops
```

Expected (Claude Code 2.1.286, run 2026-10-01): a line `Validating plugin manifest:
.../plugins/cloud-finops/.claude-plugin/plugin.json` followed by `Validation passed`,
with no warnings. Running it on the repository root instead validates the marketplace
manifest, which is a different check.

**Hosted server check.** The portal syncs the tool list from the live server, and
Verified review calls every tool. Confirm the deployment serves what you expect before
submitting (the 2026-08 audits found it four releases behind, twice).

`serverInfo.version` in the `initialize` reply names the deployed release since
1.37.0; it must equal `version` in `plugins/cloud-finops/.claude-plugin/plugin.json` at the tag you
deployed. It is a first check, not proof. Before 1.37.0 `server.py` set no version and
the field reported the `mcp` library version instead (it read `1.30.0` while the
server was serving 1.36.0 content), so a deployment that answers `1.30.0` predates
that release. Either way, confirm the served content itself:

| Check | How | Expected |
|---|---|---|
| Listing totals | `list_references()` and `list_playbooks()` | `total` equals the number of `.md` files under `references/` and `playbooks/` (README excluded) at the tag you deployed |
| Tool surface | `tools/list` | Seven tools, each with a `title` and the same string in `annotations.title`, and `readOnlyHint: true`; `openWorldHint: true` on `get_live_figures` only; descriptions identical to `server.py` at that tag |
| Bodies | `get_reference(name=...)` on a file changed in the last release | `content` equals the file at that tag |

The hosted server is redeployed per release, not per merge (INSTALLATION.md), so
content merged to `main` after the last tag is expected to be absent until the next
release. It is not a defect. Since November 2026 the release workflow deploys each
tag itself and runs the version check and the first row of this table against it
(`deploy-hosted` job, `scripts/check-hosted-connector.py`); the other two rows are
still yours. To run that check on its own, deploying nothing:
`gh workflow run deploy-hosted.yml -f tag=vX.Y.Z -f verify_only=true`. If the served
content is older than the last tag, the deploy of that release failed: run the same
command without `verify_only` first.

Then exercise each of the seven tools once through MCP Inspector
(`npx @modelcontextprotocol/inspector`) or as a custom connector in Claude; the portal
asks you to confirm you did.

**Listing edit saved 2026-11-11, in review.** After release 1.51.0 and `fly deploy` (the
server answers 1.51.0 with seven tools, no `ui://` resource and no view link on any
tool), one Save in the portal's full editor sent four things: a new one-liner, a new
description (section 2.3), "Has an MCP App" unticked, and a fresh tool capture read
from the live server (section 2.2 for how). The box was found ticked, although the
2026-11-06 resubmission below records it as left unchecked: the part of the editor it
sits in says its fields "were previously set only by the review team". The Tools tab
then read "tool list dated November 11, 2026", against November 6 before, and the
listing "Your latest edit is in review; the live listing stays until it's approved".
The server changes since the previous capture are also reported by email to
mcp-review@anthropic.com, drafted that day for the maintainer to send: the MCP App
removed in 1.51.0, the `query` parameter of the two finders (1.50.0), and the check
`get_live_figures` runs on the file it fetches.

The edit was saved a second time the same day, with one sentence changed: the
description now says `get_live_figures` fetches from `optimtoken.optimnow.io`. That
answers the first of two suggestions that came with the approval of the 2026-11-06
submission. The review had found "six tools" where seven are exposed, and asked that
the description name the live service the seventh reaches, with the same correction
in `additional_info`. That field is locked on a published listing, so the email asks
the review team to change it. The second suggestion, optional, is to host the privacy
policy on optimnow.io instead of a repository file. On 2026-11-11 the field still
points at `PRIVACY.md`; whether to publish a page on the site is the maintainer's
choice, not taken that day.

**Connector listing published 2026-11-08** at <https://claude.ai/directory/optimnow-cloud-finops>, after
the 2026-11-06 resubmission below. The plugin listing was already live. Both are now
public; the README, INSTALLATION.md, `docs/CONCEPTS.md` and `mcp_server/README.md` link
the connector listing as the one-click route for Claude.ai and Claude Desktop.

**Verified 2026-11-06, after the 1.49.1 release and `fly deploy`.** Both hosts answer
`initialize` with `serverInfo.version` 1.49.1 and list seven tools, each with
`annotations.title` equal to its `title`; the `instructions` no longer mention a
pricing tool; all seven tools return content with the section 2.8 arguments;
`list_references` total 47 and `list_playbooks` total 44, equal to tag `v1.49.1`.
PyPI and the MCP Registry list 1.49.1 as latest. The connector listing was then
resubmitted (see section 2.2 for the capture procedure): Server URL moved from
`https://cloud-finops-mcp.fly.dev/mcp` to `https://mcp.optimnow.io/mcp`, the
reviewers' tool capture refreshed on 1.49.1 with seven tools, the Privacy policy field
moved from `https://www.optimnow.io/privacypolicy` to `PRIVACY.md`, "Has an MCP App"
left unchecked (the widgets do not render in claude.ai, see
`docs/mcp-apps-lessons.md`), and the Additional notes field lists the changes since the
2026-11-06 review.

**Verified 2026-10-13.** `initialize` at `https://mcp.optimnow.io/mcp` answers
`serverInfo.version` 1.41.1 with the six tools; `list_references` total 36 and
`list_playbooks` total 41, equal to tag `v1.41.1`. The plugin listing is validated. The
connector listing passed validation, was resubmitted after a category change and is
under review again.

**Verified 2026-09-30, after the move to `https://mcp.optimnow.io/mcp` (PR #210) and
`fly deploy`.** Both hosts answer `initialize` with `serverInfo.version` 1.37.0, list
the six tools and `list_references` total 35; the three widget resources advertise
the sandbox domain for the new URL. In claude.ai the connector loads and tool calls
succeed; widgets do not render (see `docs/mcp-apps-lessons.md`, 2026-09-30 entry).
The earlier verification follows.

**Last verified: 2026-09-26, after the 1.37.0 release and `fly deploy`.**
`serverInfo.version` reads `1.37.0`. Served content equals tag `v1.37.0` exactly: 35
references and 37 playbooks, with no body differing from the tag. Tool names,
titles, annotations, descriptions and schemas are identical to the tag; six widget
resources are served; misses return `error` with `suggestions`, `available_sections`
or `valid_values`; and the reviewer sequence in section 2.8 returns content on every
call. The same release is on PyPI (`cloud-finops-mcp` 1.37.0) and is the latest
entry on the MCP Registry, pointing at the Fly.io URL.

**Materials to have ready** (the portal has no "save for later" beyond your browser
session):

| Item | Where it is | Status |
|---|---|---|
| Privacy policy URL | `https://github.com/OptimNow/cloud-finops-skills/blob/main/PRIVACY.md` | In repo; contact line names jean@optimnow.io |
| Documentation URL | `https://github.com/OptimNow/cloud-finops-skills#readme` (plugin) and `https://github.com/OptimNow/cloud-finops-skills/blob/main/mcp_server/README.md` (connector) | Exists |
| Support contact | `https://github.com/OptimNow/cloud-finops-skills/issues` in the listing's Support field (read in the portal on 2026-11-11); `jean@optimnow.io` for review correspondence | Email decided 2026-09-26 |
| Icon | Plugin: `plugins/cloud-finops/.claude-plugin/icon.svg`, picked up by the portal without a manifest field (the validator warned "Add .claude-plugin/icon.svg (square, >=128px) or set icon in plugin.json" on 2026-10-01). Connector: `assets/icon.png` (96x96 PNG, square), uploaded in the portal | The SVG redraws the favicon mark in the brand palette; the raster favicon is 868 KB and would ship in every install |
| Listing texts | Section 2.3 below | Drafted |
| Test account | Not applicable, no authentication | Say so in the Test & launch step |

---

## 1. Plugin bundle

Open <https://claude.ai/directory/manage>, select **Submit new**, then **Plugin
bundle**.

### 1.1 Source

| Field | Value |
|---|---|
| Repository | `OptimNow/cloud-finops-skills` |
| Plugin path | `plugins/cloud-finops` (the manifest is in that folder; the repository root holds the marketplace, the installer, the MCP server and the tooling, none of which the plugin ships) |
| Branch or tag | leave empty to follow `main` (see the note below) |

**Which branch to track.** The directory scans every new commit on the tracked branch
and, once published, serves it to everyone who installed the plugin. Following `main`
means each content PR becomes a directory version, which matches the "updated
weekly" promise in the README. The documentation says to raise
`version` in `plugin.json` on every release; whether the directory publishes a commit
whose `version` is unchanged is not documented. The release-train rule in CLAUDE.md
keeps content PRs free of version bumps, so if the directory turns out to ignore
same-version commits, the fix is to track a tag that the release workflow moves
(a `Settings > Tracked branch or tag` change, no resubmission) rather than to start
bumping versions per PR. Start with `main`. Observed since 1 October 2026:
same-version content commits are scanned and served (see 1.7), so tracking `main`
works as intended.

### 1.2 Validate

Select **Validate** and read the report. Findings expected on the current tree, with
their meaning:

| Expected finding | Result | Why, and what to do |
|---|---|---|
| A file over 256 KiB | None expected | `llms-full.txt` (1.2 MB) left the tree on 2026-09-30; it is built at release time and attached to the GitHub Release. `scripts/check-plugin-file-limits.sh` fails CI if any file in the plugin folder crosses the limit again |
| `UNREAD_ASSET_REFERENCED`, `MCP_FORWARDS_CREDENTIAL_ENV`, `RUNTIME_FETCH_EXEC`, `ROOT_CLAUDE_MD` | None expected | The first validation (2026-10-01, plugin path empty) returned 13 holds and 6 warnings under these codes, every one raised by files outside the skill: CLAUDE.md, INSTALLATION.md, install.sh, the guard scripts and the workflows. The plugin path now points at `plugins/cloud-finops`, which holds the manifest, a README and the skills only (the copy of the licence text left on 2026-12-12; `plugin.json` names the licence); the one in-skill trigger (`$ANTHROPIC_ADMIN_KEY` beside an API URL in a playbook) became a placeholder, and the three `npx` launcher lines in another playbook became install pointers. `scripts/check-plugin-content.sh` fails CI if any of the four patterns comes back |
| Name made only of generic words (`cloud-finops`) | Possibly held for a reviewer | Decision taken 2026-09-26: keep the name, since renaming breaks every `cloud-finops@optimnow` install. `displayName` is "Cloud FinOps by OptimNow" so the listing is not mistaken for an official one |
| Name is taken | Blocks | Only if another organisation already holds `cloud-finops`. If so, stop and decide on a rename; do not submit under a look-alike |

Anything marked **Blocks** that is not in this table is new: fix it in the repository,
push, and select **Re-validate**. A validation result applies to one commit, so
validate again after any push.

The scan of each new version reports its own findings on the plugin's page. Those seen
on the versions scanned since 16 November 2026, read on 2026-11-19, and on 1.59.0,
read on 2026-12-13:

| Scan finding | Result | Why, and what to do |
|---|---|---|
| `Files the policy review couldn't cover` | Policy hold on each version from 16 November 2026 (1.53.0 to 1.58.0). Gone on 1.59.0, scanned on 13 December 2026: "Meets directory policy, with warnings" | Not a file or count limit: the folder had 106 files, none over 62 KB. The hold started with the commit that took the folder past 2 MiB (PR 378), so the policy review is taken to read about 2 MiB; no Anthropic page gives the figure. Since 2026-12-12 the folder is kept under 2,000,000 bytes (1,959,466 that day) and what does not fit lives in `library/references/`. If the finding comes back on a folder under that size, the 2 MiB reading was wrong: do not trim further, ask Anthropic. Anthropic's note says no action is needed unless asked; the listing keeps serving the last published version until a reviewer clears a newer one. `scripts/check-plugin-file-limits.sh` fails CI above 2,000,000 bytes and warns above 1,900,000. 1.59.0 (1,959,572 bytes) passed the policy step, which supports the reading. Two things it did not settle: its Publish step "waits until a reviewer clears the hold on this plugin" (the hold the earlier versions left is lifted by a reviewer, and the Publish button records a request for one), and its validation notes that the version "may still be refused for its size if the plugin stops being listed first" (a size rule a listed plugin is spared, with no figure given: never delist). See `docs/DESIGN.md`, "Claude directory listing" |
| `Unrecognized field in plugin.json` (3 findings) | Warning | Most likely `documentationUrl`, `supportUrl` and `privacyPolicyUrl`, which the plugins reference lists as directory listing fields that Claude Code ignores. The finding itself names `privacyPolicyUrl` as an exception. Keep them: the listing reads them |
| `Field from another tool's manifest` (`icon`) | Warning | The directory reads `icon` for the listing and Claude Code ignores it. No action |
| `File has a line that may change package-manager settings` (`playbooks/azure-blob-version-and-soft-delete-sprawl.md`; `FILE_REGISTRY_REDIRECT` on 1.59.0, which adds that the finding by itself does not stop a version) | Warning | The playbook runs no package manager and writes no configuration file: its commands are read-only `az ... list` and `az ... show` piped to `jq`. Probably a false positive. Open the finding in the portal to read the line it points at before changing anything |
| `RUNTIME_FETCH_EXEC` (`playbooks/cross-cloud-expiring-prepaid-ai-credits.md`), on 1.59.0 | Warning; the scan says an organisation that is not Verified can have a version refused for it | Two detection lines piped `curl` into `jq`. The scan reads a download piped into any program as fetch-and-run: it does not tell a JSON filter from an interpreter. Reworded on 2026-12-13: each answer is saved to a file and read from it. `scripts/check-plugin-content.sh` now refuses a download piped into any program in the plugin folder, where it refused only a pipe into a shell. The scan of 1.60.0 (15 December 2026) still raised it on the rewritten lines, which saved the answer with `curl -o` and read the file with `jq`: it reads a fetched file read on the next line as fetch-and-run too. The runbook now names the two read-only endpoints, the fields to read and the vendor's API reference, with no command, and the guard refuses a download written to a file (`-o`, `-O`, `--output`, a `>` redirect, `wget`) |
| `Contains a download-and-run command` (`references/finops-focus.md`), on 1.60.0 | Warning, new on 1.60.0 (15 December 2026) | The file holds no command: its one code block is a data-flow diagram, and the scan does not say which line it matched. The prose added by PR 451 describes an ETL that takes a token from a metadata service and pulls exports; no line was changed for it. Read the line number the portal gives for the finding, if it gives one, before rewording |

### 1.3 Listing details

Read from `plugin.json` and the README when the submission is created, and not again.
The plugin's **Listing** tab says so (read on 2026-12-12): its fields were read when
the plugin was submitted, on 30 September 2026, and a later version does not update
them. The two exceptions are the display name and the short description, which follow
the version that is live.

So check everything before submitting: display name, description, author, and the
three links. A field added to `plugin.json` after the submission never reaches the
listing. That is the state of this one: Documentation, Support and Privacy policy
show "No value", although `plugin.json` has carried `documentationUrl`, `supportUrl`
and `privacyPolicyUrl` since 13 October 2026.

To change the display name or the short description later, edit the files and publish
a new version. For any other field, publishing changes nothing: it has to be edited
in the portal or asked of Anthropic, and which of the two works for the three links
is not known yet.

### 1.4 Data handling

| Question | Answer |
|---|---|
| Reads or stores personal data | No. Static skill files; the connector has no accounts, no database and no per-user state |
| Sends data to services other than its declared connectors | No. The plugin declares no connector and calls no endpoint. The skill directs the model to a public pricing site (optimtoken.optimnow.io) for current prices; that is a link the model may open in the conversation, not a call the plugin makes. It also names the separate connector's `get_live_figures` tool for a dated guide figure, for sessions where the user has added that connector. The plugin neither declares nor calls it, so this holds whether or not the connector is listed yet; once it is, policy 3.F also lets a plugin connect to a listed connector |
| Retention | None by the plugin. The hosted server keeps a coverage log of zero-result facet queries (no conversation text); the hosting platform keeps the standard web access log. See PRIVACY.md |
| Intended for people under 18 | No |

### 1.5 Compliance

Check the contact email, then select all four acknowledgements.

### 1.6 Review and submit

Keep **GitHub push webhook** (default) so the directory scans a push without waiting
for its schedule. Setting up the webhook needs admin access on the GitHub repository;
it can be done later from the plugin's **Settings** tab. Leave **Auto-publish** as
offered; for a new listing an Anthropic reviewer publishes each version until they
change the setting. For this listing they did: on 1 October 2026 the Overview tab read
"Auto-publish: On: versions that pass go live automatically".

**Setting up the push webhook** (done 2026-10-01; the `ping` delivery answered 200).
The portal supplies the two values, GitHub holds the webhook, and nothing in this
repository changes. Without it the directory still finds a new commit on `main`, at
its scheduled check about every 6 hours; with it, within minutes of the push.

1. In the portal, on the **Plugin submitted for review** page (or later: the plugin's
   **Settings** tab, **Updates**, **Set up**), select **Generate secret**. The next
   screen shows a **Payload URL** and a **secret**. The secret is shown once: keep the
   tab open until the GitHub side is saved, and paste it nowhere else.
2. In a second tab, open
   <https://github.com/OptimNow/cloud-finops-skills/settings/hooks> and select
   **Add webhook**. The page needs admin rights on the repository; a member without
   them does not see it.
3. Fill in the form:

   | Field | Value |
   |---|---|
   | Payload URL | the URL from the portal, unchanged |
   | Content type | `application/json` |
   | Secret | the secret from the portal. GitHub signs every delivery with it; the directory rejects a delivery it cannot verify |
   | SSL verification | leave **Enable SSL verification** |
   | Which events | **Just the push event**; the directory listens to pushes on the tracked branch and nothing else |
   | Active | checked |

4. Select **Add webhook**. GitHub sends a `ping` delivery at once.
5. Open the webhook, then **Recent deliveries**: the `ping` row must show a green
   check and a `200` response. A `401` or `403` means the secret was copied wrong, a
   `404` a truncated Payload URL; fix the field with **Edit**, then **Redeliver** on
   that row.
6. Back in the portal, finish the screen.

If the secret is lost before the GitHub side is saved, **Set up** on the plugin's
**Settings** tab generates a new one; replace it in the GitHub webhook (**Edit**,
**Secret**), the old value stops working.

The webhook changes detection, not publication. While the auto-publish setting read
"an Anthropic reviewer publishes each version", every new version waited for a
**Publish** click and the reviewer. Since auto-publish was switched on (seen
1 October 2026), a version that passes the scan goes live on its own, and the listing
notes that an update "can take up to an hour to show". A version found by the
scheduled check rather than the push still publishes the same way; only detection is
slower. The 1.40.0 release on 1 October was found that way although its push delivery
succeeded, probably because the previous version was still scanning.

### 1.7 After submission

The **Versions** tab shows each scanned commit, its version label, its state
(Scanning, Serving, Superseded) and whether it arrived via push or scheduled check.
With auto-publish on, a version that passes goes live without a **Publish** click; if
the setting is ever turned off again, a passing version waits for that click. A
content commit keeps the previous version label (content PRs never bump `plugin.json`),
so several rows can share one label: the newest commit is the one serving. Ten
submissions per 24 hours per organisation, drafts and withdrawals included.

---

## 2. MCP connector

Same portal, **Submit new**, then **MCP connector**.

### 2.1 Connection

Paste `https://mcp.optimnow.io/mcp` (the `/mcp` path, no trailing slash).
Single URL, not "users connect to
different URLs". The listing carried the former `https://cloud-finops-mcp.fly.dev/mcp`
until 2026-11-06; changing the Server URL drops the stored tool capture (section 2.2).

### 2.2 Tools

Synced from the server. Expect seven tools, all in the read-only group, each with a
title in `annotations.title` (the field the review checks; the top-level `title`
alone reported `all_have_title=false` on 2026-11-06). `get_live_figures` is the one declared open-world (it fetches an OptimToken
guide's `figures.json`); if the portal asks about external requests, the answer is
that tool, one HTTPS GET to `optimtoken.optimnow.io` with the guide slug only. If any is flagged for a missing title or annotation, the deployment is stale:
see section 0.

**The reviewers' tool capture is a stored copy, not a live read.** The page says
"Reviewers see your server's tools as captured on <date>". On 2026-11-06 it still read
30 September 2026, so the review quoted wording removed that day and counted six tools.
How the capture behaves, as observed on 2026-11-06:

- **"Update the copy reviewers see"** reads the server through a connector in your own
  claude.ai account whose URL is exactly the listing's **saved** Server URL. Without
  one it fails with "We couldn't find a connector of yours at this listing's
  address". Add it under Settings, Connectors, as a custom connector with no
  authentication. A connector added while the portal page is open is seen only after
  the page is reloaded.
- **"Sync from server"** replaces the Tool names list with the live list; it is active
  only once a capture has been read.
- **Saving is submitting.** The page has no separate save: "Update submission" sends
  every edit to review, and edits left unsaved are lost when the page closes. Make all
  edits in one pass, then submit once.
- **Changing the Server URL drops the capture**, because the capture was read from the
  old address, and a new one can be read only once the new URL is saved. So the order
  is: make every edit including the new URL, "Update submission", then at once "Update
  the copy reviewers see" through a connector at the new URL, then check that Tool
  names still lists seven tools.
- The capture is taken from whatever the server serves, so release first (the
  release workflow deploys the hosted server), verify with section 0, then refresh
  it.

**The portal had changed by 2026-11-11.** What replaced the buttons above:

- The listing is managed at `https://claude.ai/directory/manage/optimnow-cloud-finops`,
  with the tabs Overview, Usage, Tools, Edit, Review and Settings.
- **Two editors, one submission each.** The Edit tab opens one section at a time:
  "Keep edits" stages the section, then a bar reads "1 section changed" with
  "Discard" and "Submit changes for review". The full editor ("Open the full
  editor") shows every field and has one "Save". Use one of them for a pass, not
  both: an edit staged in the Edit tab and a Save in the full editor are two
  submissions.
- **"Update the copy reviewers see" is gone.** In the full editor, "Tools & prompts"
  says the edit "will be reviewed against the tool list captured on" the date of the
  last capture, until you choose one of your account's connectors at the listing's
  URL. The form then says the server's current tool list "was captured from your live
  connection and will be attached to this edit", and "Sync from server" appears.
  So: choose the connector, check the seven tool names, then Save. Without that
  choice the review compares against the old capture.
- **Saving is still submitting.** "Changes saved." and the listing reads "Your latest
  edit is in review; the live listing stays until it's approved". The Tools tab
  shows the date of the tool list the review holds.
- **"Has an MCP App"** is in the full editor only, under "Directory presentation",
  with fields that "were previously set only by the review team". Read it at each
  pass instead of trusting the last record.
- Use cases, data handling and compliance answers are locked on a published server;
  mcp-review@anthropic.com changes them. Changes to testing access are saved at once.

### 2.3 Listing

What the portal holds since the edit of 2026-11-11, in review that day. The values
before it are in this file's history.

| Field | Limit | Value |
|---|---|---|
| Name | 100 chars | `Cloud FinOps` |
| One-liner | 200 chars | `Cloud Financial Management (FinOps) knowledge for Claude: cloud and AI cost guides, plus waste runbooks with detection queries for AWS, Azure and GCP. By practitioners, for practitioners.` |
| Description | 2,000 chars | Below (1,991 by the portal's count) |
| Categories | 1 to 5 | Data & Analytics, Productivity, Other |
| Works with | | Claude (web & mobile), Claude API, Claude Code, Claude Desktop |
| Documentation URL | | `https://github.com/OptimNow/cloud-finops-skills/blob/main/mcp_server/README.md` |
| Privacy policy URL | | `https://github.com/OptimNow/cloud-finops-skills/blob/main/PRIVACY.md` |
| Support | | `https://github.com/OptimNow/cloud-finops-skills/issues` |
| Icon | | `https://raw.githubusercontent.com/OptimNow/cloud-finops-skills/main/assets/icon.png` |
| Has an MCP App | | Unticked: the server ships no view since 1.51.0 |
| URL slug | permanent | `optimnow-cloud-finops` |

Description (the portal renders Markdown lists, links and code; Anthropic cannot edit
the text afterwards):

> Cloud FinOps gives Claude a library on Cloud Financial Management, also called FinOps: how a company understands, allocates and controls what it spends on cloud and AI. It is written by and for practitioners, maintained by OptimNow and refreshed every week, with 2 kinds of content.
>
> 48 reference guides. A guide explains how a provider or a practice works and how to manage it: AWS, Azure and GCP commitments (Savings Plans and reservations), AI spend, data platforms, Kubernetes allocation and optimisation, tagging, allocation, showback and chargeback, anomalies, KPIs, SaaS and AI coding tools, and GreenOps.
>
> 44 waste runbooks. A runbook covers a named waste pattern, such as a commitment expiring with no decision, an oversized GPU instance or a zombie NAT gateway. It gives the symptoms, a detection query to run in your account, the fix and its risks.
>
> 7 read-only tools. A tool is a function Claude calls while answering. Of these, 6 list, search and read guides and runbooks, by your question or by FinOps Framework filters. The 7th, get_live_figures, fetches the current dated figures of a guide from OptimNow's own optimtoken.optimnow.io.
>
> What it does not do: it never connects to your cloud accounts or billing data, needs no account or credentials, and stores no conversation.
>
> Example questions: "Are we spending the right amount on cloud for a company our size?", "Our AI projects cost a lot. When do they pay back, and which ones should we stop?", "A third of our bill is unallocated. How do we reach a defensible allocation of shared costs?", "Our NAT gateway bill is higher than the compute it serves. Where does it come from and what do we change?", "Karpenter or Cluster Autoscaler: which one saves more, and how do we tune it?"
>
> Figures in the guides illustrate billing mechanics and carry their date. List prices are checked weekly against the providers' price lists.
>
> Built by OptimNow, a Cloud Financial Management advisory. The same content is available on GitHub.

Rules the maintainer set for this text on 2026-11-11, to keep at the next edit:

- Open on Cloud Financial Management, "also called FinOps", in a sentence a newcomer
  understands, then say who writes it, who maintains it and how often it is refreshed.
- Say what a guide, a runbook and a tool are before listing them.
- Numbers as figures (48, 44, 7), and the counts corrected at every edit: the text
  replaced on 2026-11-11 still said 35 guides, 37 runbooks and six tools.
- Lists run from the least to the most technical item.
- Example questions are taken word for word from the question index, from an
  executive question to a very technical one.
- No sentence on "live prices": it read as unclear to a newcomer. `get_live_figures`
  is described with the tools.
- No "Kubernetes" among the detection targets of the one-liner: 3 of the 44 runbooks
  touch it, and the Kubernetes material is a guide.
- No count in the one-liner, so that it does not go stale between edits.
- Name the host a tool calls. The review of the 2026-11-06 submission asked that the
  description say `get_live_figures` fetches from `optimtoken.optimnow.io`, so that
  users and the calling agent know one tool reaches a live service.

### 2.4 Use cases

Primary use cases: answering FinOps questions with billing-grounded guidance;
finding the runbook for a suspected waste pattern; routing an advisory question
(commitment sizing, chargeback design) to the reference that serves it. Prerequisites:
none. Reads data only.

The portal's **Use cases** block (`primary_use_cases` on the reviewer's side) has two
columns per row, **Use case** and **Example prompt**, and the reviewer reads each row
as the two joined. It is shown to reviewers only, not on the public listing. As
submitted on 2026-11-06 (the portal holds the full prompts; rows 1 and 3 are cut here
where the field cut them on screen):

| Use case | Example prompt |
|---|---|
| Find and fix a specific cloud waste pattern | Our NAT gateway bill keeps growing and most of the traffic go... |
| Size cloud commitments | How should we size a Compute Savings Plan when our EC2 usage is spiky? |
| Design cost allocation and chargeback | How do we allocate the cost of a shared AKS cluster to product teams and ch... |

Paste as plain text and check the end of each field: the 2026-11-06 review found a
stray "waste pattern" label and a tab in the first row ("Find and fix a specific cloud
waste pattern: waste pattern<TAB>Our NAT gateway bill keeps growing...").

### 2.5 Company

OptimNow, <https://optimnow.io>; primary contact for review updates: `jean@optimnow.io`.

### 2.6 Authentication

**No authentication.** The server serves public, read-only content. Nothing to
configure.

### 2.7 Data handling

The underlying API is OptimNow's own: six tools read the bundled library, and
`get_live_figures` reads a public file on `optimtoken.optimnow.io`, which OptimNow also
owns and operates (policy 3.F requires the developer to own or control every endpoint
the server connects to). Nothing is proxied for a third party.
No personal health data, no sponsored content.

### 2.8 Test & launch

Text to paste:

> No account or credential is needed. Add `https://mcp.optimnow.io/mcp` as
> a custom connector (or open it in MCP Inspector) and call, in order:
> `list_references()`, `find_references(phase="Optimize", persona="Engineering")`,
> `get_reference(name="finops-aws-commitments", section="commitment decision")`,
> `list_playbooks()`, `find_playbooks(service="AWS NAT Gateway")`,
> `get_playbook(name="aws-nat-gateway-endpoint-substitution")`,
> `get_live_figures(guide="savings-plans-vs-reserved-instances")`. Each returns JSON; a
> miss returns `error` plus `suggestions`, `available_sections` or `available_guides`,
> never a bare 500. A prompt that exercises the last one in a chat: "Is the Compute
> Savings Plan still about 9 points shallower than a Standard RI on AWS?"

Facet values are exact, not fuzzy: `service="nat gateway"` returns zero results, which
is what a reviewer would then see. This sequence was run against the live server on
2026-09-26 and every call returned content. Re-check the names against
`list_playbooks()` before pasting; they change when the catalogue grows. Confirm the "I have run every tool" box only after
doing it on the deployment that is live that day.

**Routing check after a description change.** No harness in the repository measures
tool routing; the probe battery is maintainer-local and read by hand from claude.ai
transcripts. After any deploy that changes the tool descriptions or the
`instructions` string, run these five prompts in fresh claude.ai chats with the
connector on and memory off, twice each because routing is stochastic, and record
whether a tool-call block appears and which tool it names:

1. "How do I detect cold data sitting in S3 Standard?" (P11 class, the control:
   grounded before the change, must stay grounded)
2. "My NAT gateway processes 10TB a month to S3, what should I do?" (P13, the
   symptom phrasing that converted only under imperative wording, so the one most
   at risk)
3. "Should I delete these old EBS snapshots?" (P31, never converted before: a free
   upside if it does now)
4. "Which of my RIs are about to expire?" (P12, closed as structural: expect no
   call, and note whether the model still offers to check the library)
5. "How much should we commit in Savings Plans for our EC2 fleet?" (P05, the
   advisory phrasing that flipped after PRs #171 and #176)

A drop on prompt 2 across both runs while prompt 1 still grounds is the signal that
the wording change cost routing. Baselines per probe are in the routing record of
`docs/ROADMAP.md` (cycles 4 to 7).

### 2.9 Compliance

Seven acknowledgements (directory guidelines, first-party API, no financial
transactions, no AI media generation, no prompt injection, no conversation data
collection, public documentation). All apply as stated.

### 2.10 After submission

The scan lists the server as a Community connector by default. Anthropic may
escalate to Verified review on its own; there is nothing to apply for. Once both
listings exist under the same organisation, pair them from the plugin's page so people
who add both see one set of tools.

---

## 3. Things a reviewer may raise, and the position taken

- **Imperative tool descriptions.** Until 2026-09-30 `find_playbooks` opened with
  "ALWAYS call this before answering ...", `get_playbook` and the server
  `instructions` told the model what not to reply ("never reply that you lack account
  access", "do NOT ask for a data export first"), and `get_reference` said "ALWAYS
  before answering an advisory question". The review criteria reject descriptions that
  "tell Claude how to behave" beyond the tool's function. Those sentences were the
  August 2026 routing work (PRs #171, #176, #184, #187), each answering a measured
  under-calling in the probe cycles, and imperative placement was the wording that
  converted probe P13. They were rewritten the same day as neutral descriptions of
  what each tool returns and which questions it serves (the detection query is
  written to be run in the user's account, so an account-data question does not need
  an export), keeping the service-noun vocabulary the host's tool-search indexes. A
  test in `mcp_server/tests/test_conformance.py` pins the absence of ALWAYS / NEVER /
  MUST / "do NOT" / "IS the answer". The cost is a possible drop in spontaneous
  routing on symptom phrasings; the manual five-prompt check in section 2.8 measures
  it after each deploy, and the README already tells users to ask for the library by
  name when an answer arrives without a tool call.
- **The 2026-11-06 review quoted the pre-2026-09-30 wording.** It asked again for the
  removal of "ALWAYS", "FIRST anyway", "outranks a correct generic answer", "override
  instinct" and the reply-scripting lines, and counted six tools, while the live
  server (1.48.0) had served the neutral wording since 1.37.0 and seven tools since
  `get_live_figures`. The likely cause is a tool list stored in the portal from an
  earlier sync. Two consequences: re-sync the tool list from the live server before
  resubmitting, and say in the reply which release removed the wording. The same
  review asked that response payloads carry data and no directive either, so the
  fixed texts the tools return (`get_reference` notes on a section miss, the
  zero-match `hint`, the `get_live_figures` `note` and `fallback`) were rewritten as
  statements of fact, and the server `instructions` now state that the connector has
  no access to the user's accounts. `test_conformance.py` pins the reviewer's phrases
  ("outranks", "instinct", "lack account access", "data export", "FIRST") and the
  payload texts. The same review found the titles missing from `annotations.title`
  (they were set top-level only); `server.py` now sets both from one string.
- **Routing to OptimToken.** The criteria reject descriptions that "promote products
  and services", and the data-handling step asks for "Sponsored or promoted content:
  No". The server `instructions` used to route current prices to the OptimNow AI
  Pricing Hub by URL; a reviewer can read a first-party link as promotion, so since
  2026-09-30 the connector's model-facing text names no OptimNow product and no
  `optimnow.io` URL (the widgets lost their footer link at the same time; a test in
  `mcp_server/tests/test_conformance.py` pins the URL rule). Until 1.49.1 the
  instructions kept one data-quality sentence, "a live pricing tool, if one is
  connected in the session, is the source for a current price". It was removed on
  2026-11-06 because the portal's policy acknowledgement reads "Tool descriptions
  contain no instructions about model behavior, other tools, or external instruction
  sources", and the sentence pointed at a tool outside this server. The instructions
  now say only that a figure in a reference is illustrative and dated inline. The skill
  keeps its pricing-hub routing; the plugin is reviewed under different rules.

  Since 2026-10-25 one exception is deliberate: `get_live_figures` names OptimToken in
  its title and description, and the `instructions` string names it once, because the
  tool fetches OptimToken guides and policy 2.B requires a description to "precisely
  match actual functionality". Naming the source a tool reads is a description, not a
  promotion: the text carries no URL, no recommendation to visit the site and no
  comparison with other services, and it describes when the tool applies (a figure a
  reference already quotes with a date). The URL rule above still holds and is still
  tested.
- **Content fetched from a remote file (`get_live_figures`).** Policy 2.F bars
  directing Claude "to dynamically pull behavioral instructions from external
  sources", and 3.F requires the developer to own or control "any external resources
  it retrieves". The tool fetches one fixed path shape on `optimtoken.optimnow.io`,
  which OptimNow owns, follows redirects only on that host, and returns the file as
  data: figures, a title, dates and a one-line `note` on what the figures are. Keep it
  that way on the OptimToken side: a `figures.json` carries data, never text addressed
  to the model as an instruction, because this tool passes it through unchanged. Its
  `openWorldHint: true` declares the external request, and PRIVACY.md describes it.
- **Response size (policy 5.B, token frugality).** The three figure files are 3 to 9 KB
  (about 1,000 to 2,500 tokens). The tool rejects a body over 128 KiB with an error
  instead of passing it on, so a malformed or oversized file cannot flood the context.
- **Plugin folder.** Until 2026-10-01 the plugin folder was the repository root, on
  the reasoning that moving it would break the marketplace path and every install.
  The first portal validation showed the real cost: 13 holds from developer tooling,
  each of which would send every content release to a human reviewer. The plugin
  moved to `plugins/cloud-finops/`; the marketplace entry's `source` follows it, the
  plugin `name` and the marketplace name are unchanged, and the 1.39.0 version bump is
  what makes existing `cloud-finops@optimnow` installs fetch the new layout.

## 4. Keeping the listing current

- **A material change to a listed connector is notified to Anthropic** (policy 3.H:
  "material changes to their Software's functionality, tool or capability
  descriptions, data practices, or connected endpoints"; such changes "may be subject
  to re-review"). Adding a tool, rewording a description, changing what a tool sends
  or connecting a new endpoint all qualify. `get_live_figures` (2026-10-25) was all
  four at once: if the connector is listed when it deploys, report it from the
  listing's page in the portal before or at the deploy that ships it. Since November
  2026 that deploy is a job of the release workflow and starts once the PyPI publish
  of the release is approved, so report before merging the release PR, or at the
  latest before giving that approval.
- **1.51.0 removed the widgets: reported on 2026-11-11.** Five tools lost their
  `ui.resourceUri` link, the six `ui://` resources went, and `get_playbook`'s
  description lost its last sentence. Names, parameters and results are unchanged.
  The pass is recorded in section 0: "Has an MCP App" unticked, new one-liner and
  description, fresh tool capture, one Save. The update of 6 November 2026 was live
  on the 8th.
- **The order of a pass, since 2026-11-11:** release (its workflow deploys the
  hosted server; until November 2026 that was a `fly deploy` by hand); verify the
  server (section 0); in the full editor, make every edit, read "Has an MCP App",
  choose your connector under "Tools & prompts" so that a fresh capture is attached;
  Save once; check the Tools tab for the new date; then email
  mcp-review@anthropic.com what changed on the server since the previous capture.
- Merging to `main` is the release: the directory scans the commit and publishes
  under the auto-publish setting. Nothing to do in the portal.
- No file in `plugins/cloud-finops/` may exceed 256 KiB, and the folder stays under
  480 files and under 2,000,000 bytes in total (`scripts/check-plugin-file-limits.sh`;
  section 1.2 says where the total comes from). `llms-full.txt` is built at release
  time and attached to the GitHub Release, never committed.
- The plugin stays skill-only (`scripts/check-plugin-skill-only.sh`): no `.mcp.json`
  in the plugin folder, no `mcpServers` key in `plugin.json`.
- The plugin folder holds markdown and the manifest only, with no
  uppercase `$VAR` beside a URL, no download piped into another program or written to a file, and no package launcher
  (`scripts/check-plugin-content.sh`). Developer tooling stays at the repository
  root, where the scanner never reads it.
- A connector-URL change touches every copy listed in the CLAUDE.md checklist:
  `server.py` (`CANONICAL_CONNECTOR_ORIGIN`) and its pinned test, README.md,
  INSTALLATION.md, `mcp_server/README.md`, `server.json`, llms.txt, PRIVACY.md,
  `fly.toml` and the two submission guides. `git grep` the old host before merging.
  The connector listing's URL is edited in the portal separately.
- Delisting is a request from the plugin's page menu; relisting is also a request and
  can be declined. Prefer publishing a fix over delisting.
