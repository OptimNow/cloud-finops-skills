# Roadmap

Work that is intentionally not shipped, and the trigger to revisit it. This is the durable
record of "what's deliberately out of scope right now and why" - distinct from GitHub
issues, which track in-flight work.

Split out of `CLAUDE.md` in August 2026. `CLAUDE.md` is read in full at the start of every
agent session on this repo, and this section was roughly a third of it while being needed
only when scoping new work. The `Lessons learned` section deliberately stayed behind: it is
what stops an agent repeating the April-May 2026 truncation incident, so it has to be read
by default.

This file is the public subset of the roadmap: the entries that concern contributors and
users of the skill. Internal product and positioning work is tracked in a private
maintainer file.

## Operating rhythm

Rewritten on 2026-12-20 to describe what runs. From October to December 2026 this
section set a fortnightly rhythm: a content lot on the 1st and a quality lot on the
15th. The last pull request run as a lot of the 1st was #222, on 1 October 2026.

The constraint the rhythm is built around comes from probe cycles 4 to 7 (the routing
record below): **content closes a gap only where the phrasing already routes.** So
roughly a third of the budget goes to measurement and routing rather than new files,
and a lot that does not convert its probe becomes a routing item, not a reason to
write more.

**Every week.** The news digest, a private cloud routine, reads the source list every
Saturday morning and proposes at most eight changes, each confirmed on the provider's
own page and naming the file and section it belongs in (see "Content update pipeline"
in `docs/DESIGN.md`). Recorded talks go into the same document since 26 December 2026:
a routine that runs earlier on Saturday keeps a short queue of new talks from four
channels, at most three added a week, and digests up to five whose transcripts are
ready; a talk is a lead, so each mechanic it suggests is confirmed on the provider's
page before it becomes an item, and the talk items join the digest's numbering. The
weekday digest of a 250-talk backlog ended with its last batch on 21 December 2026.
Later that morning a private routine applies every item to act on and opens one draft
pull request ("Content update pipeline", "The weekly apply", in `docs/DESIGN.md`): each
applied claim is re-read on its primary page by an agent that did not write it, and
`scripts/check-added-claims.py` refuses a date or figure the sources do not carry, because
the September 2026 batch needed a correction on every item (nine applied items, nine
corrections). The maintainer reads the pull request and merges it. The laptop scan runs
in silent mode until its trial ends and opens no issue.

**Every month, on the 15th.** A private cloud routine runs the lot of the 15th and
opens a draft pull request, which the maintainer reads and merges; the daily checkpoint
carries a line from the 15th until content reaches `main`. The lot runs no watch of its
own and does two things:

1. Rotating re-verification: one cluster's dated figures and mechanics claims against
   the provider's current pages, three clusters in turn so that the whole surface is
   read every quarter (rotation table in the maintainer-local
   `pipeline/MONTHLY_WORKFLOW.md`, record below). A claim the run could not reach is
   listed as such, for the next run or for a pass by hand.
2. Hygiene pass: the CI scripts, footers, as-of dates older than two quarters, the
   price-figure grep as a review prompt, and the "if I change X" table in
   `DEPENDENCIES.md` for any pricing-hub or ROI-calculator claim touched since the
   last pass.

**Every quarter, with the lot of January, April, July and October.** One probe cycle:
the four controls (P11, P12, P13, P31) plus one probe aimed at a recent content lot, on
both surfaces, with the visible-evidence discipline. Record the verdicts in
`pipeline/coverage-probes.md`. Queued on 2026-10-20, two probes per file, one advisory
and one symptom- or account-phrased: forecast accuracy against drift
(`finops-forecasting.md`), commitment ownership and policy-exception decision rights
(`finops-practice-operations.md`), an on-premises internal bill and per-core hybrid
billing (`finops-on-prem-hybrid.md`), and Cloud Logging ingestion with the VPC Flow
Logs exclusion trap (`gcp-cloud-logging-ingestion-sprawl`). Exact wording and grounding
markers are in the maintainer-local battery.

**Content lots, when there is time.** One lot from the ranked list below: two to three
playbooks, or one reference section. Regenerate the two coverage matrices and the heat
maps, update the `install.sh` named-pattern routing, and before the merge have one
read-only agent per new claim check it against its primary source.

Re-verification record (which cluster, on which date, so the next run takes another):

| Date | Cluster | Files |
|---|---|---|
| 2026-11-15 | B, Google Cloud part (before the rotation had it) | `finops-gcp.md` (without the pattern catalogue), `finops-vertexai.md` |
| 2026-12-12 | C, AWS billing and commitments part (before the rotation had it) | `finops-aws-billing.md` (Cost Explorer, Pricing Calculator, Extended Support, Billing Conductor fee), `finops-aws-commitments.md` (instrument ceilings, Auto Scaling and reservations) |
| 2026-12-15 | A, model vendors and AI developer tools (cycle 1 of the rotation) | `finops-anthropic.md`, `finops-ai-dev-tools.md`, `finops-for-ai.md`, `finops-agentic.md` (493 claims: 420 confirmed, 49 corrected, 24 not verified and flagged in place) |

**Releases** are the maintainer's decision and have no fixed day (`CLAUDE.md`,
"Releases and the hosted connector"); the release workflow redeploys the hosted
connector and checks it by calling the endpoint. **Once a quarter**, re-read this file
to re-rank the list below against what engagements actually asked.

### Ranked content list (recoverable spend first, demand evidence second, matrix zeros last)

Written against the 2026-09-30 state: 35 references, 37 playbooks (AWS 21,
Azure 8, GCP 4, cross-cloud 4), 13 of 22 FCP capabilities with a primary owner.
State at 2026-10-13: 36 references, 41 playbooks (AWS 21, Azure 10, GCP 6,
cross-cloud 4), still 13 of 22 with a primary owner.
State at 2026-10-16: 37 references, 42 playbooks (AWS 22, Azure 10, GCP 6,
cross-cloud 4), 14 of 22 with a primary owner (Forecasting moved to [x] with
`finops-forecasting.md`).
State at 2026-10-19: 38 references, 43 playbooks (AWS 22, Azure 10, GCP 7,
cross-cloud 4), 15 of 22 with a primary owner (Intersecting Disciplines moved to [x]
with `finops-practice-operations.md`).
State at 2026-10-20: 39 references, 43 playbooks (unchanged), 15 of 22 with a
primary owner (`finops-on-prem-hybrid.md` takes Allocation, already covered).

1. **Storage tiering for Azure Blob and GCS - SHIPPED 2026-10-01** (lot of
   the 1st). Four playbooks porting the AWS split:
   `azure-blob-version-and-soft-delete-sprawl` (likely),
   `azure-blob-cold-data-in-hot` (possible),
   `gcp-gcs-soft-delete-and-version-sprawl` (likely),
   `gcp-gcs-cold-data-in-standard` (possible). Probe for the 15th: a
   detect-phrased question on GCS soft delete (the default-on trap is the
   one practitioners have not internalised).
2. **Kubernetes over-requested resources and orphaned persistent volumes.**
   Cross-cloud playbooks with per-provider detection queries. The largest
   waste class with one runbook (`gcp-idle-gke-autopilot`).
3. **Schedule blindness beyond compute.** Non-production data platforms always
   on: SQL serverless auto-pause, Fabric capacity pause, Snowflake
   auto-suspend. One cross-cloud playbook plus per-provider variants closes a
   whole zero row of the matrix. Add MongoDB Atlas as a variant (from YouTube
   batch 07, item 31.2; mechanics read 2026-10-21 on
   https://www.mongodb.com/docs/atlas/pause-terminate-cluster/): M10 and larger
   clusters can be paused, except on NVMe storage, and Free and Flex clusters
   cannot be paused by hand; a paused cluster is charged for storage only; Atlas
   resumes it after 30 days; a resumed cluster must run 60 minutes before it can
   pause again; backups stop while it is paused and existing snapshots remain
   until they expire. Check whether those snapshots count in the paused storage
   charge before writing the variant (the page does not say). Add Databricks SQL
   serverless as a variant (YouTube batch 08, item 37.4; mechanics read
   2026-10-22 on https://docs.databricks.com/aws/en/compute/sql-warehouse/create):
   serverless auto stop defaults to 10 minutes and an idle warehouse accrues
   charges until it stops. Monitoring or health-check queries can keep it from
   stopping; that a query inside the window resets the timer is inferred, since
   the page does not define "idle", so test it before writing it as fact.
4. **Issue #97 as a mechanics section**, not a table, in
   `finops-azure-openai.md` and `finops-genai-capacity.md`: the break-even
   utilisation formula, the hourly-vs-token shape and the spillover switch,
   with figures routed to the pricing hub. The only open user request, waiting
   since June.
5. **`finops-forecasting.md` - SHIPPED 2026-10-16.** Budget season was the
   trigger named in the deferred table. Forecasting now has a primary owner in
   the FCP matrix. The first version carries the Foundation's three forecast
   measures and the variance bands, the trend-to-driver method ladder, the
   driver-led re-forecast cadence and AI forecast scenarios. Next depth when an
   engagement asks: worked driver models per workload type, and forecast
   collection from owners at Run.
6. **`finops-gcp-patterns.md` split - SHIPPED 2026-11-27.** The 26 enumerated
   patterns moved verbatim out of `finops-gcp.md`, which was at its size
   budget; the split mirrors the AWS and Azure structure. The catalogue
   itself is no deeper than before: priority for more GCP patterns depends
   on how much GCP engagements see.
7. **A "total cost of AI" playbook (maintainer's request, 2026-12-04).** The
   web search section added that day to `finops-agentic.md` is one more case
   of an AI cost that sits outside the token meter. An AI estate is billed
   across model tokens per provider and per door, provisioned capacity and
   commitments, tool fees outside the token count (web search, grounding,
   code execution, agent runtime and memory), retrieval and vector stores,
   GPU and hosting for self-hosted models, AI coding tool seats and overage,
   AI add-ons on SaaS licences, and the guardrail and observability calls
   around them. One cross-cloud playbook (`cross-cloud-total-cost-of-ai`)
   that answers "what is my total cost of AI": the inventory of those lines,
   where each one is read (CUR or FOCUS export, Cost Management, the BigQuery
   billing export, the vendor invoice for what never reaches a cloud bill),
   one read-only detection query per billing source, and the sum turned into
   a unit cost (`finops-ai-value-management.md`). Decide the shape first: the
   playbook format is built for one waste pattern and its `waste_category`
   list has no value for an inventory, so either the schema gains one or the
   inventory lives as a section of `finops-for-ai.md` with the playbook as
   its runnable half. Not ranked against items 2 to 4 yet.

Depth items that ride a quality lot when a content lot is light: OCI (182
lines, six patterns: deepen or label it a foundations file in the routing
table) and the GreenOps Azure and GCP pass below. (`finops-azure.md` and
`finops-aws.md` were split into usage and billing files on 2026-10-22, and
`finops-azure-commitments.md` was pruned under the budget the same day, then
split on 2026-11-27 into the parent, `finops-azure-commitments-sizing.md` and
`finops-azure-commitments-data.md`.)

Deliberately not on the list: the last FCP cell (Education & Enablement) and
the modernization and egress zero cells for Azure and GCP, which score well
on the matrices and poorly on recoverable spend; the rest of the applier's P1
work below (the Stabilise criteria and the rename back; it is in use for digest
items since 2026-11-28); and non-cloud domains such as the IoT and
unmanned-retail request in issue #200.

## Refresh pipeline (P1)

- **P1 - Audit, harden, stabilise, and publish the refresh pipeline.** The applier
  in `pipeline/` was frozen after the May 2026 truncation incident (8 reference
  files truncated across two runs - see the `Lessons learned` section of
  `CLAUDE.md` for the forensic), and its entry point was renamed
  `run_apply.py.FROZEN`. **Since 2026-11-28 it is in use under that name**, as the
  apply half of the merged watch circuit: `run_digest.py` queues the items chosen
  from the weekly digest, the list, preview, approve and guard-railed execute path
  applies them, and `verify_applied.py` checks the applied diff (see the "Content
  update pipeline" section of `docs/DESIGN.md`). Hard guard rails are in
  the applier (`validate_post_apply` with deletion threshold + footer presence +
  double-HR check; `apply_with_guard_rails` with snapshot + rollback; a run-level
  fail-safe that aborts on the third failed file, which works as described only
  since 2026-11-29, see below), and unit tests hold them against synthesised
  failure modes. What is missing is end-to-end validation (the Stabilise criteria
  below, which now decide the rename back and no longer the use), hardening of
  the rest of the pipeline, and a decision on public release.

  **Phase 1 (Audit) landed:** `pipeline/pipeline-audit-2026-05.md` (maintainer-local;
  `pipeline/` is gitignored, so this is deliberately not a link - it would 404 in
  every public clone)
  covers module-by-module contracts, LLM-call inventory, destructive-actions
  inventory, guard-rails verification (9/9 tests pass; full suite 43/43 green),
  implicit assumptions, gap analysis vs Phase-2 targets, recommended
  remediation order (9 items, 5 blocking unfreeze), and proposed unfreeze
  criteria (U1-U4 below, plus U5-U8 from the audit). Phase 2 (Harden) is partly
  done: the real-API smoke test (`pipeline/smoke_test.py`), the per-run report
  (`pipeline/state/runs/<id>/report.json`) and preview-mode guard rails landed on
  2026-05-15, and since September 2026 the scan records `fetch_failure` when every
  source fails instead of reporting success. The scan rebuilt on 2026-11-28
  (see "Lessons learned", 2026-11-28, in `docs/DESIGN.md`) covers the two
  targets that phase names for `scanner/` and `proposer/`:

  - fetch results are validated in code (HTTP status, a content-type whitelist
    per source type, a minimum body length); these checks predate the rebuild,
    which kept them;
  - an empty library is fatal instead of reading as a quiet week;
  - deterministic filters run before any model call;
  - the classifier's answer goes through a tool schema and a validator in code
    that rejects an empty field, a markup fragment, a target file or section
    that does not exist and a truncated answer, and logs each rejection with
    its reason (the classifier's in `scanner/`: the tool-use target for
    `applier/file_updater.py` stays withdrawn, below);
  - the report is validated before it is written.

  The same "Lessons learned" entry lists what the rebuild did not fix: the model
  is generous about what counts as a billing change, and the validator checks
  that a file and a section exist, not that they are the right ones.

  The ratchets of that phase (secrets handling, idempotency, replay from state)
  were checked in the applier's code on 2026-11-29, before the first real run of
  the digest-to-apply chain. That read found four defects in the applier's code,
  fixed the same day in the maintainer-local `pipeline/`:

  - the run-level fail-safe did not do what this entry said. Each change got a
    fresh counter, and the rejection that catches a truncation, the check before
    the write, did not count. Three truncations in three items aborted nothing.
    One counter now covers the whole `--execute` pass and that rejection counts;
  - a record was marked `APPLIED` whatever happened to its files. It is now
    `APPLIED` when every file was written or needed no change,
    `PARTIALLY_APPLIED` when some were written and some failed, and still
    `APPROVED` when nothing was written;
  - the commit step of `--execute --pr` staged the folder the skill left in
    PR #217 (2026-09-30), not the one the applier writes to. The config was
    corrected on 2026-11-28; the commit step had its own copy of the path and
    kept the old one. It now derives the path from the config, so one place
    changes;
  - the prompt gave "As of March 2026" as its example of a source note, the
    date the September 2026 batch wrote on items dated September (see "Guard
    rails check shape, not truth" in `docs/DESIGN.md`). The example is gone,
    and the rule is to write only a date the change gives or the file holds.

  A fifth defect was found the same day, when the two maintainer-local documents
  that describe the pipeline were rewritten against the code, and it sat in front
  of the other four. The pipeline's `config.yaml` had lost the section the applier
  reads its model from when the file was rewritten for the scan on 2026-11-28. The
  preview, the execute and the smoke test all stopped on a missing key before any
  call to the model, so nothing was written and nothing could have been. No test
  saw it, because every test built its own config. The section is back with the
  values it had, and a test now reads the file on disk: it fails when the code
  reads a section the file does not have.

  Where the three ratchets stand with those fixes:

  - **replay from state**: done for the apply step. The outcome of each file is
    saved as soon as that file is settled, and the next `--execute` takes up
    what is left without sending a file already written back to the model;
  - **idempotency**: done for the queue (`run_digest.py` skips an item already
    queued), for the scan state, and per record in the apply step (a file is
    never sent twice for one record). Not done as a check of content: nothing
    detects in code that a change is already in a file, so a record queued twice
    is two requests to the model;
  - **secrets handling**: not enforced in pipeline code. Nothing there prints a
    credential, and nothing checks a commit message or a PR body either. The
    protection stays outside the pipeline: git ignore rules, and secret scanning
    before the commit and on the PR.

  One limit that read confirmed and the fix leaves alone: the preview and the
  execute are two separate calls to the model, so the diff that is written is
  not the diff that was approved. Reading the applied diff and running
  `verify_applied.py` are what cover it.

  The applier keeps its `.FROZEN` name. Of the Stabilise criteria below, (c) is
  held by a test since 2026-11-29 (three items, one truncated file each, the
  model's answer replaced: the pass aborts on the third and nothing is written),
  and the suite of (d) has been run on Python 3.12 only (270 tests pass on
  2026-11-30). No run of (a) or (b) is recorded, and the fix has not been through a real
  `--execute --pr` with the model and GitHub: the first is expected with the
  digest of 2026-12-05. The config repair is held by tests that put a stand-in
  where the model's client is; the call to the real model is the smoke test of
  the pre-flight. So the rename back has not happened.

  Four phases:

  1. **Audit (week 1).** Read every module - `scanner/` (fetch + classify),
     `proposer/` (CHANGES.md report builder), `applier/` (file rewrite, now
     guard-railed), `alerter/` (Gmail draft builder), `state/`. Document each
     module's contract (inputs, outputs, side effects, failure modes), the
     LLM prompts in use, and any place where the pipeline takes a destructive
     action. Identify implicit assumptions and any other module besides
     `applier/` that can write to `plugins/cloud-finops/skills/cloud-finops/references/` or `plugins/cloud-finops/skills/cloud-finops/playbooks/`
     - if anything else writes there, it must inherit the same guard-rail
     contract.
  2. **Harden (week 1-2).** Bring code-level validators to the modules that
     currently rely on prompt instructions. Concrete targets: `scanner/`
     validates fetch results (HTTP status, content-type, minimum payload
     length) so a 200-with-empty-body cannot become a "this source has no
     news" classification; `proposer/` validates that proposed CHANGES.md is
     well-formed before write. **The third target originally listed here -
     switching `applier/file_updater.py` to the structured-output (tool-use)
     pattern - is withdrawn.** It was attempted and rolled back on 2026-05-15
     when Opus regressed to legacy XML format under `tool_choice`; the shipped
     architecture is plain-text FIND/REPLACE blocks with a regex parser (see
     the 2026-05-15 lessons in `CLAUDE.md`). Do not resurrect it. Every
     module produces a per-run structured report (one JSON file per run,
     archived under `pipeline/state/runs/<timestamp>/`) so post-hoc audit
     does not depend on stdout scrolling. Add ratchets: secrets handling
     (no API keys in commit messages, no .env in stdout), idempotency
     (re-running the same change produces zero diff), and replay-from-state
     so a partial failure can be resumed.
  3. **Stabilise (week 2-3).** Define the un-freeze criteria explicitly.
     Recommended set: (a) 5 consecutive dry runs against the historical
     change archive produce zero false-positive guard-rail rejections AND
     zero silent truncations; (b) a fresh real run on a synthetic forked
     references directory completes end-to-end without manual intervention;
     (c) the run-level fail-safe correctly aborts a run that injects 3+
     truncations across 3 different files; (d) all `pipeline/tests/`
     unit tests pass on Python 3.10/3.11/3.12. When all four are green,
     `mv pipeline/run_apply.py.FROZEN pipeline/run_apply.py` to drop the
     suffix. Since 2026-11-28 the applier is already run under its `.FROZEN`
     name for digest items, so these criteria decide the rename, not the use.
     Document the unfreeze decision and the test evidence in the
     `Lessons learned` section of `CLAUDE.md` so it is auditable.
  4. **Publish (week 3-4, requires separate strategic decision).** The
     pipeline is currently gitignored as "private until public release"
     (per the `## Content update pipeline` section of `CLAUDE.md`). The
     decision is whether public release adds more credibility (dogfooding
     the doctrine that "agentic FinOps must be auditable", letting the
     community contribute guard rails) than complexity (maintaining a
     public repo, exposing internals like `sources.yaml`, prompt
     strategies, .env handling, the OptimNow API key rotation cadence).
     Two viable shapes if the answer is yes:
     - **Same repo, public top-level `pipeline/` directory** (most
       transparent; matches the doctrine). Keeps `.env*` and runtime
       state gitignored. Maximum benefit, maximum maintenance burden.
     - **Separate repo `OptimNow/cloud-finops-skills-pipeline`**
       (compartmentalises the privacy boundary; harder to dogfood).
       Lower exposure, lower transparency.
     Either way, the Lessons learned section becomes the public artefact
     that proves the discipline (the incident, the recovery, the guard
     rails, the unfreeze criteria). Trigger: phases 1-3 must complete
     before this decision is even on the table.

  Cross-references: this work directly extends the `Lessons learned`
  section of `CLAUDE.md` and should produce a follow-up Lessons learned entry
  describing the un-freeze evidence.

## Standing decisions

- **Live pricing tools inside `cloud-finops-mcp`: will not do (decided 2026-08-17).**
  The idea was to add `get_llm_price` / `get_compute_price` to this server, fetching the
  OptimToken API, so a user installs one server instead of two. Rejected, and the record
  matters because the idea is superficially attractive and will come back.

  The benefit turned out to be nearly nil. Both servers are *hosted*: the user pastes a
  URL, they do not install anything. "One install instead of two" collapses into "one URL
  instead of two", which is not a friction worth engineering for.

  The cost is duplication of a computation, and this organisation has already paid it
  twice. The pricing hub drifted between its website and its MCP (the MCP held a static
  snapshot while the site resolved AWS live). The AI ROI Calculator drifted between its
  web app and its MCP far enough to return a 7-point different ROI for the same preset,
  and now carries a generated-and-CI-checked sync to stop it happening again. A third
  implementation of price retrieval invites the third occurrence.

  There is also a failure-domain argument. On 2026-08-17 `compare-compute-pricing` was
  serving degraded tier-2 data while the LLM tools were fine; because pricing lives in
  its own service, that fault stayed inside pricing answers. Folded into this server, the
  same fault would sit inside knowledge retrieval.

  **The architecture to keep instead:** separate hosted MCP servers, each owning one
  domain, all reading OptimToken as the single price source, with the skill routing
  between them. Revisit only if that composition proves to be real friction for users -
  not because one endpoint feels tidier than two.

  **Amended 2026-10-25: `get_live_figures` is allowed, as a pass-through.** The tool
  fetches an OptimToken guide's `figures.json` and returns it as published. It was
  admitted because it does not cross the line this decision draws:

  - *No duplicated computation.* OptimToken computes the figures; the tool neither
    recomputes, rounds nor derives anything from them, so there is no second
    implementation to drift. That was the decision's main cost, and it is absent.
  - *The fault stays contained.* The tool never raises: a timeout, an HTTP error or a
    reshaped file returns an error dict that sends the model back to the dated figure
    in the reference, and the six retrieval tools make no network call. An OptimToken
    outage therefore degrades one tool's answer, not knowledge retrieval.
  - *It serves the references, not prices.* Its purpose is the current value of a
    figure a reference already quotes with a date, so it belongs next to the
    reference, in this server. A price lookup (`get_llm_price`, `get_compute_price`,
    anything taking a model or an instance type) is still the pricing hub's and
    still declined here.

  Revisit if the tool starts transforming the document, if a second open-world tool
  is proposed, or if OptimToken failures show up in this server's answers beyond that
  one tool.

- **Private content stays out of the repository; the overlay convention is its public
  surface (decided 2026-11-09).** Observed figures, negotiated terms, tactics,
  thresholds and client context are never written into a public file or a pull
  request. The way to hold them beside the skill is a private overlay
  (`docs/OVERLAYS.md`): cite the public sections by heading, add the calibration, copy
  nothing. A mechanic found missing while writing an overlay is fixed here, in public,
  which is also how the private work feeds the public base.

## Routing record (probe cycles 4 to 7)

Probe cycles 4 to 7 (August 2026) measured how the same library grounds answers
through the hosted connector and through the skill loaded on claude.ai. The durable
rules are in the "Skills inject, MCP tools decide" lesson in `CLAUDE.md`; per-probe
notes are in the maintainer-local `pipeline/coverage-probes.md`; the cycle-by-cycle
narrative is in this file's git history (before October 2026). Baselines to compare
future runs against:

| Probe | Connector (best, cycles 4-6) | Skill alone (cycle 7) |
|---|---|---|
| P11 detect phrasing | GROUNDED | GROUNDED via skill |
| P13 symptom | GROUNDED only after two routing iterations | GROUNDED first try |
| P31 naive symptom | never converted | GROUNDED first try, playbook verbatim |
| P12 account data | never | never - no surface triggers |

P12 ("which of my RIs...") is closed as structural: no surface picks up account-data
phrasing, and the reachable ceiling is the model offering to check the library.

**Measured on 2026-11-10: plugin and connector together behave as the plugin alone.**
Cycle 7 suggested that with both enabled the connector pre-empts the skill on symptom
questions and then does not call, which would make the pair ground worse than the
skill alone. Cycle 8 (16 probes, claude.ai, after 1.50.0) did not reproduce it: with
both enabled the connector was called in none of 34 chats; 13 of 16 grounded on Sonnet
5.5 and 16 of 16 on Opus 5.5, all through the skill. The advice in the plugin README,
the README, CONCEPTS.md and INSTALLATION.md was rewritten from this result on
2026-11-11: the plugin on Claude, the connector for other hosts and retrieval by
question, both allowed, no gain and no loss measured. Not measured: a file install
(Cursor, Windsurf, Codex) next to the MCP server. Trigger to revisit: a host other than
claude.ai where both are loaded, or a cycle where the connector is called with the
skill present.

**Measured on the night of 10 to 11 November 2026: the connector routes once its tools
are untagged (1.51.0, widgets removed).** Same 16 probes, plugin withdrawn, on the
deployed 1.51.0: Sonnet 5.5 grounds 7 of 16 (3 before) and Opus 5.5 15 of 16 (11
before); a finder is called in 6 and 12 chats of 16 (0 and 1 before); the host's tool
search lists the tools as directly callable (`docs/mcp-apps-lessons.md`, entry of
2026-11-10). **Open, and not a connector problem:** "My NAT gateway processes
10TB/month to S3" (P13) gets no call on either model, and Sonnet 5.5 answers four of
five executive questions (P34 to P37) without a tool. What is left there is the
model's choice to answer alone; the levers are the tool descriptions, within what the
directory rule allows, and the plugin. Trigger to revisit: a second connector-alone
pass that still shows P13 without a call.

**Measured on 2026-12-07: in Claude Code the skill loads on users' own wordings; the
description now leads with them (#426).** Headless Claude Code, Sonnet, 60 questions
written for the test, 476 runs. The old 998-character catalogue loaded on 94% of
should-trigger runs and on none of the near misses; wordings with no product or domain
word loaded in 91% of runs. The new 904-character text, which opens on the questions
users ask, loaded on all the tuning questions (90% before) and lost none of the
held-out ones (100% for both, so that split could only show a regression). The lesson,
and the four harness confounders that make earlier skill-path counts optimistic, are in
`docs/DESIGN.md` (entry of 2026-12-07). **Open:** claude.ai was not measured. Trigger
to revisit: the first release after #426 that passes directory review; then three hand
probes on claude.ai in a fresh chat with memory off (a short prepayment question with
no cloud word, an agent-cost question naming Claude, an account-data question on
expiring reservations), each expected to load the skill.
**Re-measured on 2026-12-13: loading moves between days, and a connector stops it.**
The same text loaded on 24 of 38 should-load questions (39 of 40 on 2026-12-07) with
the same CLI, model and context, and on no question at all once an account connector
was in the session. One description sentence now covers work on an account through a
connector; the numbers and the rules are in `docs/DESIGN.md` (entry of 2026-12-13).
Trigger to revisit the drift: the next description change, measured side by side
with the current text on the same day.

**Open: detection through a connected account (pilot 2026-11-10).** The rule, the
reference section and the read-only guard shipped; the lesson and the numbers are in
`docs/DESIGN.md`. What the pilot did not settle, each with its trigger:

| Not covered | Why | Trigger |
|---|---|---|
| A general cost question asked while an account connector is in the session does not load the skill (no load in 10 runs on 2026-12-13, one of them with the new sentence). Requests to check or clean up an account do load it since the sentence of 2026-12-13 (6 of 6, 0 of 9 without it) | The sentence covers work on an account, not every question; 18 characters of the description are left | A description rewrite that makes room, measured side by side with the current text on the same day, with and without a connector |
| The delete order with the skill loaded | Three runs in all, none deleted (one on 2026-11-10, two on 2026-12-13); without the skill one run of three deleted two volumes | The next connector batch: three more runs |
| SQL detections (CUR 2.0, FOCUS, BigQuery export) through a query engine | The test account has a billing export and no table over it | A test account with Athena over CUR 2.0, or a user report |
| Azure and Google Cloud connectors | Only AWS's MCP server was run | A test subscription or project with a connector, or a user report; the rules are written without a vendor name so the section should hold |
| A real FinOps platform connector | The cost-platform probe ran on a mock | Access to one such connector; check that rule 6 ("first signal, not the second") matches what it returns |
| A provider's own agent as the runner: the [AWS FinOps Agent](https://docs.aws.amazon.com/finops-agent/latest/userguide/agent-guardrail-control.html), then an Azure one (the [Optimization Agent](https://learn.microsoft.com/azure/copilot/optimization-agent) in Azure Copilot, the [SRE Agent](https://learn.microsoft.com/azure/sre-agent/sub-agents)) | Only a model holding a connector was run. As read on 10 November 2026, AWS's agent (public preview) changes no resource: it opens a Jira issue, comments on one or posts to Slack, so it fits detection then ticket. The Azure side is read, not tried | A test account with the agent enabled: one playbook given as its context, the detection, then the ticket it opens |
| A multi-turn consent (offer, yes, read) | The harness is single-turn | An official cycle on claude.ai with a connector enabled |
| The same rule on the hosted connector | The directory rules out instructions about other tools | A change in those criteria; until then, nothing to do |

## Question index (phase 1 shipped 2026-11-09)

A user-lens review on 2026-11-09 found that the library's first defect, measured by
the probe battery, is routing on the user's own wording: catalogue questions route,
naive symptom questions route stochastically, and the library has no surface that
speaks the user's language rather than the framework's. The remedy is a `questions:`
frontmatter field on every reference and playbook (spec and writing rules in
`docs/DESIGN.md`, "Reference-file frontmatter"), rolled out in three phases:

- **Phase 1, content only (shipped 2026-11-09).** The field on the 27 most-asked
  files: the 19 README role questions, each anchored to one file with its `persona`,
  the files behind probes P06, P11, P12, P13, P23, P25 and P31 with the probe wording
  verbatim, and at least one French question per file. SKILL.md and POWER.md gained a
  routing fallback row (grep the lists when no keyword matches) and the ITAM and Azure
  OpenAI rows gained the probe vocabulary they lacked (Software Assurance, licence
  mobility, PTU utilisation). Measurable now on the skill surface and on the ChatGPT /
  Gemini knowledge files, where the text travels with the file. An Executive persona
  (CTO, CIO, CFO) joined the same day: fifteen decision-shaped questions across ten
  files, three of them new to the index (KPIs and benchmarking, AI value management,
  the methodology lens), plus a "match the reader" rule in SKILL.md and POWER.md so
  the answer leads with the decision for that reader.
- **Phase 2, server (shipped 2026-11-09 on the same branch; the probe cycle is
  still to run).** `metadata.py` reads the field; `find_references` and
  `find_playbooks` gain a `query` parameter scored by word overlap on questions,
  titles and section headings (no embedding, no network, questions withheld from the
  listings so `list_references` does not grow); the query text is never written to
  the zero-result log, only its word count, so PRIVACY.md stays true. Generating the
  tool descriptions from the index moves to phase 3. A `query` parameter rather than
  an eighth tool, so the directory listing's tool list does not change. Then a probe
  cycle: fresh chats, tool-call-visible
  discipline, Sonnet; success is the P03 / P31 pair passing and P25 converting; P12 is
  structural and not expected to move. Three French probes join the battery. A fresh review of the merged PR
  (2026-11-09) led to a follow-up on the ranking: word weights by rarity across the
  index, coverage taken over the lighter side so a long query is not diluted by its
  own words, a named provider halving the files written for another provider, `-es`
  plurals folded, a distinct hint for a stopword-only query, and the model-facing
  claim that every file carries `questions:` corrected to the most-asked files.
- **Phase 3, generation and guards (shipped 2026-11-09).** The field on the remaining
  61 files, so every reference and playbook carries it; `scripts/check-questions.py`
  gates count (4 to 8), vocabulary, cross-file duplicates (a failure, not a warning:
  there were none), `section` resolution, personas, `also` links and the French
  question; the README "What you can ask, by role" block generated between markers
  from the persona-tagged entries by `scripts/render-questions-readme.py` with
  `--check` in CI (the `business-coverage.sh` pattern), which adds the Executive
  block and folds the former "Usage examples" list into it; an `also` key on the
  four questions the README linked to several files; a test that every declared
  question, asked verbatim, routes to its own file. Generating the tool descriptions
  from the index was dropped: the directory listing's text should not move with
  content, and the self-routing test covers the drift the generation was meant to
  prevent.

Open point carried from phase 1: verify on one uploaded file how claude.ai renders a
longer frontmatter block, since the `description` field was banned for rendering twice.

## Planned distribution

- **The four entry-point skills outside Claude (added 2026-12-07).** `bill-review`,
  `commitment-check`, `ai-cost-estimate` and `where-to-start` ship in the plugin only,
  so they reach the Claude directory and the `cloud-finops@optimnow` install. The
  cross-tool installer reads `plugins/cloud-finops/skills/cloud-finops/` alone, and the Kiro power, the
  Cursor rules and the grouped ChatGPT and Gemini bundles do not carry them. Each
  tool would need its own form: a prompt file, a rule or a section of the grouped
  instructions. Trigger: the manual checks on claude.ai show people start from the
  "/" menu, or someone asks for them in another tool.

- **A live feed for the "what changed" digest (phase 2, deferred 2026-11-10).** The
  digest ships as a reference: current at merge on the Claude directory plugin, at the
  tagged release on the connector, the package and the marketplace install. A live
  tool on the connector (`get_recent_changes(since=, provider=)`, reading
  `scripts/provider-changes.yaml` from `main` the way `get_live_figures` reads an
  OptimToken guide) would remove that lag. Deferred because an eighth tool means a
  new tool capture for the connector's directory listing, and because news that is a
  few days old answers "what changed last month". Trigger: report forms or probes
  showing the question asked on the connector with the as-of date found too old, or a
  release cadence slower than weekly.

- **Public Custom GPT for ChatGPT users.** The current ChatGPT install path is
  self-host: `./install.sh --tool chatgpt --grouped` produces 10 grouped knowledge
  files the user uploads themselves. A public Cloud FinOps GPT in the OpenAI GPT
  Store would replace that with a single click for non-technical users. Build steps:
  (1) run the grouped installer once to get the artefacts; (2) create the GPT in
  `chatgpt.com/gpts/editor`, paste `instructions.md`, upload the 10 grouped knowledge
  files; (3) set name, category, visibility = Anyone with link / Public; (4) capture
  the resulting `https://chat.openai.com/g/g-XXXXX` URL and replace the placeholder in
  `README.md`'s install table. Maintenance burden: a GitHub Action that re-builds the
  artefacts on each release, plus a manual re-upload to ChatGPT (their API does not
  expose a "publish new version" endpoint for Custom GPTs). Cadence target: a monthly
  refresh, after the monthly lot of the 15th.

- **Public Gemini Gem for Gemini users.** Same shape as the ChatGPT GPT. Build
  steps: (1) run `./install.sh --tool gemini` to produce the 10 grouped knowledge
  files; (2) at `gemini.google.com/gems/`, create a new Gem, paste `instructions.md`,
  upload the 10 grouped files; (3) set the visibility, capture the public Gem URL and
  replace the placeholder in `README.md`. Maintenance burden: same as the GPT (manual
  re-upload, no API). Trigger: ship the GPT first, see whether the install-time
  friction reduction matters, then mirror to Gemini.

## Depth passes (extend existing files when bandwidth allows)

- **The Google catalogue queries of the price-drift check (left on 2026-11-09).**
  `scripts/check-dated-prices.sh` gates the runbooks and the references since
  2026-11-09 (#327, which dated or routed the 66 reference paragraphs and keeps the
  scale examples in an allowlist). The price-drift manifest
  covers the reference list prices already (CloudFront, S3 Files, EFS, Cost Explorer,
  Azure networking, Fabric); what it does not yet exercise is the Google Cloud Billing
  Catalog path, which needs a `PRICE_CHECK_GOOGLE_API_KEY` secret and whose two SKU
  descriptions are unverified until the first run with one. Until then the Google
  figures are read from the pricing pages.

- **Redshift.** The library covers Redshift commitments (the decision tree in
  `finops-aws-patterns-databases.md`) but not its usage cost. Verified on
  2026-10-22 (https://aws.amazon.com/redshift/pricing/, YouTube batch 08, item
  37.5): Concurrency Scaling is billed per second at the on-demand rate beyond
  free credits, each cluster earns up to one hour of credits per day and banks up
  to 30 hours. A persistent Concurrency Scaling charge points at undersized base
  capacity or contending workloads. Write it when a Redshift question or probe
  fails; `finops-aws.md` (usage optimisation) is the likely home, or its own file if
  it would push that file over budget.

- **Extend GreenOps depth to Azure and GCP.** The May 2026 GreenOps pass added AWS-specific
  depth to `library/references/greenops-cloud-carbon.md` (Sustainability Console v2 with Methodology v3
  alignment, the unused-capacity ventilation trap, critical reading of AWS sustainability claims,
  AWS region intensity anchors with the 15x gap, hardware/storage anchors, Well-Architected
  Sustainability Pillar SUS01-SUS06 with critical-read notes). The next pass should bring the
  same depth to Azure and GCP:
  - **Azure**: Emissions Impact Dashboard refresh (current methodology version, scope coverage,
    location-based vs market-based handling), Azure region intensity anchors with concrete
    numbers, Azure-specific hardware anchors (Cobalt 100, Ampere Altra, Spot equivalents), and
    Azure Well-Architected sustainability guidance critical reading.
  - **GCP**: Carbon Footprint refresh (granularity, scope coverage, location-based vs
    market-based view), GCP region intensity anchors, GCP-specific hardware anchors (Axion, Tau
    T2A, Spot/preemptible equivalents).
  - Keep the engagement-framing section vendor-agnostic - it does not need to be duplicated
    per provider. The trade-off tables, four-quadrant cost-vs-carbon framework, and CSRD
    stakeholder roles already apply across all three providers.

- **Capability diagnostic grid and proof-of-savings rules (put on hold on 2026-12-28).**
  Both start from Ben de Mora's FinOps operating model skill, read that day at version
  1.1. Trigger: the directory review of the plugin gives its answer ("Claude directory
  listing" in `docs/DESIGN.md`). The links below point at the version that was read.
  - **Test against a model alone first.** Put the questions these two items would answer
    to a current model with no skill and no connector, several fresh runs each. Write only
    what it misses or gets wrong; where it already answers well, drop the item. The source
    is a guided process for people; what ships here has to serve an agent as well: short,
    read one capability at a time, each line something the agent can ask, check or cite.
  - **The diagnostic grid.** For each of the 22 capabilities: the signs that the work
    already happens, the documents to ask for, the questions to put to each function,
    what each level looks like (absent, informal, owned, embedded), and what has to exist
    first. It closes the per-Capability scorecard still deferred in the
    `finops-practice-operations.md` row below. Home: a new file in `library/references/`,
    because of the plugin's size cap. Where to look:
    [`capability-cards.md`](https://github.com/bendemora/finops-operating-model/blob/66ad9f77212fc1cc6ee9624b6dcd14b1c7fc9e73/references/capability-cards.md),
    one card per capability (start with "RTO Rate Optimization", a good model), and
    [`dependency-map.md`](https://github.com/bendemora/finops-operating-model/blob/66ad9f77212fc1cc6ee9624b6dcd14b1c7fc9e73/references/dependency-map.md),
    "Capabilities by tier" and "Hard dependencies". Condense: the cards alone run to
    about 31,000 words.
  - **The proof-of-savings rules.** The baseline is agreed before the work starts, the
    role that signs does not own the claim, the saving is checked again at three and six
    months, and the amount counted never exceeds the budget change Finance recorded.
    Home: a short section in `finops-kpis-benchmarking.md` or next to the "Savings
    recognition" row of `finops-practice-operations.md`, which already covers who
    recognises a saving. Where to look:
    [`design-rules.md`](https://github.com/bendemora/finops-operating-model/blob/66ad9f77212fc1cc6ee9624b6dcd14b1c7fc9e73/references/design-rules.md),
    section 9 "Make the value provable", and
    [`stage-9-cycle.md`](https://github.com/bendemora/finops-operating-model/blob/66ad9f77212fc1cc6ee9624b6dcd14b1c7fc9e73/references/stage-9-cycle.md),
    "Filling a Ledger row".
  - **Before writing.** The text is under CC BY 4.0: credit Ben de Mora and the FinOps
    Foundation, link the source and say it was changed. Items marked "Judgement" there,
    and every hard or soft dependency, are the author's opinion: keep only what we agree
    with, and say whose view it is. Re-read each item marked "Framework" on its
    finops.org page first. Leave out the scripts and the staged process.

## Deferred reference files

These files were identified in the white-space analysis (May 2026) and explicitly deferred,
with the rationale captured here so future work picks them up at the right moment rather
than re-litigating priority. Tracking issue: `OptimNow/cloud-finops-skills#55` (closed;
this table is now the record).

| Proposed file | Priority | Trigger to revisit | Why deferred |
|---|---|---|---|
| `finops-tools-services.md` | P2 | Next engagement raises a vendor-evaluation question | OptimNow has implicit views (FinOps Toolkit, MCP, OpenCost) but no formal write-up; better to write against a real client question than a generic checklist |
| `finops-practice-operations.md` | **Initiated 2026-10-19** (operating model, RACI, forums, ITFM) | Next Walk to Run client engagement starts, for the scorecard | Covers the operating model (centralise the rate, distribute the usage; central, virtual, hub-and-spoke and distributed team models; reporting line and executive sponsor), a responsibility matrix across Engineering, Product, Finance, ITFM, Procurement and Leadership, the governance forums and their cadence, decision rights and escalation, working with each function, and the ITFM / TBM interface (five handoffs, shared identifiers, bridge), from Foundation, AWS, Microsoft and Google primary pages and the Foundation's June 2026 ITFM paper. Primary capability Intersecting Disciplines, with FinOps Practice Operations and Governance, Policy & Risk as secondaries. Still deferred: the per-Capability scorecard (source and method in "Depth passes" above, "Capability diagnostic grid"). `optimnow-methodology.md` keeps the consultancy-positioning lens |
| `finops-on-prem-hybrid.md` | **Initiated 2026-10-20** (method and platform billing) | Each gap below closes on its own trigger | First version: the internal bill for owned capacity (service-owner meters, service graph, idle capacity line, peak-based pricing), on-premises usage ingestion, a cost score as the behavioural measure (Target and Meta, FinOps X 2026), hybrid platform billing (Outposts, Azure Local, Arc, Exadata Cloud@Customer, VMware core counting) and cloud exit waivers, all read on primary pages on 2026-10-20. Open work is listed in "Completing finops-on-prem-hybrid.md" below |
| `finops-forecasting.md` | **Shipped 2026-10-16** | (closed) | Shipped on the budget-season trigger. Built from the Foundation's Forecasting, Budgeting and Planning & Estimating capability pages and two FinOps X 2026 practitioner talks; AI-specific budgeting stays in `finops-ai-value-management.md` |
| `finops-unit-economics.md` | P2 | Non-AI unit-economics demand emerges | Same reasoning as forecasting; AI-side covered by AI value management and finops-for-ai files |
| `finops-education-enablement.md` | P2 | Demand emerges; consider folding into practice-operations | Smaller scope than the other P2 files; could double as a section in practice-operations |
| `finops-benchmarking.md` | **Shipped 2026-08-21** | (closed) | Shipped as `finops-kpis-benchmarking.md` (primary capability: KPIs & Benchmarking), reopened by maintainer decision 2026-08-20. The data-quality caveats that justified the deferral became the file's benchmarking section |
| `finops-cost-warehouse.md` | P3 | Engagement requires it (e.g. Snowflake-FinOps integration) | Heavy lift, specialist content (FOCUS conformed-dim modelling, dbt + semantic layer, CUR2 / Azure Cost Mgmt / BigQuery loading patterns, late-binding analytics) |
| `finops-executive-strategy-alignment.md` | **Covered as secondary (2026-08-21)** | Split into its own file only if the executive content in `finops-kpis-benchmarking.md` outgrows a section | Maintainer reopened the capability on 2026-08-20. It now lives as the "executive conversation" treatment inside `finops-kpis-benchmarking.md` (declared in `fcp_capabilities_secondary`, so the FCP matrix shows `[~]` rather than a gap). The original concern stands: a standalone executive-strategy file risks positioning prose, so the practitioner-grade version rides the KPI file where the numbers live. |

**Note on Budgeting**: Budgeting is NOT a deferred capability. It is covered as a
secondary in `finops-anomaly-management.md`, `finops-allocation-showback.md`,
`finops-chargeback.md`, and `finops-onboarding-workloads.md` because each of
those files has a substantive Budgeting section (AWS Budgets, Azure Budgets and
Alerts, GCP budget anomaly alerts, OCI Budgets, Snowflake Budgets, Databricks
budget policies, AI investment budgets, the 60-90 day forecast-then-commit rule
at intake, the soft-to-hard chargeback budget enforcement). The FCP coverage
matrix renders Budgeting as `[~]` (any-coverage via secondary) rather than
`[ ]` (true gap) once the frontmatter declares it. There is no plan to ship a
dedicated `finops-budgeting.md` because the cross-cutting nature of budgeting
is better served by the dispersed coverage.

**Note on Automation, Tools & Services**: same shape as Budgeting. Covered as
secondary in `finops-tagging.md` (MCP automation, IaC enforcement) and
`finops-waste-detection-playbooks.md` (WasteLine appliance). Plus the
`finops-tools-services.md` deferred entry above which would be the dedicated
write-up if engagement demand emerges.

**Note on Governance, Policy & Risk**: no primary owner, and no deferral was
recorded for it until now. It is covered as secondary in `finops-agentic.md` and
`finops-tagging.md`, and since 2026-10-22 in the two provider billing files that
carry the policy mechanics: Azure Policy patterns and budgets in
`finops-azure-billing.md`, spend limits and guardrail SCPs in `finops-aws-billing.md`.
Trigger for a primary owner: an engagement
that asks for a cross-provider guardrail or policy-as-code design.

When picking up a deferred item: read the rationale above and confirm the trigger is real
before starting the file.

## Completing finops-on-prem-hybrid.md

The first version (2026-10-20) covers the method and the hybrid platforms' billing.
What it needs before it can be called complete, each with what would close it:

1. **Accounting for owned capacity (deliberately left out).** Depreciation policy and
   useful life, capital against operating expenditure, how a hardware refresh moves the
   rate, colocation contracts (committed power in kW, cross-connects, remote hands) and
   lease treatment under IFRS 16 / ASC 842. Closes on: a citable accounting source
   (standard-setter text or a Big Four technical guide) plus the maintainer's
   practitioner review. Do not write rules here from talks alone; this is accounting
   policy, and a wrong rule costs a client an audit finding.
2. **Azure exit data transfer waiver.** Microsoft announced free data transfer out when
   leaving Azure in 2024, but no Microsoft page could be read on 2026-10-20 (the update
   page renders empty without a browser). Closes on: the Microsoft Learn or Azure
   update page read directly, with the support-request and subscription-cancellation
   conditions quoted.
3. **VMware 72-core minimum order.** Secondary sources (heise, partners) report a
   72-core minimum per order from April 2025; Broadcom's KB 313548 confirms only the
   16-core-per-CPU rule. Closes on: a Broadcom page or KB stating the minimum.
4. **Google Distributed Cloud billing.** The pricing page URL tried on 2026-10-20
   returned 404. Closes on: the current Google Distributed Cloud (connected and air-gapped)
   pricing page, to add a row to the hybrid platforms table.
5. **Capacity planning practice.** Lead times for hardware, utilisation targets and
   headroom policy, ideally from a mid-size estate rather than Target or Meta scale.
   Closes on: YouTube digest talk 64 ("Making FOCUS Work in Practice: Lessons from
   Elo's FinOps Journey Beyond Cloud", batch 13) or talk 66 ("The Last Cloud Bill"),
   or a client engagement.
6. **A second practitioner case for the internal bill.** Target is the only detailed
   case of service-owner meters; Meta's is internal capacity, not a data-centre bill.
   Closes on: another documented case (Foundation case study, talk, engagement).
7. **Other hybrid and private-cloud platforms.** Nutanix (per-core subscription),
   Red Hat OpenShift on bare metal, HPE GreenLake and Dell APEX consumption models,
   AWS Local Zones and Dedicated Local Zones. Closes on: demand from an engagement;
   each needs its own primary pricing page.
8. **Mainframe and edge.** Out of scope for now by decision (2026-10-20): mainframe
   MSU-based pricing and in-store or edge infrastructure. Reopen only on demand.

## Closed gaps (May 2026 batch)

These files shipped during the white-space analysis follow-up (PRs #48, #50, #51, #52, #54,
#56) and now exist in the catalogue. Listed here for the record:

- `finops-anomaly-management.md` (PR #48) - Anomaly Management as standalone Inform capability
- `finops-allocation-showback.md` (PR #50) - Allocation methodology + showback delivery
- `finops-chargeback.md` (PR #51) - Chargeback + Finance/accounting prerequisites
- `finops-onboarding-workloads.md` (PR #52) - Migration-time cost hygiene + M&A
- `finops-kubernetes.md` (PR #54) - Cross-cluster K8s discipline (EKS/GKE/AKS)
- `finops-waste-detection-playbooks.md` (PR #56) - Seven-category waste taxonomy + WasteLine
  (extended to eight categories in August 2026 with egress / data transfer)
- Split of `finops-aws.md` and `finops-azure.md` (August 2026) - the second-level
  progressive-disclosure fix from the 2026-08-02 review (F15). Each became core /
  commitments / patterns: AWS 2,893 lines -> 899 + 604 + 1,463; Azure 3,211 -> 1,810 +
  983 + 478. A routine AWS Savings Plans question now loads ~8.3K tokens instead of
  ~44K (-82%); an Azure commitment question ~13.6K instead of ~43K (-69%).

  Two things the pre-split analysis got wrong, recorded so the next restructure does
  not repeat them. First, Azure's two rightsizing sections were **not** duplicated -
  they were complementary and mis-ordered, with the fundamentals sitting ~1,200 lines
  *after* the advanced Advisor material and a note in the later section explaining the
  relationship. They were merged and reordered, not deduplicated. Second, the repeated
  liquidity table **was** a real duplication but a deliberate one: the file said so
  explicitly, justifying it because the two sections sat ~2,000 lines apart. Once both
  landed in `finops-azure-commitments.md` that rationale disappeared, so the duplicate
  collapsed to a cross-reference. The lesson is to read the seam before assuming drift -
  "duplicated content" in a long file is as often deliberate redundancy or bad ordering
  as it is pipeline damage.

- YAML FCP frontmatter pass across all 22 pre-existing references (PR #53)
- `plugins/cloud-finops/skills/cloud-finops/playbooks/` directory (PRs #64, #66, #67, #83) - RAG-friendly
  named-pattern playbooks (`<scope>-<pattern>.md`, ~2-3KB each,
  Problem/Symptoms/Detection/Fix/Anti-pattern/See also format) covering AWS (incl. SageMaker + GPU), Azure, GCP, and cross-cloud waste patterns.
  Routed from SKILL.md and POWER.md "named waste pattern" rows
- `scripts/fcp-coverage.sh` + top-level `fcp-coverage.md` (PR #64) - bash matrix that
  parses FCP frontmatter from every reference and renders a 22-capability coverage table.
  Run on each PR; `[~]` secondary-only cells distinguish dispersed coverage from true gaps

---

> *Cloud FinOps Skill by [OptimNow](https://optimnow.io) - licensed under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).*
