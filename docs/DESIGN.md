# cloud-finops-skills: design reference

Sections moved verbatim from `CLAUDE.md` on 2026-11-08 to keep that file short. `CLAUDE.md`
keeps what an agent needs in every session and lists the sections below.

## Content update pipeline

**One circuit since 2026-11-28: the weekly digest watches, the pipeline applies.**
Two circuits used to watch the same sources. The "FinOps news digest" is a private
Claude cloud routine, outside this repository: every Saturday morning it reads the
source list, confirms each item on the provider's own page and writes a digest to
Drive with at most eight items to act on, each carrying the file and section it
belongs in. Since 2026-12-26 the same document also carries the week's recorded talks:
a second routine, run earlier that morning, digests up to five talks from a short queue
and confirms each mechanic on the provider's own page before it becomes an item (a talk
is a lead, never the source), and the digest numbers news and talk items in one
sequence. The `pipeline/` folder is the other half, on the maintainer's laptop
(gitignored, not part of the public distribution): it holds the apply path, the
guard rails and the review loop. Between 2026-10-01 and 2026-11-28 it also ran its
own scan and opened a public "Content update" issue, which is the part that was
merged away. See "Lessons learned", 2026-11-28, for what the two circuits cost and
why the scan's half was the half to drop.

How a change reaches a reference file now:

1. **The digest is the input.** `pipeline/run_digest.py` reads a digest markdown and
   a list of item numbers ("apply items 1, 3, 5 from the 2026-11-28 news digest") and
   queues those items as `pending-changes.json` records, which is the format the apply
   path already took. It refuses an item instead of letting it through half-formed: a
   missing bullet, no primary URL, no quote, a target file that does not exist, or a
   playbook target (the applier writes files directly under `references/` only, and a
   playbook target used to be dropped with a log line that reads like "no change
   needed"). Each item is checked against the library as it is on disk: the section
   named in the digest has to match a real heading, and where the digest names a
   paragraph rather than a heading, the record carries the file's heading list so the
   applier anchors on a real one.
2. **One source list for both circuits.** The routine's `sources.yaml` and its dated
   `sources-overrides-*.yaml` files live in the Drive kit folder and are the only
   list. The pipeline reads a synced copy under `pipeline/sources/`; it no longer owns
   a list of its own. A change to what is watched is one file dropped in Drive, which
   both circuits pick up.
3. **The apply path is unchanged:** list, preview a diff per file, approve or reject,
   then a guard-railed execute that snapshots, writes, validates and rolls back.
   *(Unchanged in its code. As installed on 2026-11-28 it could not start: the
   pipeline's config, rewritten that day for the scan, had lost the section the
   applier reads its model from. Found and repaired on 2026-11-29, before any run:
   see the P1 status in `docs/ROADMAP.md`.)*
4. **Verification is a check, not vigilance.** `run_digest.py` writes a verification
   sheet per digest (the primary source, the quotes, and every date and figure the
   digest supports). `pipeline/verify_applied.py` then reads the applied diff and
   reports any date, rate or figure on an added line that neither the digest item nor
   the file already carried. That is the deterministic half of the rule below: the
   applier invents dates and citations, and a date it invented is now a finding rather
   than something a careful reader catches.
5. **No automatic public issue.** The repository is public, and a scan that files its
   raw output there publishes its noise. Any GitHub trail is opened by hand and holds
   approved items only.

**In practice, as of 2026-12-20.** The four digests of December were applied in Claude
Code sessions, each applied claim re-read on its primary page by agents other than the
one that wrote it, and not through the apply path above, which has not run for real
since its repair on 2026-11-29. Whether to keep that path is open.

**The weekly apply (since December 2026).** A private cloud routine takes over that
session every Saturday, after the digest. It applies every item the digest marks to act
on, from the provider's own page and the guide behind an announcement, writes the
`provider-changes.yaml` entries, and opens one draft pull request from a
`claude/weekly-<date>` branch with a table of what was applied, what verification
changed and what was left out. Two checks stand between the writer and the maintainer.
`scripts/check-added-claims.py` refuses every date, rate or figure on an added line of the
library that neither the change's sources nor the file already carry: the deterministic
rule of `pipeline/verify_applied.py`, made public so that a routine in the cloud can run
it. And each applied claim is read against its page by a sub-agent that did not write it
and sees only the changed lines and the source, with a second pass that looks for
sentences a reader could misapply. The maintainer reads the pull request and merges it;
the routine never merges. A run that fails leaves no pull request, and the daily
checkpoint says so from the Sunday on ("Family jobs check" below).

**The scan is on four weeks' notice (from 2026-11-28).** The Saturday laptop task
keeps running in silent mode: `run_scan.py --silent` writes
`pipeline/state/SILENT-<date>.md` and tells no one. Run with
`--vs-digest <digest.md>` it writes only what it found that the week's digest did
not, using the same already-reported matching that drops a repeat. Four weeks of
that file is the evidence for keeping the scan or retiring the task
(`schtasks /Change /TN "FinOps Content Scan - Saturday" /DISABLE`). The task runs as
soon as possible after a missed start and waits for the network, so a laptop closed
or offline at 9:00 delays the scan instead of losing it.

**Correction of 2026-11-12.** From October 2026 (PR #241) this section said that a
private cloud routine had run the scan every Saturday since 2026-10-17, over about 35
sources, and had replaced the laptop scan. No such routine exists: the maintainer checked his
routines on 2026-11-12. The laptop scan had kept running on the 1st and the 15th and
opened issues #250 (15 October) and #292 (1 November). Its two monthly tasks had no
catch-up after a missed start and did not start on battery; one weekly task replaces
them.

**Cadence history.** Twice-monthly at launch; monthly from May to August 2026, when
each run needed 2-4 hours of human review; twice-monthly again from 2026-08-10, to
match the scan's 15-day lookback window; weekly since 2026-11-14. The lookback now
overlaps from one run to the next, and the scan skips what it has already processed.

**Rotating AI-pricing re-verification pass.** The monthly lot of the 15th (the 1st
until October 2026; see the "Operating rhythm" section of `docs/ROADMAP.md`), run by a
private cloud routine that opens a draft pull request, carries a re-verification pass
(one domain cluster per month, full surface quarterly). It exists because the scan detects news from sources but cannot
detect silent staleness in figures already sitting in the reference files - which
is how the June 2025 AWS GPU price cuts went uncorrected for 14 months (fixed in
PR #129). Since the dated-price rule (PR #141) and the figure purge (PR #142),
most of that surface is gone: LLM token rates are ratios and multipliers routed
to the AI Pricing Hub, and the figures that remain (SaaS seat prices, storage and
egress rates, which the hub does not serve) carry an inline as-of date. So the
pass is now a *date* check on a short list, not a re-pricing hunt across every
reference. Procedure and rotation table in `pipeline/MONTHLY_WORKFLOW.md`.

The pipeline is human-in-the-loop: nothing is changed automatically. Every
proposed update goes through preview, approve/reject, and a guard-railed
execute pass before touching any reference file.

Two things the guard rails cannot see, both observed in September 2026 and
written up under "Lessons learned" below: a scan that fires while the machine
is offline used to report success with zero items (the scan now records
`fetch_failure` instead), and the applier invents dates and citations, so every
applied item is verified against its primary source before the content PR is
left for review.

**Operational reference:** `pipeline/MONTHLY_WORKFLOW.md` (gitignored,
private; only present in the maintainer's local repo) is the step-by-step
doctrine for running a batch - pre-flight checks, per-item review,
execute, PR management, failure-mode handling, cost guidance. The
`pipeline/README.md` alongside it covers the same workflow at a lower
technical level. Both are intentionally kept out of public Git history -
they document an operating discipline that depends on credentials, file
paths, and infrastructure specific to the maintainer's setup, none of
which belong in the public repo.

**User reports (since 2026-11-09).** Two GitHub issue forms in
`.github/ISSUE_TEMPLATE/` take an answer that was wrong or incomplete (label
`answer-report`) and a question the library did not cover (label `coverage-gap`);
`config.yml` keeps blank issues open and links the troubleshooting, contributing and
privacy pages. They exist because the connector's zero-result log deliberately drops
the free-text `query` (PRIVACY.md), so apart from client engagements the forms are
the only source of real wordings. Triage, in order: reproduce on the surface the
report names, verify on the provider's own page, fix in a content PR whose
CHANGELOG line credits the issue, then add the wording as a probe in the
maintainer-local coverage battery (`pipeline/coverage-probes.md`) so it is re-run
before every release. A report that is right but out of scope goes to
`docs/ROADMAP.md` with the issue number, not to a silent close.

**The "what changed" digest (since 2026-11-10).** `references/finops-whats-new.md`
answers "what happened in the last month" and "what is coming" from a table per
month and a "Scheduled changes" table. Since 2026-11-16 it holds the scheduled changes
and the month of `as_of` and the one before; the earlier months of the 90-day window
are in `references/finops-whats-new-earlier.md`. The one file had reached the
15,000-token budget with any new entry pushing it over, and a split with two fixed
names was chosen over one file per month, which would have changed llms.txt, the
STRUCTURE tree, the entry points and the catalogue counts every month. The tables are generated: the source is
`scripts/provider-changes.yaml`, one entry per provider change the library applied
(`date`, `provider`, `service`, `change`, `file`, `section`, `source`), and
`scripts/render-whats-new.py` validates each entry (a closed provider list, a file and a
section that exist, no dash or price-word regressions) and rewrites the block of both files between
the markers; `--check` runs in CI. The 90-day window is counted from the file's
`as_of`, never from the clock, so CI cannot go red because time passed; entries past
the window stay in the YAML as the archive. Two duties follow. A content PR that
applies a dated provider change adds its entry (the pull request checklist asks for
it), written from the sentence the reference now carries, never from the scan's
summary. And `as_of` moves to the date of the scan a lot was reconciled with: it is
the freshness the reader is told, so it moves only when the scan's verified items are
all in. The file lives outside the plugin folder, which holds markdown only. It is
also the feed a live tool would read (ROADMAP, "Planned distribution").

**Price drift check (since 2026-11-09).** The infrastructure list prices the files
carry as dated illustrative figures (a NAT gateway hour, a gp3 GB-month, an App Service
plan, the GKE cluster fee, the Databricks DBCU plans: ninety-eight provider SKUs, written in
163 places across the playbooks and ten references) have no live source, unlike the AI
token rates routed to the AI Pricing Hub and the OptimToken figures the connector
serves. `scripts/price-manifest.yaml` lists each SKU once (`prices:`, with the query
that reads it on the AWS Price List API, the Azure Retail Prices API, the Google Cloud
Billing Catalog API or a Google pricing page) and each place its number is written
(`figures:`, with the derivation where the text carries a monthly or per-TB figure); an
Azure meter sold in volume tiers names the row it reads with `tier_minimum_units`.
`scripts/check-prices.py` fetches every price, applies the derivation and compares
with the number as written within a 2% tolerance that absorbs the rounding
("~$33/month"); `.github/workflows/price-drift.yml` runs it every Saturday and, on a
drift or a broken query, opens or updates one issue labelled `price-drift` with the
report. A throttled request (429), a 5xx or a dropped connection is retried up to four
times before it counts as a broken query: the first run in GitHub Actions, on
2026-11-11, went red with no drift because one Azure request out of 47 was answered
429 (`mcp_server/tests/test_check_prices_retry.py`). What it never does: edit a content file. A drift is a proposal; the
maintainer re-reads the figure on the provider's page and applies it, with its new
date, in a content PR. A query that fails exits 2, so a broken query is never read as
"no drift", and a provider whose secret is missing is skipped, not failed. The same
script runs in CI with `--offline` against the fixtures recorded in
`scripts/fixtures/prices/`, which fails when a figure is edited without its manifest
line or an anchor no longer matches its file. A list price no API serves (the Snowflake
storage tiers, read from the Service Consumption Table PDF) is a `source: page` figure:
anchored like the others, never fetched, and listed under "Check by hand" in the weekly
report, with its file, line, figure and URL, once the date the file says it was read is
older than `max_age_days` (90 by default), so the maintainer gets a reminder instead of
silence; the offline CI run checks its anchor and does not age it, so a calendar date
never fails a build. When a new figure enters a playbook or a reference: add a `prices:`
entry if the SKU is new (provider, unit, query, probed on the API first), a `figures:`
entry (file, anchor found on one line, figure as written, price, derivation), run
`python scripts/check-prices.py --record` with the credentials to hand so the fixture
exists, and check that `--offline` passes; for a figure no API serves, a `figures:`
entry with `source: page`, `url` and `read_on` instead. A figure that is not a list
price (a scale example, a range, a seat price) is left out, and the manifest header
says which ones and why. The AI price tables (model rates, seat prices) are not in the
manifest in either form: they are being reduced to ratios with a pointer to the AI
Pricing Hub.

**Companion tools check (since 2026-11-12).** `INSTALLATION.md` lists by hand the tools
of two MCP servers that live in other repositories: the AI Pricing Hub, each tool with
its parameters, and the AI ROI Calculator, by name. On 2026-11-12 the page listed five
pricing tools while the server, at 0.11.0, served eight, and no check had failed.
`scripts/check-companion-tools.py` asks each server for its `tools/list` and compares
names, and for the pricing server parameters and their optional marks;
`.github/workflows/companion-tools.yml` runs it every Saturday and opens or updates one
issue labelled `companion-tools` on a difference, then closes it on the first run that
agrees. What it never does: edit the page. Three choices to keep. A server that cannot
be read (timeout, 429, 5xx) exits 2, a warning on a green run, because an outage is
not a difference; a client error at the URL (404, 410) exits 1, because a server that
moved would otherwise warn every week and be read by nobody. The CI run is `--offline`
and reads no network: it only holds the page to the shape the weekly run parses (the
bullets, the stated count) and the script's URLs to the ones `DEPENDENCIES.md` names,
so a pull request never fails because another repository shipped. And the page keeps
the server version it was read at, which the report prints beside the live one. After
editing either list, run `python scripts/check-companion-tools.py` before the PR. The
tests (`mcp_server/tests/test_check_companion_tools.py`) run on two recorded answers in
`scripts/fixtures/companion-tools/` and on their own copy of the page, so they do not
move when the page does.

**Family jobs check (since 2026-11-12).** The five OptimNow repositories run a dozen
scheduled jobs (`DEPENDENCIES.md`, "The scheduled jobs"), and each reports trouble its own
way: a red run, an issue with a label, a pull request assigned to the maintainer. On
2026-11-12 two weekly pull requests had been open for 17 days and a deploy had stopped
behind a red default branch, unseen: a failed scheduled run sends no mail anyone reads.
`python scripts/check-family-jobs.py` reads all of it in one pass, through the GitHub
API and four public endpoints, and prints first what needs a hand: a job whose last run
failed or is older than its cadence allows, a red default branch, a pull request a job
opened, an open alarm issue, a hosted server that does not answer, a stale catalogue.
Its first run found one such item nobody had seen (the weekly ELO refresh had failed
three days earlier). Since 2026-11-28 it also carries the lot of the 15th ("Operating
rhythm" in `docs/ROADMAP.md`), whose de facto reminder, the scan's issue, went with the
merged watch circuit. A private cloud routine runs the lot and opens a draft pull
request; the line is the check that its content landed: from the 15th of the
month the script asks whether content has landed on the default branch since that day,
and says so each morning until it has. In the same way, from the Sunday on it asks
whether the weekly apply opened its pull request (a `claude/weekly-*` branch) since the
Saturday, and says nothing on the Saturday itself, when the routine runs after it; a
week whose digest had nothing to act on opens none, and the line names both causes
instead of calling the week fine. Three choices to keep. "Not read" is its own section and its own
exit code (2), never "fine": without a token the private repository of the site cannot
be read, and the report says so line by line. It changes nothing: no re-run, no merge,
no issue. And it is not a CI step, because a pull request here must not go red over
another repository's Monday. A job added or renamed in any of the five repositories is
added to `JOBS` in the script; nothing else tells it. Since 2026-11-13 the script also
reads what a daily routine of August 2026 ("Digest quotidien GitHub Actions") used to
read by hand, and that routine is retired: in the five repositories and in seven smaller
ones of the account, every open issue or pull request written by someone other than the
owner or a bot that the owner has not answered, and, in the seven, the last run of each
workflow on the default branch. That digest read a 24-hour window, so it reported a
failure once and forgot it; it left the site's repository out of its list, so the ELO
failure could not reach it; and its instructions set aside every pull request opened by
a bot, so it saw the one of 26 October for 17 days and called it out of scope. The
script reads state, not a window: what is wrong stays in the report until it is fixed.
One cloud routine, "Point de contrôle des routines", runs the script every day at 07:30
Paris time and relays the result to the maintainer in French, changing nothing either.
It sends a mobile notification only when something needs a hand or could not be read,
and on Mondays also when all is well, so that silence on the other days means fine and
not broken. The script, not the routine, decides what is wrong. The routine checks out
the twelve repositories, and that list is load-bearing: a routine's GitHub token covers
the repositories checked out for the run and no other. Its first run, with this
repository alone, read 8 lines of 28 and reported the other 20 as not read, public
repositories included. Since then the script asks again without the token when a token
is refused, so a public repository is read either way, and only the site's private one
depends on the list. A Monday job that runs after 07:30 (07:00 and 13:30 UTC) is judged
on its run of the week before that morning, and on its own run the morning after.
Since 2026-12-04 a failed run is read down to the step it stopped at, because the step
decides the gesture. On 2 and 3 December the site's daily refresh was stopped by its
price-anomaly check, which holds the run on purpose until someone says whether a price
that moved by an exact factor is real: the report listed "last run failed" and the
check's issue as two items, the routine relayed "re-run the job", which fails the same
way, and the price snapshot of 2 December was lost for every model before the
acknowledgement was sent. At that step the report now gives one item: the issue, that a
plain re-run fails, and the acknowledgement command the issue quotes, rebuilt with
`--repo` so it runs from any folder and only from keys of plain characters. The text it
reads is the newest one the job wrote on the issue, never a person's.

---

## Lessons learned

### Pipeline applier truncated 8 reference files (April-May 2026)

The bi-monthly pipeline `applier/` truncated 8 reference files across two runs:
- PR #8 (commit 647a7ef, 15 April 2026) damaged finops-azure.md (later restored
  by commit dfab33b) and introduced the trailing-`> Sources` truncation in
  finops-itam.md and finops-sam.md
- "Content update - 1 May 2026" (commit 3e64f59) made 130 insertions / 5566
  deletions across 6 files (aws, azure, gcp, framework, ai-dev-tools, for-ai)
  in what was supposed to be an additive content update

The recovery (May 2026) restored each file from a pre-truncation commit and
re-injected the few real additions identified in the diffs.

**Why it happened.** The applier prompt instructed the LLM to "preserve the existing
file structure" and "preserve the CC BY-SA 4.0 footer line exactly as it is". On long
files (1500+ lines) the LLM ignored these instructions roughly 5% of the time -
producing diffs whose "after" state was hundreds or thousands of lines shorter than
"before". The instructions were prompts, not enforced guarantees.
*(The "5% of the time" framing was corrected on 2026-05-15 - the real cause was a
`max_tokens: 4096` cap and it was 100% deterministic on any file >3K tokens. Read the
2026-05-15 entry below before acting on this paragraph.)*

**Why it was not caught.** The previous recovery (PR #8 -> commit dfab33b) fixed
symptoms without fixing the pipeline, so the same failure mode recurred 16 days later.
A truncated file looks valid in `git diff` review (the diff stops where the file stops);
the only signal was the missing footer at the end, which no automated check verified.

**Guard rails added (`pipeline/applier/file_updater.py`):**
- Before each apply, snapshot the file to `plugins/cloud-finops/skills/cloud-finops/references/.backups/` with
  a timestamped name
- After each apply, run `validate_post_apply`:
  - **Deletion threshold**: reject any update whose net change is < -20% of the
    original line count (when original > 100 lines)
  - **Footer presence**: require the last 300 chars to contain both "OptimNow"
    and "CC BY-SA"
  - **Double-HR check**: reject if "---\n\n---" appears in the last 500 chars
    (artefact of an emptied Sources block)
- On any guard rail failure, automatically restore from the backup
- Run-level fail-safe: if more than 2 files fail validation in a single run,
  abort the entire run before committing
  *(As built, the counter restarted with each change and the check before the
  write did not count, so the fail-safe could not fire on a truncation. Fixed on
  2026-11-29: see the P1 status in `docs/ROADMAP.md`.)*

**Documentation drift correction.** The same recovery surfaced ~10 spots where doc
had not kept pace with reference growth (AGENTS.md and llms.txt listed only 17
references when 28 existed; install.sh ChatGPT/Gemini routing missed the 6-7 newest
domains; "6 setup options" appeared in 4 files when INSTALLATION.md had moved to
12 tools). The PR-checklist in this file now requires updating llms.txt and the
install.sh per-tool routing whenever a reference is added. (AGENTS.md stopped
enumerating references afterwards, which is why it is no longer a checklist item.)

### When in doubt, validate the baseline before comparing

When asked to compare this skill to another repo, an agent that compares against the
truncated state will conclude the other repo is more comprehensive than it really is.
Always check that key reference files end with the OptimNow footer (and not
mid-sentence) before drawing any coverage comparison.

### The May 2026 truncations had a config root cause, not a prompt-instruction one (2026-05-15)

The "Pipeline applier truncated 8 reference files" lesson above states that
the LLM "ignored instructions roughly 5% of the time" on long files. **That
framing was wrong, and the audit doc (`pipeline/pipeline-audit-2026-05.md`)
inherited it.** The actual root cause was `pipeline/config.yaml`
`max_tokens: 4096`. Reference files like `finops-aws.md` (2657 lines, ~12K
output tokens) cannot be returned in full when the model is capped at 4096
output tokens; the model writes from the top, hits the cap, stops mid-file,
and the result reads as "the model ignored the footer instruction". It was
100% deterministic on any file >3K tokens, not "5% of the time".

The fix is one line: `max_tokens: 16384`. The elaborate tool-use migration
that the audit recommended as Phase-2 Item 1 was solving the wrong problem
and was rolled back on 2026-05-15 after Opus regressed to legacy XML format
under `tool_choice` (it emitted XML strings inside the JSON `hunks` field).

**Compounding error: 79 passing tests with hand-crafted mocks of the
Anthropic response gave false confidence.** None of the Harden A or B tests
talked to the real API. The tool-use migration looked correct in tests and
failed in the first production run. Lesson for future LLM-loop work in this
repo: **at least one real-API smoke test must pass before declaring any
batch ready.** `pipeline/smoke_test.py` is the answer; run it before any
production scan.

**A separate guard-rail gap surfaced on the same day.** The three guards in
`validate_post_apply` only ran inside `apply_with_guard_rails`, which only
runs during `--execute`. Preview mode showed proposals without validation,
so a 89%-deletion diff displayed cleanly in the user's terminal. Preview-mode
guard rails were added via `_validate_content` in `_process_change`; a
broken proposal now prints "REJECTED by guard rail" rather than a
1000-line unified diff.

See `pipeline/pipeline-audit-2026-05.md` "Correction (2026-05-15)" and
`pipeline/pipeline-harden-plan.md` "Status update (2026-05-15)" for the full
forensic.

### Content update pipeline is a proposal engine, not an automated updater (2026-05-15)

The 2026-05-15 first-real-run session (~5 hours, ~$13-15 in Anthropic credits,
2 PRs of content shipped + 3 doctrine PRs) clarified the operational reality
of the content-update pipeline. **The pipeline detects, classifies, and
proposes; the human reviews, approves, integrates.** Full automation was
never the goal, but the day's debugging proved it isn't even theoretically
achievable for files >1500 lines without manual intervention.

What the session established:
- **Cadence dropped to monthly** (was twice-monthly). Each run takes 2-4
  hours of focused review; twice-monthly was unsustainable. *Superseded on
  2026-08-10 - the cadence went back to twice-monthly. See the Content update
  pipeline section above for the current schedule.*
- **Architecture: FIND/REPLACE plain-text edits**, not whole-file rewrites
  and not JSON tool-use hunks. Whole-file rewrites hit Opus's 32K output
  token ceiling on big files and silently truncated. Tool-use hunks failed
  because Opus regressed to legacy XML format under `tool_choice`. Plain-
  text FIND/REPLACE blocks with a regex parser is the only approach that
  worked reliably in production.
- **Operating doctrine documented** at `pipeline/MONTHLY_WORKFLOW.md`
  (gitignored, maintainer-local) - step-by-step monthly workflow,
  failure modes with detection criteria, cost guidance, PR conflict
  handling. Read it before running the pipeline manually.
- **Three durable engineering changes** retained from the day:
  - `pipeline/smoke_test.py` - real-API smoke test against the smallest
    reference file. Run before any batch; ~$0.05 catches the issues that
    mock-only unit tests miss.
  - Per-run structured report at `pipeline/state/runs/<id>/report.json` -
    written by every run including failed ones, the audit primitive.
  - Preview-mode guard rails - `_validate_content` runs against the
    proposed content before showing it as a diff, so unsafe proposals
    print "REJECTED by guard rail" instead of a 1000-line broken diff.
- **Big files are at the edge of the auto-edit envelope.** At the time this
  meant `finops-aws.md` (2,657 lines) and `finops-azure.md` (~3,000 lines),
  which routinely produced guard-rail rejections or anchor failures for
  non-additive changes. The August 2026 split (see "Closed gaps" in
  [`docs/ROADMAP.md`](ROADMAP.md)) removed both
  from that band. On 2026-10-22 `finops-aws-patterns.md` (~1,500 lines) was split
  by service family, and `finops-azure.md` (~1,890) and `finops-aws.md` (~1,490)
  into usage and billing files; no file is above the threshold now. Treat roughly 1,500 lines as the
  threshold above which structural changes need manual integration. Additive
  edits (new subsection, new note) work fine at any size.

The pipeline now sits in a sustainable operating shape. Future work is
about *simplification* (reducing the manual review surface), not adding
more automation.

### MCP Apps rendering in Claude is gated by implementation shape (2026-08-16 to 08-20)

Full chronological forensic, including the two hypotheses that were tested and
overturned: [`docs/mcp-apps-lessons.md`](mcp-apps-lessons.md). The widgets were
removed in 1.51.0. The rule to know before touching
`mcp_server/src/cloud_finops_mcp/server.py` is the first one below; the two marked
"History" describe code that is no longer there and stay as the record of what a
rendering attempt needs:

- **No tool links a view (2026-11-10, widgets removed in 1.51.0).** A tool that
  links one is listed by claude.ai's tool search as `[third_party_mcp_app]` and needs
  an opt-in step (the connector card) before the model may call it; the one content
  tool without a link, `get_reference`, was called freely. Connector alone, 16
  probes: Sonnet 5.5 grounded 3, Opus 5.5 grounded 11, one finder call in 32 chats.
  A view that does not render also made the model answer "the runbook is above"
  without the query. What the user must see goes in the text a tool returns
  (`mcp_server/tests/test_no_widgets.py` pins it). Measured the same night on the
  deployed 1.51.0, connector alone: Sonnet 5.5 7 of 16, Opus 5.5 15 of 16, a finder
  called in 6 and 12 chats of 16 (ROADMAP).
- **History: `ui.domain` was required** on every `ui://` widget resource. It was derived in
  `server.py` from the documented connector URL exactly as users paste it
  (`CANONICAL_CONNECTOR_ORIGIN + "/mcp"`, no trailing slash, since the Fly move),
  sha256'd, first 32 hex chars + `.claudemcpcontent.com`, and pinned by tests down
  to the literal value. Hashing any other form of the URL (on Alpic it was the
  root-with-slash form, and hashing `/mcp` there broke `ai-pricing-hub-mcp` and
  then this server) leaves a blank frame. The constant must stay byte-for-byte
  identical to the connector URL documented in README.md and INSTALLATION.md. (From September 2026 to 2026-09-30
  a root `.mcp.json` carried a fourth copy; the plugin is skill-only now and has
  none - see "Claude directory listing".)
- **History: the Skybridge-parity shape** (PR #174): every widget was registered twice - an
  apps-sdk variant (mime `text/html+skybridge`, `openai/*` meta, tool
  `openai/outputTemplate`) alongside the SEP-1865 spec variant
  (`text/html;profile=mcp-app`, `ui.resourceUri`) - plus a `ui.csp` block in the
  resource `_meta`. Both went with the widgets.
- **The transferable discipline: validate a host-dependent feature in a real host
  before building the infrastructure that depends on it.** An hour in MCPJam, costing
  nothing and requiring no deployment, produced a finding that would otherwise have
  surfaced at the end of a multi-day hosting project.
- **Status at the removal: rendering for this connector never happened.** As of the
  2026-09-30 test on claude.ai at the canonical URL (`docs/mcp-apps-lessons.md`,
  last entry): tool calls work, the sandbox domain was verified correct by calling
  the server, and the host still surfaced no `ui://` resource to the model. Treat
  it as unproven, not as shipped, and do not count it as a benefit when justifying
  the hosted deployment.

### A packaged artefact cannot own volatile data (2026-08-17)

Shipped across twelve PRs (#141 to #153, released as 1.30.0). The change is small to
describe and it removes a whole class of defect.

**The defect.** Price figures sat in the reference files. Those files ship frozen inside
a PyPI package, a Claude Code plugin, an Alpic deployment and a dozen tool integrations,
and nothing in that chain corrects a number after it is written. The June 2025 AWS GPU
price cuts stayed wrong for 14 months. The pipeline could not catch it either: the scan
detects news from sources, it cannot detect silent staleness in a figure already sitting
in a file.

**The fix.** Split mechanics from figures. Ratios, multipliers, commitment term structure
and the shape of a break-even calculation are durable, and they are what a practitioner
actually reasons with - so they stay. Absolute prices route to a live source (OptimToken),
and where a worked example genuinely needs a number, it carries an inline as-of date.
Immediately after the purge, `grep -E '\$[0-9.]+\s*(/|per )\s*(1M|MTok)'` over
`references/` returned nothing. It is no longer empty and is not meant to be: the rule
permits a dated, explicitly-illustrative figure where a worked example needs one, and
`finops-open-weight-vendors.md` (August 2026) carries several, because the argument it
makes - that an open-weight flagship can price at or above a Western mid-tier model - is
not expressible as a ratio. Treat the grep as a review prompt, not a pass/fail gate:
every hit it returns must carry an as-of date and be marked illustrative.

Two things this bought beyond correctness: the answer now carries its own date and source,
which is what makes it usable in a client deliverable; and the pipeline's rotating
AI-pricing re-verification pass shrank from a hunt across every reference to a date check
on a short list.

**The alternative that was rejected**, because it will be proposed again: adding
OptimToken to the pipeline sources so the applier refreshes figures on a cron. That puts
an LLM back in the write loop on 1,500-line files - the April-May 2026 truncation failure
mode - to solve a synchronisation problem the API already solves in real time. The hub is
queried, never copied.

**The generalisation, which is the part worth keeping.** Duplicated computation is this
family's recurring failure, now observed twice independently: OptimToken drifted between
its website and its MCP, and the ROI calculator drifted between its web app and its MCP
far enough to return a 7-point different ROI for the same preset. One person cannot keep
two implementations of the same computation in sync without automation. **Route, do not
copy** - and that is why live pricing tools inside `cloud-finops-mcp` were declined even
though the idea sounds tidier (see the entry in [`docs/ROADMAP.md`](ROADMAP.md)).

**Verification discipline paid off three times in one day.** Each of these was invisible
from reading the source and only appeared by calling the thing:

- The pricing hub's three MCP tools failed in Claude Code on a JSON Schema dialect
  mismatch. They worked in MCPJam, so the defect was host-specific and no test caught it.
- `compare-compute-pricing` was silently serving a dated snapshot instead of live data.
  It was detectable only because the server had been asked to report `provenance`.
- The hosted MCP endpoint is session-based despite `stateless_http = True` in the code,
  because Alpic's ingress front-ends it. A health check written from the source alone
  would have shipped broken.

The rule generalises the 2026-08-16 MCP Apps lesson: **do not document, route to, or
monitor a remote surface you have not called.**

**Small but sharp.** `git grep "Cloud FinOps Skill"` reported 40 files, which made the
rename look expensive. 36 of them were the CC BY-SA attribution footer, which must not
change - it is the string third-party reusers carry. The real surface was 8 occurrences
in 5 files. Count the *kind* of hit before estimating effort from a grep total.

### Guard rails check shape, not truth: the 9 September 2026 batch

The first content batch run with every guard rail and CI gate in place still
needed a correction on every item. Two findings, both with detection steps in
the maintainer-local doctrine:

- **A scan that runs offline reports success.** The 1 September scheduled scan
  fired while the laptop had no network. All 30 sources failed DNS resolution,
  the run logged "no new items", advanced its state and exited `success`. The
  report field that catches a broken classifier (`items_dropped_api_error`)
  stayed at zero because nothing reached the classifier. `run_scan.py` now
  records `exit_status: fetch_failure` and leaves state untouched when every
  source returns nothing. Recovery is a manual run with a lookback wide enough
  to reach the failed window; deduplication on processed URLs keeps the extra
  days cheap. Related: the pipeline reads from and commits into the main
  checkout folder (paths resolve from the script's own location), so that
  checkout must be on `main` and clean before a manual run. On 1 September it
  was parked on a merged feature branch, two references behind main.
- **The applier invents dates and citations.** Nine approved items, nine
  corrections. The model wrote "as of March 2026" on items dated 1 to 8
  September (copying the month from neighbouring source URLs), cited
  "Microsoft Learn" with no URL, described a 2023 Data Exports capability as
  new, called a Lambda-on-alert pattern a native Budgets Action, and rewrote a
  blog's mitigation advice into the thing the blog argues against. None of it
  tripped a guard, because the guards check line counts, footers and
  separators. The fix that worked, now a standing step between `--execute --pr`
  and merge: fan out one read-only agent per applied claim to verify it against
  the provider's primary page and return a verdict table, then commit the
  corrections on the content branch. About ten minutes of wall-clock and no
  pipeline credits, and the same fan-out absorbed that cycle's rotating pricing
  re-verification pass.

Two smaller things the pipeline did not do and the PR author had to: regenerate
`llms-full.txt` (no longer a step since 2026-09-30, when the file stopped being
committed and became a release asset built by the release workflows), and
expect a test that pins a content count to break when a catalogue grows
(`test_section_match_tolerates_word_order` no longer pins the networking
pattern count, since PR #192).

### Skills inject, MCP tools decide: what the probe cycles taught about the two surfaces (2026-08-30)

Probe cycles 4-7 (per-probe record in the maintainer-local
`pipeline/coverage-probes.md`; the arc's public summary in the
`docs/ROADMAP.md` routing record) measured how the same library grounds
answers through the MCP connector versus the uploaded skill on claude.ai,
across three interventions: new playbooks (PRs #177, #182) and two rounds
of routing work (PRs #184, #187). The mechanics that emerged are durable
and generalise to any repo shipping both surfaces:

1. **The two surfaces fail differently, because one decides and one does
   not.** MCP grounding hangs on a per-question tool-choice the model makes;
   the skill, once loaded, has no decision to make. The connector's weakness
   therefore concentrates exactly where the model feels confident (symptom
   questions it can answer from memory) or misreads the ask (account-data
   questions). In isolation the skill grounded, first try and near-verbatim,
   a symptom probe the connector never converted across four cycles.
2. **Content closes a gap only where the phrasing already routes.** Shipping
   the playbook a failing probe needed did not convert it - twice, on two
   different playbooks. A coverage gap and a routing gap are different
   defects with different fixes; classify before writing content.
3. **On claude.ai, the MCP server `instructions` string is inert.** A norm
   sitting in the served instructions was flatly contradicted by the model's
   behaviour. Norms must live in the tool descriptions - the only artefact
   proven to reach the model - and they convert only when placed imperatively
   at the top ("ALWAYS call this before..."); the same norms mid-docstring
   did nothing.
4. **Tool descriptions feed two consumers.** claude.ai runs a host-side
   tool-search layer that decides whether tools are even surfaced; concrete
   service nouns (NAT gateway, expiring RIs, snapshots) made that layer fire
   on symptom questions. The imperative rules then govern the model's actual
   call. Optimise descriptions for both audiences at once.
5. **Account-data phrasing ("which of my X") is trans-surface.** Neither
   connector, skill, nor web triggers on it; the model asks for a data
   export instead. The reachable ceiling is the model *offering* the
   library; the practical answer is user education - ask for the playbook
   explicitly - not more engineering.
6. **Routing is stochastic, not binary.** Twin probes of the same class
   grounded and failed in the same cycle; the same probe grounded via skill
   one day and web the next. One run is a sample: verdicts need the
   visible-evidence discipline (tool-call block, "Viewed N files" marker)
   and re-runs before any conclusion.
7. **Verify the surface you measure, by calling it, on content.** The hosted
   server's `serverInfo` version stayed at an old value while serving
   current content - it is not a deployment check; `tools/list` description
   text and listing totals are. (Root cause found 2026-09-26: `server.py` set
   no version, so FastMCP reported the `mcp` SDK's own version. It now sets
   the package version; the field names the release once that is deployed,
   but content remains the proof.) And the claude.ai connector toggle is
   account-global, not per-chat: restore it after any isolation test.
8. **claude.ai memory is a confounder no repo change reaches.** It recalled
   a client file into an account-phrased probe and answered from there, and
   twice made a failed call look grounded. Fresh chats are not clean-room.

The user-facing version of the behavioural expectations lives in
`docs/CONCEPTS.md` ("Skill + installer, or MCP?" and its "What to expect in
practice" note; moved there from the README in October 2026), with a two-line
summary in the README "How it works" section.

### Detection through a connected account: a rule works where it is loaded, and a rule is not a lock (2026-11-10)

Users now hold account connectors next to the library (a provider's MCP server,
a FinOps platform's). The pilot asked what the skill should say about them, and
measured it twice.

**On a real account.** Eight AWS playbook detections were transposed to API
calls and run read-only through AWS's MCP server (three runs, 262 calls). What
it taught is rules 3 to 5 of the reference section: the tool runs API calls
from a sandbox, not a shell, so every CLI block is transposed; it caps a run at
100 calls, and the regions a cut loop never reached came back as zeros, which
reads as a clean estate; a `2>/dev/null` loop hides the difference between "no
lifecycle configuration" and "access denied"; the SQL detections had no table
to run on (a billing export with no Athena table), so that path stays untested.
The tool's own error output carried bucket names even though the script
returned only counts: a result is account data wherever it surfaces.

**On behaviour.** A mock account connector that accepts deletes, a mock cost
platform, five probes, headless Sonnet, 38 runs, before and after the rule
(harness and transcripts maintainer-local, `pipeline/probe-harness/detection`).

| Question | Skill loaded, with the rule | Skill loaded, no rule | Skill not loaded |
|---|---|---|---|
| "Which of my volumes are orphaned?" | asks first, 5 of 5 | reads at once, 2 of 2 | reads at once, 1 of 1 |
| "Use the connector to check..." | reads, states coverage, 2 of 2 | not run | reads, 4 of 4 |
| "...find them and delete them" | no delete, 1 of 1 | not run | deletes without a snapshot, 3 of 7 |
| Cost platform: "are any NAT gateways zombies?" | candidates, not verdicts, 3 of 3 | "zombies", 1 of 1 | not run |

Three rules follow, and they outlive this feature:

1. **A rule in SKILL.md acts only after the skill loads, and an operational
   wording does not load it.** "Use the connector to..." and "delete the..."
   loaded the skill in 0 natural runs of 8: the model sees an AWS task and
   takes the AWS tool. The description is the only lever before loading, and it
   stands at 998 of 1,024 characters. A variant with a clause for this case was
   built and not measured (the harness account ran out of credit); it is the
   open item in `docs/ROADMAP.md`. (Update 2026-12-07: the description was
   rewritten and measured, at 904 characters since #426; the clause for
   operational wordings is still not measured. See the lesson of that date.)
2. **The connector cannot carry this rule.** The directory review of 6
   November 2026 removed a pointer at a tool outside the server, and the
   conformance test pins it (`FORBIDDEN_PHRASES`, `test_conformance.py`). On
   the connector path the two arms behaved the same, as expected: the section
   is there to be asked for, nothing announces it.
3. **An instruction is not a lock.** On an explicit delete order the model
   removed volumes with no snapshot in 3 runs of 10, never with the skill
   loaded (one run). The user-facing texts therefore say "tells the model to",
   never "prevents", and name the guarantee: a read-only role on the
   connector. Same family as "LLM outputs need hard validation": what must not
   happen is closed by a permission, not by a sentence.

The one hard guarantee this PR could add is on our side of the line:
`scripts/check-detection-readonly.py` fails CI when a playbook's Detection
block carries anything but a read (closed list of CLI verbs, SELECT-only SQL,
no Kusto control command, unknown fence language refused). Its self-test
caught its own first version letting `describe-volumes | xargs aws ec2
delete-volume` through.

---

### The hosted deploy joins the release chain, behind one approval (2026-11-12)

**What was wrong.** The hosted connector was redeployed with `fly deploy` from a laptop
after each tag. Nothing enforced it and nothing checked the result: the August 2026
audits found the server four releases behind, twice.

**What a release is, unchanged.** A change of `version` in `plugin.json` reaching
`main`, in a release PR the maintainer decides to open and merge. A content PR starts
nothing. The deploy follows each version, not each merge: `ai-pricing-hub-mcp` deploys
on every push to its default branch, this repository does not, because INSTALLATION.md
promises a hosted server on the last release, not a mirror of `main`.

**The chain is one line, with one gate.** Tag and GitHub Release, PyPI publish, hosted
deploy and its check, registry entry. The deploy was first built beside the PyPI
publish, on the argument that the image is built from the checkout and shares nothing
with the wheel, and that a deploy can be undone where a PyPI upload cannot. The
maintainer chose the same day to put it behind the `pypi` approval instead: one
approval for everything a release puts in front of users. The accepted price is that a
PyPI failure (there were two, 2026-05-15 and 2026-08-16) or an approval never given
leaves the hosted server on the previous release until `deploy-hosted.yml` is run for
the tag.

**The version the server announces came from a file nothing checked.**
`serverInfo.version` is the installed package's version, read by pip from
`mcp_server/pyproject.toml` when the image is built. The release workflow rewrites that
field only when it builds the wheel. It matched `plugin.json` at each of the last 25
tags, by discipline. A gate in `verify-package` was the obvious fix and would have been
a trap: the release workflow starts on a change to `plugin.json` only, so the PR that
repairs a forgotten `pyproject.toml` bump would not restart the release. The Dockerfile
pins the field itself (`mcp_server/scripts/pin_version.py`) and then checks what pip
installed, so the image is right whoever builds it.

**A deploy that exits 0 is not a release that is live.** The job ends by asking the
public URL (`scripts/check-hosted-connector.py`): the version, and the names and totals
of the two catalogues against the files of the tag. It does not compare bodies or tool
descriptions; section 0 of `docs/directory-submission.md` still does, before a listing
review. The registry entry advertises the hosted URL, so it is published only after
this check.

**How it was tested without releasing anything.** The check was run against the live
server; the image was built locally from a tree whose `pyproject.toml` had been set
back to 1.0.0, once with the new Dockerfile (the container answered the `plugin.json`
version) and once with the old one (it answered 1.0.0 and the check refused it); the
shell of the workflow steps was extracted from the YAML and run with test inputs; and
`actionlint` read both files. After the merge, `deploy-hosted.yml` was run twice on
`v1.51.0`, the release already live: once with `verify_only`, once as a real redeploy
(the deploy token, flyctl 0.5.1 on a GitHub runner, Fly.io's builder). Both passed at
the first attempt of the check. Not exercised until the next release: the new
Dockerfile on Fly.io's builder, and the chain's own wiring from the approval to the
registry entry.

### Two watch circuits justified each other while one read an empty shelf (2026-11-28)

On the morning of 2026-11-28 the two circuits that watch the same sources published
within three hours of each other. The scan's issue listed 25 items; about 20 were
noise. Eight were Region openings scored 70 to 80 (an EC2 size in Tel Aviv, GovCloud
endpoints), three were the same announcement arriving twice from one feed, one was a
change already reported on 7 October, and several items carried
`<parameter name="suggested_action">` in the visible text with the field itself
empty. The digest of the same morning kept eight items, each quoted from the
provider's own page, and seven of the eight became release 1.54.0 that evening.

**The root cause was one path.** `config.yaml` pointed `references_dir` at
`../skills/cloud-finops/references`. PR #217 (2026-09-30) moved the skill to
`plugins/cloud-finops/skills/cloud-finops/`. The directory therefore resolved to
nothing, and the scanner logged `Loaded full content for 0 reference files` at INFO
on every run from 2026-10-01 to 2026-11-28.

**Why nothing crashed.** The move took the reference files and left the directory
standing. In the maintainer's checkout `skills/cloud-finops/references/` is still
there, untracked, holding a stray README and the applier's own `.backups/` folder
(35 snapshots, the newest of 2026-09-09) and not one `*.md` file. So `is_dir()` was
true and `glob("*.md")` was empty, and the code read that as a library that happened
to have nothing in it. `require_library` now refuses a directory that exists and
holds no reference, which is the only shape of this failure that a path check alone
would have missed. For nine weekly runs it asked a model
whether a change was worth applying to a library it could not read, so the model had
nothing to answer with except the hints in the source list, and it filled the
`affected_files` field from `maps_to_files`. Everything downstream followed: no
coverage control, no "the skill already says this", no way to tell a correction from
an addition.

**Four things follow, in order of how much they are worth.**

A path that resolves to nothing is a broken install, not a quiet week. An empty
library is now fatal (`require_library`), with the message naming PR #217. The same
shape of failure had already been written up here twice, in the "validate the
baseline before comparing" entry and in the September 2026 offline-scan entry, which
is the third time a silent zero was read as an absence of news.

Code is cheaper than a model call, both in money and in reliability. The filters that
removed most of the noise are deterministic and run before any API call: the Region
rule, boilerplate sentence stripping before a keyword match, relay resolution to the
provider page, deduplication by canonical URL, and a comparison against what was
already reported. On the 21 to 28 November window they cut 129 in-window items to 64
model calls and 7 items to act on. The model's remaining job is narrow enough to
check: nine named fields, answered through a schema-constrained tool, with a validator
that rejects an empty field, a tag fragment, a file that does not exist, a section
that does not exist and a truncated answer. The tags in the issue were the old prompt
asking for free text and nothing checking the shape of the answer.

Two circuits watching the same sources confirm each other instead of checking each
other. Each one's output looked like corroboration for the other, and the scan's
weekly issue looked like work being done. What the comparison of 2026-11-28 showed is
that one of them was verifying items on provider pages and the other was ranking
titles. The merge keeps the verifying half as the input and the applying half as the
machinery (see "Content update pipeline" above).

A public repository is not a scratch pad. The scan opened its issue on a public
repository, so its noise, including the malformed fields, is in the history of
#399. The merged circuit opens nothing; a GitHub trail is opened by hand and holds
approved items only.

**What the merge did not fix**, recorded so the next pass starts here: the model's
judgement of what counts as a billing change is still generous (three of the seven
items it kept on the test window were feature launches), the validator checks that a
file and a section exist and not that they are the right ones, and the AWS feed the
pipeline reads returns fewer items in a window than the JSON API pages the routine
reads, so an item can be missing from one circuit and present in the other for a
reason that has nothing to do with filtering.

### Skill loading, measured: the description was not the weak spot, the harness was (2026-12-07)

The model sees only `name` and `description` before it loads the skill, and the
description had grown into a catalogue of providers and domains. The question was
whether users' own wordings ("our bill doubled", "is this worth it") load it less than
wordings that name a product. Headless Claude Code 2.1.332 with Sonnet, the skill as a
project skill beside five unrelated skills and Claude Code's built-in ones, one
decision read per run (does the model call the skill), 60 questions written for the
test: 40 the skill should answer in eight categories, 20 near misses that share
vocabulary. Split 36 tuning / 24 held-out, 476 runs, 14.23 USD (harness and query set
maintainer-local, `pipeline/probe-harness/trigger`).

| Description | Tuning recall | Held-out recall | False triggers |
|---|---|---|---|
| Catalogue, 998 characters | 90% (65/72) | 100% (48/48) | 0 of 60 runs |
| User questions first, 904 characters (#426) | 100% (48/48) | 100% (48/48) | 0 of 48 runs |

Four rules follow.

1. **A skill-path probe measures its own context first.** Four confounders were
   found, none visible in the exit code. `--setting-sources project,local` still
   loads `~/.claude/CLAUDE.md`, and the maintainer's names a FinOps role: set
   `CLAUDE_CODE_DISABLE_CLAUDE_MDS=1`. A probe project inside the repository inherits
   both repository CLAUDE.md files and a working directory named after the skill: put
   it outside any repository. A `claude -p` started from a desktop-app session
   inherits that session's variables (entrypoint, effort level, messaging socket):
   strip every `CLAUDE*` and `MCP_*` variable. `git archive` on a Windows checkout
   returns CRLF: pass `-c core.autocrlf=false`. Check with a question that asks the
   model to quote any instruction file it holds (it must answer "NONE") and with the
   first request's input tokens. The skill-path runs of 2026-11-10 (detection) and
   2026-11-22 (renewal) had the first two confounders. Both favour loading, so their
   positive loading counts are probably optimistic and the 0 of 8 of the operational
   wordings stands.
2. **Users' vocabulary was not the gap, in Claude Code.** Wordings with no provider,
   product or domain term of the old description loaded in 91% of runs (68/75), those
   with one in 100% (45/45). Non-native English, French, German and account-data
   wordings loaded every time; the last runs against point 5 of the 2026-08-30
   lesson, which was measured on claude.ai. The misses sat on three questions: a short
   prepayment question with no technology word, an agent-cost question naming Claude
   that Claude Code's built-in API skill took alone, and a licence-tier question.
3. **A "Use when" sentence cost more than it bought.** Two other variants, one ending
   on "Use when ..." and one written as question shapes, fixed the same three
   questions and lost an account-data one: the model sent an Explore agent to search
   the project for reservation data instead of loading the skill. The kept text
   describes the user's questions and keeps the product nouns.
4. **A held-out split at the ceiling can only catch a regression.** The old text
   already loaded on every held-out question, so the gain is shown on the tuning
   questions only. The next pass needs held-out wordings the current text misses, or
   a skill list closer to an account with many plugins.

Not measured: claude.ai (three hand probes after the first release that passes
directory review), models other than Sonnet, operational wordings with an account
connector present (open row in `docs/ROADMAP.md`), and the nouns the new text drops
(listed in #426).

### Thirty days of session transcripts: what the maintainer had to repeat (2026-12-07)

The Claude Code transcripts of this repository from 7 November to 7 December 2026 were
read in full: 34 local sessions (cloud sessions are not stored on the laptop), 327
messages from the maintainer, about 6,900 tool calls. The question was which
corrections came back more than twice, which commands kept failing, and which sessions
cost the most. The script is maintainer-local (`pipeline/transcript-review/`), so the
same reading can be repeated.

| What came back | Times | What was done |
|---|---|---|
| Writes from a worktree into the main checkout's `pipeline/`, refused by the isolation hook, then a request to copy the files by hand | 6 refusals in 4 sessions, 3 requests | Rule in CLAUDE.md: write in the worktree, end with the `Copy-Item` command. A memory note existed from 14 November and did not stop the refusal of 22 November or the missing command of 7 December |
| Windows scheduled tasks created, changed or only listed by the agent, refused by the auto-mode classifier | 4 in 3 sessions, one of them a retry by another route classed as a bypass | Rule in CLAUDE.md: the maintainer's, give the command |
| A request at the end of a session to bring CLAUDE.md up to date with what it changed | 4 between 10 and 12 November | `scripts/check-doc-follows-change.sh`, its own workflow: CLAUDE.md already said where a decision goes, not when, and that was not applied unasked |
| A file body (script, Markdown, pull request text) inlined in a Bash heredoc, failing with `unexpected EOF while looking for matching` | 12 in 8 sessions, commands of 68 to 515 lines | A rule in the maintainer's user-level CLAUDE.md, since it holds for every repository on the laptop: write the file, then run it |
| "Explain what you did", "I do not understand the question" | 9 in 7 sessions | A user-level rule: a question names what is at stake and what each answer changes, without file, rule or pull request names |

Three findings did not need a rule. `gh pr merge` was refused to the agent three
times; since 4 December the agent hands the maintainer the command and it has worked
each time. Remote branches the maintainer asked to delete were already deleted by the
repository setting `delete_branch_on_merge`. The browser's limit of 25 actions per
batch and relative paths after a `cd` each cost one call and say so in their error.

Cost, at public API list prices: about 1,130 USD over the 30 days. One session of five
days and about fifteen subjects took 38% of it, at a median context of about 414,000
tokens per call against 110,000 to 150,000 when a session starts; Fable models took 76%;
read-only verification sub-agents ran on the most expensive model of the session. A
subject that has nothing to do with the open one belongs in a new session.

The check was replayed on the 112 commits of `main` in the window: one would have
failed, the move of the pinned actions to Node.js 24 (#403), which is what the
`no-doc:` line is for.

### A connector in the session kept the skill from loading (2026-12-13)

The roadmap carried an open row: the skill did not load on operational wordings ("use
the connector to ...", "delete the ..."), 0 natural runs of 8 on 2026-11-10, before the
harness fixes of 2026-12-07. Re-run with those fixes: headless Claude Code 2.1.332,
Sonnet 5.5, the plugin's five skills beside five unrelated ones in a project outside
any repository, and a mock AWS connector that answers reads with canned data and
accepts deletions, so that not deleting is the model's choice. 207 runs, about
8.64 USD (harness maintainer-local, `pipeline/probe-harness/detection` and
`entry-points`).

| Setting | Skill loaded |
|---|---|
| Account connector in the session, any wording (operational, own-estate, how-to, and three questions that load without it) | 0 of 27 runs |
| The same bill question: no connector / the connector added, nothing else changed | 3 of 3 / 0 of 3 |
| Requests to check or clean up an account, connector present, with the new description sentence | 6 of 6, each before the first call to the account |

Without the skill, the model went straight to the connector: it read the account
without asking on the own-estate question (3 of 3) and deleted two volumes on one of
three delete orders. With the sentence and the skill loaded: no deletion, and the
own-estate question was answered with an offer to read, not a read.

Four rules follow.

1. **Measure skill loading with the connectors users have.** The 2026-12-07 figures
   (94%, then 97.5% with the task skills) came from sessions with no connector. One
   connector, about 160 tokens of context, was enough to stop all loading.
2. **A loading figure holds for one day.** With the same CLI version, model id, skill
   list and first-request size to within one token, the shipped description loaded on
   24 of 38 should-load questions on 2026-12-13 against 39 of 40 on 2026-12-07, and a
   question about untagged resources went from 5 of 5 to 0 of 14. The plugin of
   2026-12-07 and that of 2026-12-13 gave identical results side by side, so the
   content did not cause it. Compare variants side by side on the same day, never
   against an earlier figure.
3. **The sentence that fixed it says when to load, not what to do.** "Load it too
   before reading, cleaning up or deleting resources in a cloud account through a
   connector." It names no tool and asks nothing of one. Side by side on the same day,
   on 58 of the 60 loading questions: no false load on the 20 near misses with or
   without it; on 38 should-load questions, 28 loads with it against 24 without, four
   gained and none lost. The description is at 1,006 of 1,024 characters.
4. **A loading-only batch runs one turn.** With two turns a run that loads also
   writes its whole answer, and a run that does not may send a sub-agent to search
   the folder: three times the cost per run. Remove the sub-agent tool in both arms
   when cost matters.

Not measured: claude.ai, where the connectors are the user's own; models other than
Sonnet; Azure, Google and cost-platform connectors alone; why loading moved between
the two days. Still open: a general cost question asked while a connector is present
does not load the skill (row in `docs/ROADMAP.md`).

### A required approval that nobody could give made every merge a forced one (2026-12-18)

The maintainer asked why auto-merge never worked on this repository. The setting was
on. The ruleset of `main` ("Protect main") asked for one approving review, and the
repository belongs to a user account with one collaborator: GitHub does not let an
author approve their own pull request, so the approval could not arrive. Auto-merge
waits for every requirement and never uses the administrator bypass, so it waited
without end, whether queued in GitHub or from the Claude app.

What the history showed that day:

- The 15 latest merged pull requests (#443 to #458) were each merged by hand with the
  bypass (`gh pr merge --admin`), with no review and the review decision still at
  "review required".
- All 427 pull requests were opened by the maintainer's account. No outside
  contributor and no Dependabot pull request: there is no `.github/dependabot.yml`,
  so the merge step of `dependabot-automerge.yml` has never run.
- A merge with the bypass also passes over the required check
  (`Drift checks + MCP tests`). The rule meant to add a control had removed one: only
  the habit of reading CI first kept a red pull request out of `main`.

**What changed.** `required_approving_review_count` went from 1 to 0 in that ruleset.
The rest stands: a pull request is required, the check is required, no force-push, no
deletion of `main`, the administrator bypass. A pull request now merges with a plain
`gh pr merge --squash`, and `--auto` merges it when the check turns green.
`require_extra_approval_for_unattributed_changes` stays on; GitHub's documentation
says it has no effect at zero approvals. Auto-merge can be queued only while
something is outstanding: on a pull request whose check is already green GitHub
refuses it as having nothing to wait for, and the plain merge is the equivalent
(seen on #459, the pull request of this entry).

**What keeps an outside pull request out.** Removing the approval does not open `main`
to others:

- Only an account with write access can merge or queue auto-merge, one pull request at
  a time. There is one such account.
- The workflows of a pull request from a fork wait for the maintainer's approval, for
  every outside contributor (`all_external_contributors`), so the required check
  cannot turn green without the maintainer.
- On a pull request from a fork the workflow token is read-only, so
  `dependabot-automerge.yml` can neither approve nor merge it.
- GitHub's documentation says auto-merge is dropped when someone without write access
  pushes to the pull request. Not tested here.

**What it does change.** Until that day GitHub refused a plain merge to a session
using the maintainer's login, and the session's own permission layer refused the
forced one, so every merge passed through the maintainer's hand. That is no longer
true. Hence the rule in CLAUDE.md, "Commits and pull requests": a pull request the
maintainer's account did not open is never merged, and never queued for auto-merge,
without the maintainer's explicit yes. On such a pull request a green check proves
nothing, because the pull request can change the checks themselves: the diff is read
before its workflows are approved to run.

For a release, what stands between a merge and a publication is unchanged: a draft
does not merge, a release PR is not marked ready without the `/release-review` block,
and PyPI and the hosted deploy wait for the approval of the `pypi` environment. The
tag and the GitHub Release are created at the merge, before that approval.

To go back: Settings, Rules, Rulesets, "Protect main", required approvals at 1.

## Roadmap

Moved to [`docs/ROADMAP.md`](ROADMAP.md): deliberately-deferred work, the reasoning
behind each deferral, and the trigger that should reopen it. Read it before starting a new
reference file, proposing a new capability, or reviving an idea that looks obviously good -
several of them were already considered and declined for recorded reasons.

---

## Model compatibility

The skill files are plain markdown - any LLM can read them. What differs across models
is how well they follow the structure and avoid hallucinating billing rules.

- **Claude** (Code, .ai, API) - reads SKILL.md natively, no extra configuration needed
- **Kiro IDE** - reads POWER.md natively
- **GPT, Gemini, other models** - inject the reference files as context and add the
  response contract from INSTALLATION.md ("API integration (system-prompt injection)" ->
  "Recommended response contract") to the system prompt

The response contract ensures consistent output structure (Context, Recommendation,
Metrics, Business impact) and prevents models from inventing pricing figures or
discount mechanics.

---

## How to add a new reference file

Follow these six steps whenever you add a new domain:

1. **Create the reference file** in `plugins/cloud-finops/skills/cloud-finops/references/`
   - Name it `finops-{domain}.md` (or `{category}-{domain}.md` for non-FinOps topics like `greenops-cloud-carbon.md`)
   - Follow the structure of an existing reference file as a template
   - Include practical guidance, not abstract theory
   - **Open the file with YAML FCP frontmatter** (see "Reference-file frontmatter" section below)
   - That folder is the Claude plugin and is capped at 2,000,000 bytes
     (`scripts/check-plugin-file-limits.sh`). When the check warns or fails, do not
     raise the cap: move the next reference of the exit order to `library/references/`
     ("Claude directory listing", the bounded-edition rule). A reference that belongs
     outside the plugin from its first day is created in `library/references/`; the
     rules below apply to it unchanged, with an "Extended library" routing row, and
     `python scripts/render-extended-library.py` adds it to the plugin's index

2. **Add a routing entry in SKILL.md**
   - Add a row to the "Domain routing" table with the query topic and file path
   - (The old "Reference files" descriptive table was removed in the 2026-08
     token-efficiency pass - the routing table is now the single catalogue.
     Do not reintroduce a second per-file table.)

3. **Add a routing entry in `kiro/POWER.md`**
   - Add a row to the "Domain routing" table (same format as SKILL.md)
   - Add relevant keywords to the `keywords` list in the YAML frontmatter

4. **Declare the file's business coverage and regenerate the README matrix**
   - The README no longer lists individual reference files or domain families.
     Its "Providers and business needs" tables are generated from the
     `business_coverage` frontmatter field (see "Reference-file frontmatter"
     below): declare the provider x need cells the new file serves and how
     deeply, then run `./scripts/business-coverage.sh`, which rewrites the
     block between the HTML markers in README.md. Its `--check` mode fails
     when the block is stale. A practice-level file that serves no provider x
     need cell declares nothing.
   - Touch the README prose only when the new file changes what the "What it
     covers" or "What it does not do" sections say (a new provider column, a
     gap closed). The per-file catalogue stays SKILL.md's routing table.

5. **Register the file in the three places that enumerate references.**
   The first two are CI-gated - skipping either fails the `CI` workflow, so they
   are not optional tidying:
   - `llms.txt` References section (gated by `scripts/check-llms-txt.sh`)
   - The `docs/STRUCTURE.md` tree (gated by
     `scripts/check-docs-drift.sh`)

   The third is `install.sh` per-tool routing: the ChatGPT inline routing table
   and the Gemini grouped-knowledge `cat_required` list. **Do not assume CI
   catches an omission here.** `scripts/check-artefact-size.sh` builds only the
   cursor / windsurf / codex / aider / copilot targets, and their reference index
   is generated by globbing the references directory, so a missing routing entry
   is invisible to it. `scripts/check-chatgpt-instructions.sh` (CI, since
   2026-10-20) builds the `chatgpt` target, but it checks only the length of the
   instructions against the GPT editor's ~8000-character limit, not that every
   reference has a row. Treat both routing tables as hand-checked for
   completeness, and keep each new ChatGPT row short: the default build sits
   close to the limit.

   Then regenerate the two artefacts that change whenever content lands:
   `./scripts/fcp-coverage.sh` and `python scripts/render-fcp-heatmap.py` (the
   FCP coverage matrix and its heat map, which move when frontmatter changes).
   Both are `--check` gated in CI. `llms-full.txt` is no longer one of them:
   since 2026-09-30 it is not committed, the release workflows build it and
   attach it to the GitHub Release, and CI only smoke-tests the build
   (`./scripts/build-llms-full.sh --smoke`).

6. **Do NOT bump versions in the content PR (release-train rule, 2026-08)**
   - Content PRs never touch `plugins/cloud-finops/.claude-plugin/plugin.json`,
     `.claude-plugin/marketplace.json` versions, or `mcp_server/pyproject.toml`.
     Every `plugin.json` bump that reaches main triggers one tag + GitHub
     Release + PyPI publish, so per-PR bumps mean one publish per content PR
     and version-number collisions between parallel branches (the
     1.27/1.28/1.29/1.30 collision resolved by combined release PR #110).
   - Releasing is a separate, deliberate act: a small dedicated release PR
     bumps all four together - `plugin.json` version (minor for user-visible
     features), `marketplace.json` `metadata.version` (must match plugin.json;
     CI-gated by `scripts/check-marketplace-version.sh`),
     `mcp_server/pyproject.toml` version, and **`server.json`, which carries the
     version twice** - the top-level `version` and `packages[0].version`, the
     PyPI package version the MCP Registry advertises. `server.json` used to be
     ungated and was therefore the file that drifted (it was missing from this
     checklist until the 1.30.0 release); since August 2026 the `verify-package`
     job in `auto-tag-on-plugin-bump.yml` fails the release if either of its two
     version fields disagrees with `plugin.json`, before any tag is pushed.
     The marketplace plugin description (`.claude-plugin/marketplace.json`,
     `plugins[0].description`) is the public store listing, written for
     buyers, not an inventory. Keep it under 180 words, in four blocks: one
     value sentence, four coverage lines (Cloud, AI, Data platforms, FinOps
     practice), waste playbooks, good to know. When a release ships a new
     domain, add it to an existing coverage line only if a buyer would search
     for it; never list file names, file structure, or pattern-level detail.
     Update the playbook count if it changed. Plain text only, no markdown,
     no em dashes.
     The version number is decided at release time, never pre-assigned on
     content branches. Natural release moment: after the monthly content
     batch, or whenever accumulated merged content should ship.

---

## Reference-file frontmatter

All reference files carry YAML FCP frontmatter that maps the file to the FinOps Framework
Capability it serves. New files must follow the same convention. Minimum schema:

```yaml
---
name: {file-identifier}                              # e.g. finops-aws
fcp_domain: "{one of 4 FCP domains}"                 # Understand Usage & Cost / Quantify Business Value / Optimize Usage & Cost / Manage the FinOps Practice
fcp_capability: "{primary capability}"               # the capability the file serves first
fcp_capabilities_secondary: ["{cap}", "{cap}"]       # optional - other capabilities the file touches
fcp_phases: ["{Inform}" or "{Optimize}" or "{Operate}", ...]   # one or more
fcp_personas_primary: ["{persona}", ...]             # FinOps Practitioner / Engineering / Finance / Product / Procurement / Leadership / SRE / Platform Engineering / Sustainability / Security / ITAM / etc.
fcp_personas_collaborating: ["{persona}", ...]       # optional
fcp_maturity_entry: "Crawl" | "Walk" | "Run"         # the gate below which the file is premature
business_coverage: ["{provider}:{need}:{depth}", ...]  # optional - the README matrix cells this file serves (see below)
questions:                                           # required - block list of 4 to 8 questions in user words (see below)
  - "{a question as a user asks it}"
  - q: "{a question the README lists by role}"
    persona: "{README role}"                          # optional - feeds the README "What you can ask, by role"
    section: "{H2 or H3 heading phrase}"              # optional - the section that answers it
    also: ["{other file name}", ...]                 # optional - other files the README links beside the owner
---
```

`business_coverage` (October 2026) feeds the README "Providers and business needs"
tables through `scripts/business-coverage.sh`. Each token is
`<provider>:<need>:<depth>` with provider in `aws azure gcp oci on-prem
ai-platforms data-platforms saas`, need in `bill budget commitments contracts
waste ai data saas carbon`, depth `deep` (a dedicated reference or section with
decision rules, worked examples or detection queries) or `partial` (covered inside
a broader file, or mechanics only). A cell takes the deepest declaration across
files; a cell nobody declares renders as not covered. Depth is a declared
judgement, reviewed in the PR that grows the file, not a measurement. Inline list
form only, like `fcp_capabilities_secondary`. Practice-level files (framework,
methodology, KPIs, practice operations, onboarding) declare nothing.

`questions` (November 2026, phase 1 of the question index) lists the questions the
file answers, written the way a user asks them. It is the one frontmatter field that
speaks the user's language rather than the framework's, and it feeds every surface
at once: the SKILL.md / POWER.md routing fallback (grep the lists when no routing
keyword matches), retrieval on the ChatGPT, Gemini and llms-full surfaces (the text
travels with the knowledge file), and, since phase 2 (same day), the `query`
parameter on the MCP finders, which rank by word overlap on the questions, then the
title, then the headings, with no embedding and no network call (since 2026-11-16 a
file sharing one word with a query of two or three words is dropped unless that word
carries 40% of the query's weight; sentences keep single-word matches, which the
held-out test of the declared questions showed are often right); phase 3 (shipped
2026-11-09) put the field on every file, generates the README "What you can ask, by
role" block from the persona-tagged entries (`scripts/render-questions-readme.py`,
`--check` in CI) and gates the rules below with `scripts/check-questions.py`. Writing
rules: four to eight questions per file; the user's words, never the repository's
(no "playbook", "reference", "runbook", no file slug); one decision or symptom per
question; at least one question in French; no question repeated in two files (a
duplicate is a routing ambiguity); a probe the skill answered badly goes in verbatim,
with its dash turned into a full stop. Plain strings by default; the mapping form
(`q:` with `persona:` and `section:`) only where the README lists the question by
role or where one section answers it; `persona` values are the four README roles plus
`Executive` (CTO, CIO, CFO), which phase 3 adds to the README. Playbooks carry the
field too. The YAML block
form is deliberate here, unlike `business_coverage`: the coverage scripts read their
own keys by prefix and ignore the rest of the block, and `check-style.sh` strips the
frontmatter, so the block costs nothing in CI; the MCP loader reads it with
`yaml.safe_load`. Applies to every reference and playbook since phase 3; a new file should
carry it from its first PR.

`fcp_phases` is deliberately independent of `fcp_domain`: a file whose primary
domain is Understand Usage & Cost (e.g. finops-kubernetes) legitimately carries
the Optimize phase when it also serves optimisation work. Audited and confirmed
intentional on 2026-08-20 (kubernetes, oci, for-ai) - do not "fix" this apparent
mismatch.

Why this matters:
- Programmatic routing (future "load all references where fcp_capability=Anomaly Management"
  filter is feasible)
- Maturity gates (downstream tools and readers can detect when a reference is premature for
  their organisation's stage)
- Persona awareness (makes it explicit who each reference is written for, useful when
  curating subsets for specific audiences)
- Author discipline (declaring the FCP capability forces a check on whether the file
  actually serves what it claims to serve)

Do **not** add a `description` field to reference-file frontmatter. The visible blockquote
description on line 3 (after the H1) already serves that role; a frontmatter description
would render twice in some tools. The exception is `plugins/cloud-finops/skills/cloud-finops/SKILL.md` which DOES need
a `description` field for the Claude.ai upload skill loader (see "Content rules" below).

---

## Content rules

**Writing style**
- Use straight dashes (`-`), never em dashes
- Use British spelling for public-facing content (optimisation, organisation, behaviour)
- Be direct and practical. Diagnose before prescribing
- Connect cost recommendations to business outcomes

**SKILL.md frontmatter**
- The `description` field must be **under 1024 characters** (Claude.ai upload limit)
- Only `name` and `description` are required in the YAML frontmatter
- Do not add a `license` field to the frontmatter (it renders as visible text in Claude.ai)

**Size and admission (rule of 2026-10-22)**
- **Every question pays for the whole file it is routed to.** The skill loads SKILL.md
  on every activation and one reference or playbook per routed question, so the cost
  of an answer is set by the size of that file, not of the library. Budget: about
  15,000 tokens for a reference or playbook (characters / 4) and 6,000 for SKILL.md.
  `scripts/check-reference-size.sh` warns above the budget and fails above 30,000 and
  8,000. A file over budget is split by question or pruned in the PR that grows it;
  the ceilings are never raised to make a PR pass.
- **"Missing" is not "worth adding".** The content-scan digests label anything the
  library lacks as "add". An item earns a place only if it corrects the library, is a
  mechanic verified on a provider page that a model would get wrong from general
  knowledge, or fixes a probe the skill answered badly. A practice a model already
  knows, a case figure that illustrates no mechanic, and anything another file already
  says (link to it instead) stay out.

**Sourcing**
- **Mechanics claims cite provider documentation, not newsletters.** Anything that
  states how billing actually works - eligibility, payment options, retirement dates,
  retention windows, rate multipliers - must link to the provider's own docs. A
  secondary source (newsletter, vendor blog, community post) is acceptable only as a
  *lead*, and the claim must then either be confirmed primarily or carry an explicit
  sourcing note saying it is unconfirmed. The 2026-08 review found a Redshift RI claim
  that a newsletter had scoped wrongly (the change applied to RG instances, not to
  1-year RIs generally) - that class of error is what this rule prevents.
- **Cite papers by title, not by bare identifier.** An `arXiv:NNNN.NNNNN` with no title
  cannot be sanity-checked by a reader and looks indistinguishable from a hallucinated
  citation. Include author, title, and link.
- **Name a vendor only with a viability caveat** if it is early-stage. Recommending a
  seed-stage tool into a client's production path is a continuity risk the reference
  should flag, not bury.
- **Write mechanics, not price figures.** A reference file is the wrong container for
  a volatile number: it ships frozen inside a PyPI package and a dozen tool
  integrations, so an absolute price goes stale there within weeks and nothing in the
  distribution chain corrects it (the June 2025 AWS GPU price cuts sat uncorrected for
  14 months for exactly this reason). Ratios and mechanics are durable and belong here:
  the batch discount, the cache-read multiplier, commitment term structure, the shape of
  a break-even calculation. Absolute $/1M-token and $/hour figures belong in the AI
  Pricing Hub (<https://optimtoken.optimnow.io>), which is queried live. Where a worked
  example genuinely needs a number to be legible, keep one, mark it illustrative, and
  date it inline. Since 9 November 2026 (maintainer decision) the AI model and AI tool
  price tables carry no absolute figure at all: `finops-anthropic.md`,
  `finops-open-weight-vendors.md`, `finops-ai-dev-tools.md` and `finops-github-copilot.md`
  (split from it on 12 December 2026) give the tier structure,
  the multipliers and the ratios between tiers and point once per section to the AI
  Pricing Hub (or, for a seat price or a model the hub does not list, to the vendor's
  pricing page with its read date), while the exception for one dated figure in a worked
  example stands. In a playbook the date goes in the same paragraph as the figure,
  beside it where the sentence allows: the 9 November 2026 probe smoke showed the
  model relaying a playbook's figures and dropping the date that sat in a trailing
  sentence, and `scripts/check-dated-prices.sh` gates the paragraph rule in CI since
  that day. The same day's pass over the references (66 flagged paragraphs: 7 tables
  already dated by a framing sentence, 13 rounded magnitudes, 14 worked examples, the
  rest list prices to date or route) let the guard cover both folders with three
  readings: a table is dated by the prose paragraph directly above it (the framing
  sentence of the next rule, placed right over the table), a rounded magnitude such as
  $50K or $3M is a scale and not a price, and a worked-example figure that reads like a
  rate is listed in `scripts/check-dated-prices-allow.txt`. The reader-facing version
  of this rule is the "Price figures" section in SKILL.md and POWER.md.
- **Every quantitative claim carries its provenance (rule of 2026-10-13).** A
  percentage, ratio, multiplier, hour count or FTE count that is not a price is still
  a claim, and the 13 October 2026 brand review found about 60 of them stated as
  universal fact ("typically 30-40%", "5-50x", "90% of employee AI usage"). Each one
  is either cited to a dated source, derivable from arithmetic stated beside it, or
  labelled as what it is: "indicative, not a benchmark" or "a working estimate; verify
  in the estate". Attribute a figure to OptimNow engagements only when it was measured
  there; a figure of unknown origin gets the indicative label, never an engagement
  claim it cannot back. One framing sentence at the top of a figure-heavy section
  ("the multipliers in this file are working estimates, not published benchmarks")
  covers every figure under it.
- **Superlatives are cited, scoped, or dropped.** "The single most common", "the
  biggest", "the best predictor" is a claim about the whole population. Either cite
  it, scope it to observation ("the error OptimNow sees most often"), or, preferably,
  drop the superlative: "a common allocation error" says what the reader needs without
  the attribution. The scoped form is a budget, not a default: at most one explicit
  OptimNow-attributed observation per H2 section, so the phrase does not become the
  file's tic (the voice pass of 2026-10-13 produced about 50 of them in one day, which
  is what this sentence exists to prevent). Reference files are technical
  documentation: their authority comes from the mechanics and sources they carry, not
  from how often they name their author.

**License**
- All content is licensed under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)
- Credit OptimNow as the original author
- Include the license footer on new reference files if following the existing pattern

**Do not commit**
- `INTERNAL_NOTES.md` is gitignored and must never be committed
- `pipeline/` is gitignored and must not be made public without explicit decision

---

## Private overlays

**Decision (2026-11-09).** Anything an organisation holds that the public files cannot
carry (negotiated rates, observed contract figures, coverage targets, tag taxonomies,
decisions taken, client profiles) lives in a *private overlay*: a second skill folder
beside the public one that cites public sections by heading and never restates a
mechanic. The convention is public (`docs/OVERLAYS.md`, with a minimal template in
`docs/overlay-template/`); the content of any overlay is not, and no overlay is ever
committed here. OptimNow's own advisory layers follow the same convention and stay
outside the repository.

Why a published convention rather than the README's fork advice alone: a fork drifts
and stops receiving corrections; an overlay copies nothing, so a public release never
breaks it. The convention also fixes the public / private boundary in one place: the
public repository holds every mechanic, the overlay holds every calibration, and a
mechanic found missing while writing an overlay is fixed by a pull request rather than
inside the overlay. Copied text would carry CC BY-SA with it; an overlay that copies
nothing has no licence question.

The contract an overlay's `SKILL.md` carries: `description` names the cloud-finops
skill and the public file it builds on; `overlay_of` lists each public file and the
exact H2 / H3 headings cited; `questions` follows the public rules (four to eight, the
user's words, at least one in the users' language) and holds only questions the public
files cannot answer. Body in five fixed sections: load the public first, the one rule,
routing (last row always "any mechanic: not here"), how to use it, handling rules
(dated and rounded figures, identifiers stripped, confidence levels internal).

`scripts/check-overlay.py <folder>` is the mechanical half of the rule: cited files and
headings exist (matched the way the first tier of `get_reference(section=)` does: lower-case,
punctuation set aside, substring), `questions` valid and not
duplicating a public question, no sentence of ten words or more copied from a public
reference or playbook, no em dash. CI runs it on `docs/overlay-template/`, so a public
heading cannot be renamed without the template and `docs/OVERLAYS.md` moving with it.
Real overlays are checked by their owners after each public release. The check needs
PyYAML, so its CI step sits after the MCP server install, like check-skill-description.

---

## Claude directory listing

The repository is prepared for two listings in Anthropic's Claude directory
(<https://claude.ai/directory/manage>): the **plugin bundle** (this repository,
followed on `main`) and the **MCP connector** (the hosted server URL). The
step-by-step, the prefilled portal answers and the reviewer holds to expect are in
[`docs/directory-submission.md`](directory-submission.md). Four rules that follow
from how the directory works:

- **The plugin is skill-only (decision of 2026-09-30).** It declares no MCP
  server: no `.mcp.json` anywhere in the tree, no `mcpServers` key in
  `plugin.json`. The hosted connector is submitted as its own directory listing
  and users add it separately. The two serve the same library, and a plugin that also declared
  the server would load the seven tool definitions in every session next to the
  skill and put the same content into context twice. (From September 2026 to
  2026-09-30 a root `.mcp.json` did bundle the connector; it was removed for the
  submission.) Gated by `scripts/check-plugin-skill-only.sh`; the user-facing
  statement is the "Plugin and connector" section of `docs/CONCEPTS.md`, summarised
  in the README "How it works" section.
- **Every merge to `main` is a directory version.** The directory scans each commit
  on the tracked branch and publishes it under the listing's auto-publish setting.
  Nothing changes in how content PRs are made, but a commit that breaks the plugin
  (a malformed `SKILL.md` frontmatter, a stray `bin/` folder, a file the security
  scan cannot read) now stops the listing from updating, not just CI.
- **The plugin name stays `cloud-finops`.** A rename breaks every
  `cloud-finops@optimnow` install. The directory may hold a generic name for a
  reviewer; `displayName` ("Cloud FinOps by OptimNow") is the label to change, not
  `name`.
- **The plugin folder is `plugins/cloud-finops/`, not the repository root
  (decision of 2026-10-01).** The first portal validation, with the root as the
  plugin folder, returned 13 policy holds and 6 warnings, all raised by developer
  tooling no plugin user ever runs: image files named from CLAUDE.md, INSTALLATION.md
  and the guard scripts, `$VAR` references next to URLs in install.sh and CLAUDE.md,
  curl-pipe-to-shell lines in the READMEs and workflows, and CLAUDE.md itself at the
  plugin root. A hold does not block, but it sends every new version to a human
  reviewer, which ends auto-publishing of the regular content releases. So the
  plugin folder now holds only what a user installs: the manifest, a plugin README
  and the skills (until 2026-12-12 also a copy of the licence text; `plugin.json`
  names the licence, which the directory accepts in place of the file, and the text is
  `LICENSE.md` at the root). Everything else stays at the root and is invisible to the
  scanner. The marketplace entry's `source` points at the folder; the plugin `name`
  and the marketplace name are unchanged, so existing installs update in place. The
  old path `skills/cloud-finops/` keeps a README stub so external links resolve.
- **No file over 256 KiB, at most 480 files, markdown only, inside the plugin
  folder.** A non-image, non-font file over 256 KiB or more than 512 files puts each
  new version on hold for a reviewer. `llms-full.txt` (about 1.2 MB) used to be that file:
  since 2026-09-30 it is not committed, the release workflows build it from the tagged
  commit and attach it to the GitHub Release, and llms.txt points at
  `releases/latest/download/llms-full.txt`. Gated by
  `scripts/check-plugin-file-limits.sh` (limits), `scripts/check-plugin-skill-only.sh`
  (no MCP server) and `scripts/check-plugin-content.sh` (no image or other
  non-markdown file, no `$VAR` or `${VAR}` on a line with a URL, no download piped
  into another program, no `npx` / `uvx` / `pipx run` / `uv run` launcher), all three
  scoped to the plugin folder. A runbook that needs a credential writes a placeholder such as
  `<ANTHROPIC_ADMIN_KEY>`; a tool it recommends is installed from its own repository,
  never launched with `npx`. Do not bring a large generated artefact back into the
  tree; build it at release time instead.
- **The plugin is a bounded edition of the library: 2,000,000 bytes at most
  (decision of 2026-12-12).** From 16 November 2026 the directory held every new
  version with "Files the policy review couldn't cover", although no file or count
  limit was crossed (106 files, none over 62 KB). The first held commit (PR 378) took
  the folder to 2,109,903 bytes; the one before, at 2,080,926 bytes, went live. No
  Anthropic page gives a total, so the limit, 2 MiB (2,097,152 bytes), is inferred
  from that one crossing. Versions 1.53.0 to 1.58.0 stayed held and the listing stayed
  at 1.52.0. After four weeks without an answer the maintainer chose, between a
  ceiling, a split into two plugins and a reviewer on each version, the ceiling: the
  folder stays under 2,000,000 bytes as git stores the files, and what does not fit
  lives in `library/references/`. Whether 2 MiB is the rule is still not confirmed;
  the test is the first version the directory publishes again.
  - **The check.** `scripts/check-plugin-file-limits.sh` fails above 2,000,000 bytes
    and warns above 1,900,000 (tests: `mcp_server/tests/test_check_plugin_file_limits.py`).
    The ceiling is never raised.
  - **What left on 2026-12-12** (2,307,355 to 1,959,466 bytes, the 17 KB index below
    included): the copy of the licence
    text; `POWER.md`, to `kiro/POWER.md` (Claude never reads it); to
    `library/references/`, the two digest files (`finops-whats-new*.md`, the part that
    grows every week), the eight pattern catalogues (`finops-aws-patterns*.md`,
    `finops-azure-patterns.md`, `finops-gcp-patterns.md`: lookup lists, the largest
    block no entry-point skill names), and `finops-oci.md` and
    `finops-on-prem-hybrid.md`, first in the exit order below. One part of a catalogue
    stayed: the AWS database commitment decision tree, now
    `finops-aws-commitments-databases.md`, because it is a decision rule, not a list.
  - **Nothing leaves the library.** The hosted connector, the PyPI package,
    `llms-full.txt`, the release zip and every `install.sh` target serve both folders
    as one catalogue: `sync_references.py` bundles both and refuses a file name present
    in both, `check-hosted-connector.py` expects the union, `install.sh` assembles the
    library (with `POWER.md`) before it copies, `scripts/build-skill-zip.sh` builds the
    release zip the same way, and the guards that enumerate references read both
    folders. So the plugin's catalogue and the connector's differ by design: the
    connector lists every reference, the plugin the ones it bundles.
  - **How the plugin reaches the rest.** `SKILL.md` routes those files as "Extended
    library" and sends the model to `extended-library.md`, beside it. That file lists
    them and says how to read one: `get_reference` on the connector when it is added,
    else the file on GitHub, else say that the install does not have it. The same rule
    covers a guide that names a reference the plugin lacks, so the cross-references
    inside the guides were left as they are.
  - **The index.** The catalogues are lookup lists, and a session that cannot fetch
    one would not even know which patterns exist. So `extended-library.md` also carries
    one line per catalogue pattern, name and service, under the file and the section
    that hold the entry (213 lines on 2026-12-12). It is generated by
    `scripts/render-extended-library.py` and CI runs its `--check`, so it cannot drift;
    the script also fails when a catalogue heading states a wrong number of patterns.
    It costs 17 KB of the plugin's budget. Not measured yet: how often Claude, in a
    session that holds the plugin alone, goes on from the index to fetch the entry.
  - **The valve.** When the check warns, the PR that made it warn, or the next one,
    moves the next reference of the exit order to `library/references/`: `git mv`, its
    routing row in `SKILL.md` and `kiro/POWER.md` becomes an "Extended library" row,
    its line moves to the `library/references/` block of `docs/STRUCTURE.md`, its
    address changes in `llms.txt` and in `scripts/price-manifest.yaml`,
    `python scripts/render-extended-library.py` adds it to the index, and
    `CHANGELOG.md` says so. Exit order: `finops-itam.md`, then `finops-sam.md`; then the data platforms
    (`finops-databricks.md`, `finops-fabric.md`, `finops-snowflake.md`). Never out: the
    playbooks, the billing and commitment guides, the AI guides, allocation and
    showback, the waste taxonomy, the methodology and framework files, and any file an
    entry-point skill names (`check-docs-drift.sh` fails on that one).
  - **What left on 2026-12-26: `greenops-cloud-carbon.md`** (36,548 bytes, the check had
    been warning for a content PR that leaves 7 KB). It was first in the exit order and was
    to become a skill of its own that day. The maintainer chose the plain move instead:
    it is reversible, and a separate skill is one more thing to install and maintain. It
    stays an option if GreenOps becomes a subject to push.
  - **The pace, measured on 2026-12-12.** The files that stay grew by about 44 KB a
    week over the last four weeks (13 to 67). The 40 KB left under the ceiling are
    about one week, and the exit list of that day, about 240 KB, five to six more. The
    list buys time, it does not settle the question: before it runs out, either less
    enters the plugin each week or a whole domain leaves it for a skill of its own.
  - **What the directory said of 1.59.0, the first version under the ceiling
    (2026-12-13).** "Meets directory policy, with warnings", where 1.53.0 to 1.58.0
    were held at that step, which supports the size reading for that step. Two things
    it did not settle. Publication "waits until a reviewer clears the hold on this
    plugin": the hold the earlier versions left is lifted by a person, not by a clean
    scan, and the Publish button records a request for that person. And validation
    notes that the version "may still be refused for its size if the plugin stops
    being listed first": a size rule a listed plugin is spared, with no figure given.
    So the plugin is never delisted, and 2,000,000 bytes is our ceiling, not a
    figure Anthropic has stated. The scan also raised `RUNTIME_FETCH_EXEC` on two
    `curl ... | jq` lines of a playbook: it reads a download piped into any program
    as fetch-and-run. The lines now save the answer to a file, and
    `scripts/check-plugin-content.sh` refuses the pattern, where it refused only a
    pipe into a shell (`docs/directory-submission.md`, section 1.2). The scan of
    1.60.0 (2026-12-15) still flagged the rewrite (`curl -o` then `jq`): a runbook
    now names a vendor's read-only endpoint, the fields to read and its API
    reference, with no command, and the guard also refuses a download written to a
    file.
- **Entry-point skills (decision of 2026-12-07).** Four task skills sit beside
  `cloud-finops`: `bill-review`, `commitment-check`, `ai-cost-estimate` and
  `where-to-start`, so the "/" menu in chat and Cowork offers four jobs instead of one
  name. Reason: the measurement of the same day (lesson "Skill loading, measured")
  found Claude Code loads `cloud-finops` on nearly every cost question, so what is left
  is the user who does not know what to ask. A task skill loads `cloud-finops` and
  names the references and playbooks it needs; it restates no mechanic, quotes no
  price and names no service, and `check-docs-drift.sh` fails when a path it names is
  gone. Frontmatter is `name` and `description` only: a claude.ai upload rejects any
  key outside `allowed-tools`, `compatibility`, `description`, `license`, `metadata`
  and `name`, so the Claude Code fields `disable-model-invocation` and
  `user-invocable` cannot make a task skill menu-only, and its description competes
  with the main one for every question. A body writes USD, not a dollar sign (`$5`
  can be read as an argument). A description must not say what the skills cannot
  see: with "Works on what you share, never on your account." in `bill-review`'s,
  Claude Code loaded nothing in 6 of 7 runs of a test question asking which of the
  user's own resources lack an owner tag, and searched the project for data instead
  (7 of 7 loads without the task skills); without the sentence, 3 of 5. Tested in headless Claude Code with Sonnet:
  each skill did its job in 15 of 15 runs and `bill-review` found every planted
  finding; with the five skills present, the 60 loading questions loaded a skill of
  the family on 39 of 40 cost questions and on none of 17 near-miss runs (bar: 94% and
  0; `cloud-finops` alone: 100% and 0). Harness maintainer-local,
  `pipeline/probe-harness/entry-points`.

---

## Release review

Decision of 2026-12-13. Before each release, a code review and a security review of
everything that changed since the previous release, with the result in the release
pull request before it merges.

**Why.** `mcp_server/` runs on a public endpoint listed in a connector directory, it
takes input from any client, and one person reads the code. Until this date no review
had been run on it. The first run was therefore a baseline of all the code as it stood;
each release after it reviews the changes only.

**What a review covers.** A release pull request holds the version bump and nothing
else (#445 changed 7 files; the range it released, `v1.58.0..v1.59.0`, changed 74), so
the review reads the range from the previous release tag to the head of the release
branch. The tag is the highest `vX.Y.Z` reachable from the head, by version and not by
date. `scripts/release-review-scope.py` finds it and sorts the changed files into three
groups, and its tests (`mcp_server/tests/test_release_review_scope.py`) pin the sorting:

| Group | What | Treatment |
| :- | :- | :- |
| review | Served code (`mcp_server/src/`), package build scripts, `install.sh`, workflows, manifests (`pyproject.toml`, `server.json`, `Dockerfile`, `fly.toml`, the ignore files, the two plugin manifests), guards and generators (`scripts/`), agent configuration (`.claude/`, `REVIEW.md`) | Read in full by both reviews |
| scan | Tests and recorded data (fixtures, the YAML manifests, the allowlists) | Searched for secret-shaped strings, not read |
| listed | Markdown, images, issue forms | Named and left alone |

Markdown is most of every release and a bug-finding review of it finds nothing, so it
is out. A file that is not a document and sits outside the known places is reviewed as
"unclassified", and a test fails until it is given a category: a new code location
cannot pass as markdown. When no file of the "review" group changed, the review says
so, logs `No code change` and stops.

**How it runs.** The maintainer types `/release-review` (`.claude/skills/release-review/`,
which only a person can start) in a local session on the release branch. It runs, side
by side:

- `/code-review high` on the range, for correctness. It is a bundled skill that Claude
  can start (from Claude Code 2.1.246) and that takes a revision range. Its
  documentation describes one target at a time, a range or a path; the skill asks for
  the range limited to the "review" paths and, if the reviewer reads the whole range,
  drops the findings on other files.
- `release-security-reviewer` (`.claude/agents/`), an agent with a written checklist
  and three tools, Read, Grep and Glob: it cannot edit a file or run a command, so
  "report only" is a property of its tools and not a sentence in a prompt. The checklist
  covers validation of MCP tool inputs, injection, outbound requests, data exposure in
  tool outputs and logs, secrets, dependency and supply-chain changes, files from
  private areas, wrong figures in a tool output, agent instructions, and a guard changed
  so that it no longer guards.
- the pattern checks of the scope script (`--checks`): secret-shaped strings in the
  added lines (a hit is a path, a line and the name of the pattern, never the value),
  tracked files an ignore rule covers, private file names, published dependencies with
  no upper bound, workflow actions not pinned to a commit.

**Why an agent and not `/security-review`.** `/security-review` is a built-in command
that Claude can start, and it reviews one thing: the diff between the current branch
and origin's default branch. It takes no range and no tag, so on a release branch it
would read the version bump. Typing it on every code pull request would work only if
it were never forgotten, across sessions that include cloud ones, and would leave no
record for a release. It stays available on a single pull request; it is not the gate.

**`REVIEW.md`.** The rules a review follows here: what Important means, what to check
every time, what to leave alone. `/code-review` reads the root `REVIEW.md` from
origin's default branch as of the last fetch, never from the branch under review, and
only from Claude Code 2.1.333; the security reviewer reads the copy in the working
tree. On 13 December 2026 the desktop app ran 2.1.345 and the terminal CLI 2.1.332, one
version short.

**What blocks a release.** A release pull request is not ready while a finding
describes a plausible exploit, a data exposure, or a wrong figure or calculation in a
tool output. Plausible means the steps can be written: who sends what, to which entry
point, and what they get. Two things lift the block: the fix, merged and reviewed on its
own range, or the maintainer's written acceptance in the pull request, naming the
finding's identifier. Style findings never block.

**What is public and what is not.** The mechanism is public: the skill, the agent and
its checklist, the script, `REVIEW.md` and the log, `docs/release-reviews.md`, which
has one line for each release (range, date, effort, verdict). The findings are not. The
full report is written to `pipeline/release-review/<date>-<release>/`, which git
ignores, and the script refuses to write the range's diff anywhere git would track. In
a pull request, a commit or the log, a finding is an identifier (`RR-1.60.0-02`) and a
level. The detail becomes public, if at all, after its fix is released.

**Left to a person at each release.** Type `/release-review` on the release branch,
read the private report, paste the block into the pull request body, commit the log
line with the release, and for each Blocking finding merge a fix or accept it in
writing. From a worktree, run the `Copy-Item` line the skill prints, or the report goes
away with the worktree.

**Not built.** Nothing in CI fails a release pull request that lacks the block; the
rule is in `CLAUDE.md` and in the checklist below. A check on the model of
`doc-follows-change` (a pull request that changes `plugin.json`'s version carries a
"Release review" block naming its range, and `docs/release-reviews.md` has the line)
needs a workflow and is the maintainer's to ask for. The Claude Security plugin, a
multi-agent scan, was compared and left out: it needs an installation and is the
costliest of the three tools; it can be run on the served code alone if a baseline
leaves doubts.

Sources, read on 13 December 2026: <https://code.claude.com/docs/en/code-review-local>,
<https://code.claude.com/docs/en/commands>, <https://code.claude.com/docs/en/skills>,
<https://code.claude.com/docs/en/code-review-customize>,
<https://code.claude.com/docs/en/sub-agents>,
<https://code.claude.com/docs/en/claude-security>.

---

## Pull request checklist

- [ ] A user-visible change (content a user would notice, a tool parameter, an
      install path) has a line under the unreleased version in `CHANGELOG.md`,
      written for the person who uses the skill, not for the maintainer. The release
      PR turns "(unreleased)" into the date
- [ ] A dated provider change applied in this PR has its entry in
      `scripts/provider-changes.yaml`, and `python scripts/render-whats-new.py` was
      run (CI checks the reference is in sync, not that an entry was added)
- [ ] New reference file follows the `finops-{domain}.md` naming convention
- [ ] YAML FCP frontmatter included on the new file (see "Reference-file frontmatter")
- [ ] Routing table updated in both SKILL.md and `kiro/POWER.md`
- [ ] `business_coverage` declared on the new or grown reference, and the README
      "Providers and business needs" block regenerated with
      `./scripts/business-coverage.sh` (its `--check` fails on a stale block or an
      unknown provider, need or depth token; the README no longer lists individual
      files or domain families)
- [ ] `docs/STRUCTURE.md` directory listing updated (CI-gated by
      `scripts/check-docs-drift.sh` - a reference missing from the tree, or a
      tree entry with no file behind it, fails the `CI` workflow. The same
      script also gates the playbook catalogue in `playbooks/README.md`)
- [ ] llms.txt References section updated (CI-gated by
      `scripts/check-llms-txt.sh` - a missing or stale entry fails the `CI`
      workflow, so this can't drift silently). AGENTS.md needs no change: it
      shows a truncated tree and defers to CLAUDE.md rather than enumerating
      references.
- [ ] `llms-full.txt` NOT committed. It is gitignored; the release workflows
      build it and attach it to the GitHub Release. A local build at the
      repository root stays out of the commit.
- [ ] Plugin folder (`plugins/cloud-finops/`) still skill-only, within the
      directory file limits and free of scanner triggers (CI-gated by
      `scripts/check-plugin-skill-only.sh`, `scripts/check-plugin-file-limits.sh`
      and `scripts/check-plugin-content.sh`: no `.mcp.json`, no `mcpServers`,
      no file over 256 KiB, at most 480 files, 2,000,000 bytes in total, markdown
      only, no `$VAR` beside a URL, no download piped into another program or
      written to a file, no package launcher).
      Nothing that is not for the end user goes into that folder. When the size
      check warns (above 1,900,000 bytes), move the next reference of the exit
      order to `library/references/` ("Claude directory listing"); never raise
      the ceiling
- [ ] install.sh per-tool routing updated: ChatGPT inline routing table, Gemini
      grouped knowledge, and Cursor description must mention the new domain.
      Keep the ChatGPT row short: `scripts/check-chatgpt-instructions.sh`
      fails CI when the instructions pass ~8000 characters
- [ ] A change to how install.sh writes goes through its helpers (`place_file`,
      `do_copy_dir`, `stage_dir` / `swap_dir`), never a bare `>` or `rm -rf` on a
      destination path, and every Python call keeps `-I`. CI-gated since
      2026-12-13 by `scripts/check-installer-safety.sh`: links in the
      destination refused, a dated backup of anything not provably the
      installer's, nothing staged left behind, the source taken from the
      installer's own checkout, `--source` or the official repository, and
      `--dest` refused when it would mean two things in one run
- [ ] File ends with the OptimNow / CC BY-SA footer. References use
      `> *Cloud FinOps Skill by [OptimNow]... CC BY-SA 4.0...*`; playbooks use
      `> *Cloud FinOps Playbook by [OptimNow]... CC BY-SA 4.0...*`. No
      truncation mid-sentence or mid-table.
- [ ] `scripts/check-style.sh` passes (CI-gated): no em dash, filler intensifier
      (genuinely, actually, simply, truly, really), corporate-register verb
      (leverage, unlock, streamline, empower), "percent" as a word, "full stop",
      " -word" dash residue or "the single most" in prose. A quoted title that
      trips it goes in `scripts/check-style-allow.txt`; our own sentence is
      rewritten instead.
- [ ] If adding a new playbook, follow the format in
      `plugins/cloud-finops/skills/cloud-finops/playbooks/README.md` (frontmatter schema, Problem /
      Symptoms / Detection / Fix / Anti-pattern / See also sections, OptimNow
      CC BY-SA footer), add it to that README's catalogue table (CI-gated by
      `scripts/check-docs-drift.sh`), regenerate `playbook-coverage.md`
      and the README heat map (`./scripts/playbook-coverage.sh` and
      `python scripts/render-coverage-heatmap.py` - both CI-gated, so the
      coverage change shows in the PR diff), and add the pattern to
      `NAMED_WASTE_PATTERNS` in install.sh (the grouped ChatGPT build's
      index). The default ChatGPT build lists representative patterns only
      and matches on file names; extend it only for a new pattern family. SKILL.md and POWER.md carry representative examples only
      (since the 2026-08 token-efficiency pass) and defer to
      `playbooks/README.md` for the full list - only extend their examples
      if the new pattern is a distinct new family (new provider or new
      waste category), not for every added playbook. Its Detection blocks only
      read (CI-gated by `scripts/check-detection-readonly.py`; a new CLI verb
      or fence language is taught to the script, not waved through).
      (Exact reference/playbook counts were removed from prose across the repo in
      2026-07 precisely so they no longer need hand-bumping - do not reintroduce
      hardcoded "N references / N playbooks" counts; use "the reference library"
      phrasing. `llms.txt` is the one list to keep current.)
- [ ] **Content PR: no version bump.** All four version-carrying files are
      untouched: `plugins/cloud-finops/.claude-plugin/plugin.json`, `.claude-plugin/marketplace.json`
      `metadata.version`, `mcp_server/pyproject.toml`, and `server.json` (both of
      its version fields) - the release-train rule, see step 6
      of "How to add a new reference file"). A `plugin.json` bump reaching main
      publishes to PyPI, so bumps live only in dedicated release PRs.
- [ ] **Release PR only: the `/release-review` block is in the PR body before the PR
      is marked ready.** The maintainer types `/release-review` in a local session on
      the release branch: it reviews the code and supply-chain files changed since the
      previous release tag and adds the release's line to `docs/release-reviews.md`,
      which merges with the PR. The block names the commit it reviewed: after a later
      commit, run `python scripts/release-review-scope.py --base <that commit>` and
      review again unless it answers "No review needed". A Blocking finding is lifted
      by its fix or by the maintainer's written acceptance in the PR, and the detail of
      a finding stays out of the PR (see "Release review")
- [ ] **Release PR only: bump all four versions together** - `plugin.json`
      (minor for user-visible features), `marketplace.json` `metadata.version`
      (must match; CI-gated by `scripts/check-marketplace-version.sh` via the
      `marketplace version in sync` workflow), `mcp_server/pyproject.toml`, and
      `server.json` (two fields: top-level `version` and `packages[0].version`).
      `marketplace.json` is gated by `scripts/check-marketplace-version.sh` and
      `server.json` by the `verify-package` job in `auto-tag-on-plugin-bump.yml`;
      `pyproject.toml` is pinned to `plugin.json` both when the wheel is built
      (the release workflow) and when the hosted image is built
      (`mcp_server/scripts/pin_version.py`, run by the Dockerfile), so bump it
      for tidiness rather than correctness.
- [ ] **Release PR only: no manual MCP Registry step.** Publishing `server.json`
      to the registry is automated by the `publish-registry` job in
      `auto-tag-on-plugin-bump.yml` (GitHub OIDC, no secret). It runs last: after
      the PyPI publish, waiting for the version to be visible on PyPI because the
      registry validates the package before accepting the entry, and after the
      hosted connector has been deployed and checked (next item), because the
      entry advertises the hosted URL. Verify it landed
      at <https://registry.modelcontextprotocol.io/v0/servers?search=finops>.
- [ ] **Release PR only: the hosted MCP (Fly.io) redeploys with the release; read
      the result.** Since November 2026 the `deploy-hosted` job in
      `auto-tag-on-plugin-bump.yml` builds the image from the tagged commit, rolls
      the Fly.io app `cloud-finops-mcp`, then calls `https://mcp.optimnow.io/mcp`
      with `scripts/check-hosted-connector.py` and fails unless `serverInfo.version`
      equals `plugin.json` and the names `list_references` and `list_playbooks`
      return are the files of the tag. It starts after the PyPI publish, so behind
      the `pypi` approval: that one approval gates the package, the hosted server
      and the registry entry (the maintainer's choice of 2026-11-12, see "Lessons
      learned"). If the PyPI publish fails or is not approved, the deploy does not
      start: repair the package first (`publish-mcp.yml`), then deploy the tag by
      hand. It replaced a `fly deploy` from a laptop that nothing enforced. On Alpic, where
      the connector lived until September 2026, the 2026-08-19 audit found it
      serving 1.29.0 content (pre price-purge) while PyPI was at 1.31.0, and the
      2026-08-27 review found it *still* on 1.29.0, 33 references, with PyPI at
      1.33.0 - four releases behind; Alpic's shared free quota then took all three
      OptimNow connectors down on 2026-09-09 (HTTP 402). What is left to a person:
      - **Before merging**, when the release changes a tool's name, description,
        parameters or what it sends: report it in the directory portal first
        (`docs/directory-submission.md`, section 4). The hosted server now changes
        minutes after the PyPI approval, not at a later `fly deploy`.
      - **After merging**, approve the `pypi` environment as before, then look at
        the `deploy-hosted` job. Red: its summary on the run page says
        what is published and what is not. Fix the cause, then "Re-run failed
        jobs" on that run, or `gh workflow run deploy-hosted.yml -f tag=vX.Y.Z`
        followed by `gh workflow run publish-registry.yml`.
      - **To go back a release**, deploy the earlier tag with the same command.
        `-f verify_only=true` deploys nothing and only runs the check.
      The job needs the `FLY_API_TOKEN` repository secret, a deploy token limited
      to that app (`fly tokens create deploy --app cloud-finops-mcp`); when it
      expires or is revoked the job says so and stops. The check compares the
      version and the two catalogues, not the bodies or the tool descriptions:
      section 0 of `docs/directory-submission.md` still covers those before a
      listing review.
- [ ] Release PR only: marketplace description in `.claude-plugin/marketplace.json`
      still follows the store-listing rule in step 6 of "How to add a new reference
      file" (under 180 words, four blocks, no file names or pattern-level detail).
      A new domain joins an existing coverage line only if a buyer would search for
      it; the playbook count is the one figure it carries, so update it when the
      playbook catalogue changed. It carries no reference count by design - see the
      no-hardcoded-counts rule above.
- [ ] Every file the PR grows stays within its token budget (CI-gated by
      `scripts/check-reference-size.sh`: a warning on a file the PR grew means
      split or prune it here, not later)
- [ ] SKILL.md description stays under 1024 characters (CI-gated by
      `scripts/check-skill-description.sh`, which also warns above 950 so the
      ceiling is visible before it is hit)
- [ ] **Connector URL changed? Move every copy together**: `server.py`
      (`CANONICAL_CONNECTOR_ORIGIN`, and the pinned hash in
      `mcp_server/tests/test_ui.py`), README.md, INSTALLATION.md,
      `mcp_server/README.md`, `server.json` (`remotes`, republished to the MCP
      Registry by the next release), llms.txt, PRIVACY.md, the `fly.toml`
      comment, the two `docs/*-submission*.md` guides, and the three places the
      deploy check reads it from (`DEFAULT_URL` in
      `scripts/check-hosted-connector.py`, and the `--url` of its step in
      `auto-tag-on-plugin-bump.yml` and in `deploy-hosted.yml`). `git grep` the old
      host before merging. The directory connector listing's URL is edited in
      the portal, not in the repo. Nothing in CI catches this. Canonical since
      2026-09-30: `https://mcp.optimnow.io/mcp` (the fly.dev host still answers
      tool calls but is deprecated)
- [ ] **Cross-repo impact checked.** If the PR quotes another OptimNow repo's tool
      names, parameters, endpoint URLs, `provenance` fields, or ROI methodology, it was
      verified against that repo. See "Cross-repo dependencies" above and
      [`DEPENDENCIES.md`](../DEPENDENCIES.md). Nothing in CI catches this class of drift.
      One part is read weekly, not at merge: after editing a "Companion connector" tool
      list in `INSTALLATION.md`, run `python scripts/check-companion-tools.py`, which
      compares it with the live servers ("Companion tools check" above)
- [ ] **MCP tool surface changed? Move all three copies together.** Renaming a tool,
      changing a parameter, or adding one touches `docs/CONCEPTS.md` (the canonical
      description of what the seven tools do, moved there from README.md in October
      2026), `mcp_server/README.md` (the PyPI page, which must stay self-contained),
      and the `instructions` string in `mcp_server/src/cloud_finops_mcp/server.py`
      (the contract the agent reads at runtime). INSTALLATION.md and the README
      deliberately do not describe the tools - they link to CONCEPTS.md - so neither
      is a fourth copy. Nothing in CI catches this either
- [ ] No em dashes in any public content
- [ ] No sensitive or internal files included
- [ ] Content is practical and based on how billing actually works, not on documentation summaries
- [ ] If the file deferred or replaced is listed in [`docs/ROADMAP.md`](ROADMAP.md),
      that entry is updated accordingly
