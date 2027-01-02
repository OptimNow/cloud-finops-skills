# Changelog

What changed for the people who use the skill, the connector or the package, one
version at a time. Newest first. Each GitHub Release still carries the generated
commit list and the attached files; this page is the readable account.

Surfaces ship on different clocks. The **Claude directory plugin** reads the
repository, so content reaches it at merge. The **Claude Code marketplace install**
(`cloud-finops@optimnow`) is pinned by the version in `plugin.json`, so it moves at
each tagged release, as do the **hosted connector** at `mcp.optimnow.io` and the
**PyPI package**. The **installer** copies the repository as it is when you run it.
An "Unreleased" section, when there is one, lists what is merged to `main` and not
yet tagged.

## Unreleased

### New and corrected content

- **Weekly digest of 2 January 2027.** Two corrections: Bedrock Projects now also work on
  bedrock-runtime, in preview, so one project can replace a set of inference profiles; and
  CloudWatch's cheaper log class (now called Essentials) lowers ingestion cost only, not
  storage, for which the skill now gives the Intelligent Tiering setting. Two prices double
  in 2027: GPT-6.2 Astra Ultrafast on 1 March and Copilot's MAI Code 2 models on 17 May.
  Also new: OpenAI's Reserved Tier, who pays for Copilot Agent Merge, Kimi K3.2 Flash direct
  or on Bedrock, Oracle's continuous consumption discounts, and the three Oracle contracts
  named "Universal Credits". Provider pages read 2 January 2027.
- **Two Google Cloud corrections and one Microsoft date.** A cost query filtered on the
  "Vertex AI" service misses most partner models, which Google bills as services of their
  own. BigQuery principal-based assignments route a user to a reservation; they do not set a
  budget for that user, contrary to what the skill said. And from 1 March 2027
  Microsoft on-premises software takes one starting price whatever the agreement size, so a
  renewal after that date needs a new quote. Pages read 26 December 2026.
- **Weekly digest of 26 December 2026.** Claude Opus 5.6 and Sonnet 5.6 join the Anthropic
  tables at the 5.5 rates, with what still moves the bill: Sonnet's lower default effort,
  thinking that cannot be switched off, and Opus 5.6 fast mode on Google Cloud only. Claude
  Enterprise users should reload their November and December cost reports. DeepSeek Flash
  and V4-Pro now have separate ratios, Kimi's flagship is K3.1 Pro (level with Sonnet 5.6),
  and Gemini Helium joins the models with a cache-write charge from 12 January 2027. From
  January 2027 Dynamics 365 agents use Copilot Credits by task complexity and Power Apps
  Premium renews at a higher list price. Gemini Enterprise prepaid credits are in the table
  of balances that expire. Provider pages read 26 December 2026.
- **Three AWS points from the re:Invent 2026 talks.** An AWS AI budget counts usage before
  credits, refunds, tax and commitment discounts, so a sandbox paid by credits can be
  blocked while little is invoiced. Savings Plans Purchase Analyzer ignores purchases
  already queued. The AWS FinOps Agent is now described under its new name, AWS Ops Agent
  for FinOps, with its preview pricing. AWS pages read 26 December 2026.
- **Four billing points corrected after comparing answers with and without the skill.**
  AWS invoice units: the configuration in place at the end of the month decides that
  month's invoice (the skill said the next billing cycle), and units inherit the payer's
  payment method and terms (the skill said it could not confirm this). GitHub Copilot: a
  code review costs AI credits and, on private repositories, GitHub Actions minutes
  charged to the repository owner. Microsoft Fabric: pausing a capacity adds its accumulated
  overage to the Azure bill, and Microsoft's pages do not say that an active semantic
  model prevents the pause, as the skill did. Provider pages read 24 December 2026.
- **Three Azure points from the last talks of the YouTube queue (batch 51).** A new
  pattern in the Azure catalogue: on the Functions Premium plan an app scales out to the
  plan's maximum burst unless its own limit (`functionAppScaleLimit`) is set, and every
  instance it adds is billed while it runs; the pattern sizes that limit to what the
  database behind the app can sustain. The anomaly reference warns that Azure's native
  detector, trained on the previous 60 days, can learn a slow climb as normal (our
  reading of the documented model, labelled as such). The two Azure commitment files say that a savings plan does not lock its rates:
  current savings plan pricing applies whatever the purchase date (Microsoft Learn, read
  21 December 2026).
- **Eight updates from the provider pages of 12 to 19 December 2026.** Corrected: a
  SageMaker training plan can now take other resource types after purchase and be shared
  across accounts, and its owner pays for all of it; a Savings Plan or Reserved Instance
  scoped to a team still passes its unused part to the organisation in Prioritized mode,
  and only Restricted mode fences it; GitHub Copilot code review has a published cost
  ratio per effort level (1 : 6 : 40) and its default becomes Adaptive on 14 January
  2027; AWS cost data can arrive within 14 hours, with tags and Cost Categories a day
  behind. Added: in-place BigQuery edition upgrades (Preview), Bedrock attributes in Cost
  Category rules, the Databricks request-level cost table (Beta), and Claude Enterprise
  tags on chats and sessions outside projects (beta).
- **Two unit-cost bases are now stated.** The App Service playbook warns that
  consolidating apps onto one plan bills the compute to the plan, so per-app cost
  becomes an estimate (Microsoft Learn: billing stays at plan level even with per-app
  scaling). The on-premises rate card asks every per-TB storage rate to say whether it
  is raw, usable or effective capacity, and to be compared with the cloud's own billing
  basis (provisioned GB for most EBS volumes, data stored for gp3a and io2a).
- **The runbook on expiring prepaid AI credits describes the OpenRouter balance and burn
  without a command.** It names the two read-only endpoints (`/api/v1/credits` and
  `/api/v1/activity`), the management key they need, the fields to read and how to turn
  them into a balance and a daily burn, and links OpenRouter's API reference (read 15
  December 2026). The Claude directory's scan read the earlier commands as fetch-and-run.

- **Three updates from published sources.** The total cost of AI paragraph now carries
  the FinOps Foundation's two-step method (a fully loaded rate per delivery path, then a
  per-product total), in place of "a proposal under review". The Azure Advisor section
  and three Azure playbooks say that Advisor now lists unattached disks, empty App
  Service plans, not-provisioned ExpressRoute circuits and gateways with no connections
  as preview cost recommendations. The M&A inventory step now includes the AI estate:
  model-provider organisations and keys, coding tool seats, prepaid credits, data terms
  and self-hosted models.
- **Amazon Bedrock Gateway limits are described as a per-user stop, not a budget.** The
  anomaly reference says what the preview does and where it differs from the bill: it
  governs only its own path, counts spend at the published on-demand price, can be
  overdrawn and keeps its balances per Region (AWS documentation, read 18 December 2026).
- **Image and video generation get a line in AI unit economics.** They bill per image by
  resolution and step count, or as output tokens per image or per second of video, so the
  unit to track is cost per accepted asset, regenerations included.
- **Two FOCUS facts are brought up to date.** The validator's release v2.3.0 covers FOCUS
  1.4 and 1.5, and Pinecone is listed among the vendors with a native export (1.4,
  Enterprise plans).

### Where the content lives

- **The GreenOps and cloud carbon guide moves to the extended library.** The Claude plugin
  no longer bundles it, to stay within the directory's size limit. Nothing changes with the
  hosted connector, the PyPI package, the installer or the release zip. With the plugin
  alone, Claude reads the guide through the connector or from GitHub, and says so when it
  can do neither.

### For maintainers

- **The directory refused 1.60.0 on 15 December 2026**, for the same reason as its
  re-read of 1.59.0: it could not read seven commits of 12 to 16 November 2026 to
  compare with. All seven are in the public repository and download as archives; an
  appeal is the way out, not a new version. The same scan still raised
  `RUNTIME_FETCH_EXEC` on the runbook above, whose answer was saved with `curl -o` and
  read with `jq`, and raised it on `finops-focus.md`, which holds no command (the line is
  not named). `scripts/check-plugin-content.sh` now also refuses a download written to a
  file in the plugin folder (`-o`, `-O`, `--output`, a `>` redirect, `wget`). The
  findings are in `docs/directory-submission.md`, section 1.2.

## 1.60.0 (15 December 2026)

### New and corrected content

- **The AI model and developer-tool references were re-read against the vendors' pages
  on 15 December 2026, and 49 statements corrected.** Among them: fast mode on Opus 5 is
  still a research preview; Priority Tier is legacy; the old 1M beta is retired and those
  models stop at 200K; Haiku 5.5 changes the small-to-large price spread; Cursor's Auto
  modes, the Codex fast mode multipliers and the Windsurf Teams plan are updated;
  SageMaker now exposes DCGM GPU metrics; AgentCore memory expiry runs to 3,650 days. Claims no vendor page settles are now flagged in the file with their read date, and the AI coding tools guide calls Cursor and Windsurf by their current names, Grok Build and Devin Desktop.
- **The Tokenomics Foundation stack is now seven layers, and the prompt compression
  lever warns about the cache.** The Foundation republished its stack as L0 energy to
  L6 demand and entry points; `finops-for-ai.md` and `finops-ai-self-hosted-vs-managed.md`
  use the new layers and cite the new paper, the old link being dead. Compressing a
  cached prefix (system prompt, tool definitions) forfeits cache reads, so the bill can
  rise while the prompt shrinks: compress only the uncached part.
- **A maturity assessment now has somewhere to start, and MongoDB Atlas is named as a
  FOCUS source.** `finops-practice-operations.md` points to the FinOps Foundation's
  FinOps Assessment Tool and to FinOps++, a community assessment built on the NIST
  Cybersecurity Framework; the per-capability scorecard itself is still deferred.
  `finops-framework.md` records that MongoDB Atlas produces a FOCUS 1.3 report.
- **The FOCUS 1.5 row now covers the whole published release, ratified on 3 December
  2026.** Beyond the AI model billing properties it lists the requester columns
  (`PrincipalId`, `CredentialId`, `RequesterDetails`) that put the user, service account or
  key behind a charge into the export, `AllocatedServiceName`, the count units added to Unit
  Format, the SKU Price dataset and its two features as an optional preview that may change
  in 1.6, and the six refinements that change query results without removing a column. The
  AI attribution rule says what the requester columns do and do not replace. A blank
  line that split the 1.5 row from the version table is gone, so the row renders in it.
- **The data-centre rate card now lives with the internal bill.** The method (asset cost,
  service chargeback, consumable units, realistic utilisation, idle capacity on its own
  line, a fixed review cycle) moved from `finops-focus.md` to `finops-on-prem-hybrid.md`,
  "Setting the rate: the rate card"; `finops-focus.md` keeps the FOCUS column mapping and
  points there. Its anti-pattern table keeps the five failure modes the body does not
  already state, and its three ingestion security sections are one.
- **The labour-saved case prices displaced work at its marginal cost, and AI attribution
  names one meter when two gateways record the same request.** The cost displacement trap
  now says to value a mature, already optimised or offshored process at what it costs
  today rather than at a fully loaded salary, and to expect human throughput metrics to
  fall once agents take the easy cases; the value working group is cited at its Release
  Candidate 3 (9 December 2026). A new unallocated-spend rule covers gateways in series.
- **The runbook on expiring prepaid AI credits reads the OpenRouter balance in two
  steps.** Its two commands sent the API's answer through a pipe into `jq`; each now
  saves the answer to a file and reads the file. Same figures, same read-only calls.

### Connector

- **Every string argument of the connector's tools has a length cap, and a value
  quoted back in an error or a log line is cut to 200 characters.** Names up to 200
  characters, section phrases and facet values up to 500, the `query` cut to 1,000
  before anything else reads it; the section heading match now runs in linear time.
  Real calls get the same answers (release review RR-baseline-01 and RR-baseline-02).

### Installer

- **The installer writes each file atomically, refuses symbolic links in the
  destination, keeps a dated backup of anything it did not write, and installs from
  the official repository unless it runs from a checkout or `--source <dir>` names
  one.** The bundled Python runs in isolated mode, and `--dest` with both a skills
  folder target (claude-code, gemini-cli) and a project target is refused. The
  generated files are unchanged (release review RR-baseline-11 to RR-baseline-14).

### Upgrading

- **Claude directory plugin**: the directory still holds the plugin at 1.52.0, so what
  reaches you depends on whether it publishes this version. When it does, a copy that
  follows the directory receives everything released since 1.52.0.
- **Claude Code marketplace** (`cloud-finops@optimnow`): run
  `/plugin update cloud-finops@optimnow` once this version is tagged.
- **Hosted connector** (`https://mcp.optimnow.io/mcp`): nothing to do; the release
  deploys it. Its catalogue is unchanged (55 references, 50 playbooks), and its seven
  tools keep their names, descriptions and parameters. An argument longer than its cap
  now gets the answer for an unknown value, and a value quoted back is cut to 200
  characters; no real call is affected.
- **PyPI package**: `pip install -U cloud-finops-mcp`.
- **Installer**: run it again to pick up the corrected content. It now keeps a dated
  backup of any file it did not write, and refuses a symbolic link in the destination.
- **ChatGPT and Gemini**: run the installer again and re-upload the knowledge files. On
  ChatGPT, paste the new `instructions.md` too: its AI coding tools row names Grok Build
  and Devin Desktop.

### For maintainers

- **The directory refused a re-read of 1.59.0 on 15 December 2026** at its policy
  step: it could not read seven commits of versions it had seen before. All seven are
  on `main` and in the release tags from v1.52.0, and the repository is public; this
  version replaces that candidate.
- **The Claude directory read 1.59.0 on 13 December 2026.** It meets the directory
  policy, where the six versions before it were held, and its publication waits for a
  reviewer to lift the hold those versions left on the plugin. The scan raised one new
  warning, `RUNTIME_FETCH_EXEC`, on the two lines above: it reads a download piped into
  any program as fetch-and-run. `scripts/check-plugin-content.sh` now refuses that
  pattern in the plugin folder, where it refused only a pipe into a shell. The findings
  are in `docs/directory-submission.md`, section 1.2.
- **A code review and a security review now come before each release.** The maintainer
  types `/release-review` on the release branch. It reviews the code and supply-chain
  files changed since the previous release tag, with `/code-review high`, a security
  reviewer that follows a written checklist and has read-only tools, and pattern checks
  (`scripts/release-review-scope.py`). The release pull request carries the verdict and
  the number of findings by level, and `docs/release-reviews.md` keeps one line for each
  release. A finding that describes a plausible exploit, a data exposure or a wrong
  figure in a tool output holds the release until it is fixed or accepted in writing.
  Markdown is not reviewed. How it works: `docs/DESIGN.md`, "Release review".

## 1.59.0 (13 December 2026)

### Install and listings

- **The Claude plugin becomes a bounded edition of the library, so that the Claude
  directory can publish it again.** The directory has kept the plugin at 1.52.0 since
  mid-November: every later version was held, and the likely cause is the size of the
  plugin folder, which had passed 2 MiB. The folder goes from 2,307,355 bytes in 1.58.0
  to 1,959,572 in this version, and CI now refuses anything above 2,000,000. Whether
  size is the rule the directory applies is not confirmed: this version is the test.
- **What the plugin no longer bundles.** The per-service pattern catalogues
  (`finops-aws-patterns*.md`, `finops-azure-patterns.md`, `finops-gcp-patterns.md`),
  the OCI and on-premises guides (`finops-oci.md`, `finops-on-prem-hybrid.md`) and the
  dated digest of provider changes (`finops-whats-new.md`,
  `finops-whats-new-earlier.md`) now live in `library/references/`. In the plugin,
  `SKILL.md` lists them as its extended library: Claude fetches one from the connector
  when it is added, or from GitHub, and says so when it can reach neither. Add the
  connector beside the plugin to keep them one call away. Everything else stays in the
  plugin: the runbooks, the billing, commitment and AI guides, the practice guides.
- **The plugin keeps an index of what it leaves out.** `extended-library.md`, beside
  `SKILL.md`, lists those files, says how to read one, and carries one line for each
  of the 213 catalogue patterns, name and service, under the file and section that
  hold the entry. A session that cannot fetch a catalogue still knows which patterns
  exist and where they are.
- **Nothing changes on the connector, the PyPI package, `llms-full.txt`, the release
  zip or the installer.** They serve the whole library, both folders as one catalogue,
  and `install.sh` assembles it before it copies: every target receives the files it
  received before, plus the new guide below.
- **The repository's front page opens with three questions to paste as they are,**
  one for an executive, one for a FinOps practitioner, one for an engineer, before the
  table of questions by role. They are the three of the plugin's own README.
- **The plugin folder no longer carries a copy of the licence text or `POWER.md`.** The
  licence is named in `plugin.json` and its text is `LICENSE.md` at the repository
  root. `POWER.md` moved to `kiro/`, and the installer puts it back beside `SKILL.md`
  for Kiro.

### New and corrected content

- **The skill now loads before Claude works on a cloud account through a connector.**
  In Claude Code, with an account connector in the session, the skill did not load in
  any test run, even on questions it otherwise answers, so its account rules (ask
  before reading, never delete) did not apply: one run of an order to clean up idle
  volumes deleted two of them. One sentence in the description now says to load it
  before reading, cleaning up or deleting resources in a cloud account through a
  connector. With it, every request to check or clean up an account loaded the skill
  before the first call to the account, and nothing was deleted. A general cost
  question asked while a connector is present still gets an answer without the skill.
  claude.ai was not measured.
- **AWS database commitments have their own guide,** `finops-aws-commitments-databases.md`:
  which instrument each managed database takes, the decision tree, self-managed
  against managed, the layering order, capacity reservations. The section moved out of
  the AWS database pattern catalogue, unchanged but for two cross-references, so that
  it stays in the plugin. A question about reserving RDS, Aurora, DynamoDB or Redshift
  is routed to it.

### Upgrading

- **Claude directory plugin**: the directory has held every version since 1.52.0, so
  what reaches you depends on whether it publishes this one. When it does, a copy that
  follows the directory receives the bounded edition described above, with everything
  released since 1.52.0; otherwise update or reinstall the plugin.
- **Claude Code marketplace** (`cloud-finops@optimnow`): run
  `/plugin update cloud-finops@optimnow` once this version is tagged. You receive the
  bounded edition: add the connector to keep the pattern catalogues, the OCI and
  on-premises guides and the digest one call away.
- **Hosted connector** (`https://mcp.optimnow.io/mcp`): nothing to do. The new guide
  `finops-aws-commitments-databases` appears in its catalogue when this version is
  deployed, which the release does itself. Every guide it served before is served
  under the same name, and its seven tools are unchanged.
- **If you call a guide by name**: the database commitment decision tree left
  `finops-aws-patterns-databases` for `finops-aws-commitments-databases`. A saved
  `get_reference` call that names the catalogue with that section now gets the list of
  the catalogue's sections, not the text: name the new guide, or let `find_references`
  route the question.
- **PyPI package**: `pip install -U cloud-finops-mcp`.
- **ChatGPT and Gemini**: run the installer again and re-upload the knowledge files,
  which now include the AWS database commitments guide. On ChatGPT, paste the new
  `instructions.md` too: its AWS commitments row names the new guide.
- A link to one of the twelve moved references under
  `plugins/cloud-finops/skills/cloud-finops/references/`, or to `POWER.md` beside
  `SKILL.md`, no longer resolves: the files are under `library/references/` and
  `kiro/`. `llms.txt` carries the new addresses.
- A hand copy of `plugins/cloud-finops/skills/cloud-finops/` now gets the plugin's
  edition. Use `install.sh`, or the zip attached to a release, for the whole library.

### For maintainers

- `scripts/check-plugin-file-limits.sh` fails above 2,000,000 bytes and warns above
  1,900,000. When it warns, the next reference of the exit order moves to
  `library/references/` (`docs/DESIGN.md`, "Claude directory listing"). At the pace of
  the last four weeks, about 44 KB a week for the files that stay, that is close to
  one reference a week, and the 40 KB left at this release are about one week.
- The plugin's catalogue and the connector's now differ by design.
  `sync_references.py` bundles both folders and refuses a file name present in both;
  `check-hosted-connector.py` expects the union; the guards that enumerate references
  read both folders; `docs/STRUCTURE.md` lists each folder in its own block.
- `extended-library.md` is generated by `scripts/render-extended-library.py` from
  `library/references/`; CI runs its `--check`. The script fails when a catalogue
  heading states a wrong number of patterns, which is how the storage count of
  `finops-aws-patterns.md` was found one short and corrected.
- The daily checkpoint (`scripts/check-family-jobs.py`) reads the lot of the 15th under
  both content folders, so a lot that touches only `library/references/` closes the
  line as before.
- The release zip is built by `scripts/build-skill-zip.sh`, which assembles the
  library through `install.sh` and fails if a file is missing; CI runs its `--check`.
  The installer's zip fallback, used when `python3` is absent, read a folder that had
  held only a README stub since October; it now zips the assembled library.
- `docs/directory-submission.md`, section 1.3, is corrected: the listing reads
  `plugin.json` and the README once, when the plugin is submitted. Only the display
  name and the short description follow later versions.

## 1.58.0 (12 December 2026)

### New and corrected content

- **GitHub Copilot has its own guide.** `finops-ai-dev-tools.md` stood just under its
  size budget, and its Copilot section is the part that grows every week. That section moves,
  unchanged, to `finops-github-copilot.md` (about 2,600 tokens): plan structure, AI
  credits, Copilot access, code review billing, model retirements and usage reports.
  `finops-ai-dev-tools.md` keeps the cross-tool comparisons, a short Copilot summary and a
  pointer, and drops to about 13,300 tokens. A question about Copilot alone is routed to
  the new guide, so it loads about 2,600 tokens where it loaded about 15,000. The Copilot
  changes listed below under `finops-ai-dev-tools.md` now live in the new guide.
- **The digest agrees with the guides again, on two rows.** The row on Microsoft 365
  Copilot Business no longer says usage-based billing cannot be switched off: like
  `finops-sam.md`, it says the partner can change the limits or switch it off. The row on
  the 14 December GitHub Copilot model retirements adds the condition
  `finops-github-copilot.md` carries: replacements switch on automatically unless default
  enablement is off. Both were re-read on the providers' own pages on 12 December 2026.
- **A pointer that led nowhere.** `finops-ai-dev-tools.md` sent ChatGPT Enterprise
  readers to a title of `finops-sam.md` that is not a section; it now names the section,
  "SaaS Sprawl Patterns", and the pattern inside it.
- **A Copilot Business question reaches the right guide.** The routing row of
  `finops-sam.md` now says "Microsoft 365 Copilot Business usage billing". A question
  about the GitHub Copilot Business plan no longer matches it word for word, and goes to
  `finops-github-copilot.md`. The coding-tools row names its five tools and says "costs"
  once, which makes the room.
- **Outdated passages removed.** Ten references lose text that no longer helps an
  answer: the cancelled Sonnet 5 price rise, notes describing what an earlier version of a
  section got wrong, promotions and free trials that have ended. `finops-focus.md` and
  `finops-azure-billing.md` now state what AWS and Azure export today (FOCUS 1.0 and 1.2;
  1.2-preview on Azure), re-read on 12 December 2026.
- **Auto Scaling and Capacity Reservations, corrected.** `finops-aws-commitments.md` said
  an Auto Scaling group fills Capacity Reservations first by default. It does not: the
  default keeps Availability Zones balanced and can launch On-Demand while a reservation
  sits empty in another zone. Filling reservations first is the `reservations-then-balanced`
  setting, with the reservations named.
- **Cost Explorer limits, re-read.** `finops-aws-billing.md` now says that hourly
  granularity is the paid data option (billed per usage record hosted), that resource-level
  daily data shows the 5,000 most costly resources per service and is switched off after
  three months unused, and gives the exact dates of the OpenSearch and ElastiCache Extended
  Support steps.
- **FOCUS 1.5 is published.** `finops-focus.md` and `finops-for-ai.md` no longer call it
  unratified: the model-identity and token properties and the SKU Price dataset are in the
  published specification, to be used as the vocabulary for AI cost attribution while no
  provider export carries them yet.
- **Snowflake Parquet Direct data registration.** `finops-snowflake.md` adds the charge
  billed since 2 December 2026 on the bytes each table creation and refresh adds, and where
  to read it in the metering views.
- **BigQuery routing by job label.** `finops-gcp.md` adds conditional reservation
  assignments and precedence (Preview): which rule wins, and why a project-level `none`
  can fail to send jobs to on-demand.
- **IAM Access Analyzer.** `finops-aws-patterns-other.md` adds the 120-day no-cost unused
  access analyzer and what happens when it ends.
- **Databricks: cost after discounts and cost per query, natively.** `finops-databricks.md`
  adds two Beta system tables: `system.billing.cost`, which gives each usage record's cost
  at list price and after promotional and contractual discounts, and
  `system.billing.attributed_cost`, which estimates each SQL warehouse query's share of
  the warehouse bill. The second is at list price and leaves idle warehouse time out, so
  the guide says how to report the remainder.
- **Gemini 4 cache writes differ by door.** `finops-vertexai.md` now says that from
  12 January 2027 the Gemini Developer API bills cache writes at 1.25x on every Gemini 4
  model, while the Agent Platform lists a write price for Neon, Neon for cyber and
  Hydrogen but not for Carbon or Argon, and that a request can opt out of new writes and
  pay the base rate.
- **Provisioned Throughput and caching on Vertex AI.** `finops-vertexai.md` adds that
  cached tokens burn down the same quota at the cache discount, so a reservation is sized
  on a measured cache-hit rate.
- **Claude Enterprise project tags.** `finops-anthropic.md` adds project tags as the
  chargeback key for Claude Enterprise, settable through the Admin API (beta), with the
  rule that a retag does not restate past spend.
- **Claude Code effort ceiling.** `finops-anthropic.md` and `finops-ai-dev-tools.md` name
  the managed settings that cap or lock the effort level for an organisation, and the
  breaking change of v2.1.340 for self-hosted runners, whose sessions now bill to the
  cloud provider named in managed settings.
- **S3 default storage class.** `finops-aws-patterns-storage.md` adds that a bucket can
  default to S3 Intelligent-Tiering, which removes the wait in S3 Standard for new
  objects without a change to upload code, and the two checks to make first (objects
  under 128 KB, the monitoring charge). `playbooks/aws-s3-cold-data-in-standard.md`
  carries the same pointer.
- **AI coding tools: two attribution changes.** `finops-ai-dev-tools.md` adds that a Grok
  Build cloud agent on a shared surface bills the teammate steering it, not the person
  who started it, and that Copilot image generation is a separate draw on AI credits. To
  make room, the two paragraphs on the November and December Copilot model retirements
  are now one, with the model lists left to `finops-whats-new.md`.
- **FinOps toolkit report sizing.** `finops-azure-billing.md` gives Microsoft's thresholds for
  moving from the Power BI storage reports to KQL reports on FinOps hubs with Data Explorer or
  Fabric (about USD 2 million a month for storage reports; USD 100,000 total or 13 months of
  data on one Microsoft page, USD 1 million a month on another), with refresh timeouts as the
  sign to move.
- **Policy adherence score.** `finops-kpis-benchmarking.md` adds a per-business-unit score of
  adherence to written cost policies to the Walk engagement KPIs.
- **Kubernetes autoscaler modes, corrected.** `finops-azure.md` and `finops-kubernetes.md`
  now name the Vertical Pod Autoscaler mode that only recommends (`updateMode: "Off"`; there
  is no `recommendation` mode), say that `Auto` is deprecated since VPA 1.4.0 and behaves as
  `Recreate`, and that VPA is installed separately, not part of core Kubernetes.
- **HPA after a peak.** `finops-kubernetes.md` adds that the HPA scales down by itself
  (300-second default window); the cost left after a peak event is a `minReplicas` floor
  raised for the event and never lowered.
- **Budgets as code.** `finops-framework.md` adds declaring a workload's approved budget in
  the same IaC that provisions it (CloudFormation, ARM or Bicep, the Google Cloud Billing
  Budget API), so it is reviewed and retired with the workload.
- **DynamoDB capacity mode break-even.** `finops-aws-patterns-databases.md` now gives the
  test before moving a table to provisioned capacity: a fully used provisioned unit costs
  about 0.29 of on-demand, so provisioned wins only above about 29% average utilisation
  (about 31% under a Database Savings Plan), and AWS now recommends on-demand in most cases.
- **Lambda runtime version.** `finops-aws-patterns-compute.md` adds that a faster runtime
  shortens billed duration, but only Python 3.11 has a documented speed-up (10-60% over
  3.10); a fixed saving claimed for 3.12 or 3.13 needs a benchmark first.
- **gp2 to gp3 conversion, two corrections.** `playbooks/aws-gp2-to-gp3.md` now says
  that a volume accepts up to four modifications in a rolling 24 hours, each finishing
  before the next, instead of one every six hours. A gp2 volume converted without IOPS or
  throughput values keeps its gp2 performance rather than dropping to the gp3 baseline,
  so the risk of a blind conversion of a large volume is paying for that performance,
  not a slowdown.
- **S3 archive restores bill twice for a while.** `finops-aws-patterns-storage.md` adds
  that a Glacier Flexible Retrieval or Deep Archive restore creates a temporary copy, for
  the number of days you set, billed alongside the archived object.
- **Infrastructure unit cost.** `finops-kpis-benchmarking.md` names the layer between
  efficiency KPIs and business unit cost (cost per GB-month, per normalised instance
  hour), which needs only billing data.
- **Compute Optimizer and GPU instances.** `playbooks/aws-gpu-instance-oversized.md`
  explains that Compute Optimizer analyses the CloudWatch agent's NVIDIA metrics only
  when they carry the `InstanceId` and `index` dimensions.
- **DynamoDB item-size rounding.** `finops-aws-patterns-databases.md` explains that
  DynamoDB rounds every write up to the next 1 KB and every read to the next 4 KB,
  counts attribute names in the item size and charges each affected global secondary
  index its own writes, so an item a few bytes over 1 KB costs twice as much to write.
- **Right-sizing through infrastructure as code.** `finops-waste-detection-playbooks.md`
  adds an anti-pattern: a console resize of a resource managed by Terraform or similar is
  drift, and the next deployment puts the old size back, so make the change in the code.
- **Four entry points in the "/" menu.** Beside the main skill, the plugin now carries
  four short task skills that show up as jobs to pick: `bill-review` (paste or attach a
  bill export and get the three main cost drivers, the likely waste and next steps; a
  synthetic sample bill is included for a first try), `commitment-check` (whether to buy
  a reservation, Savings Plan or committed use discount, how much and for which term),
  `ai-cost-estimate` (the monthly cost of an AI workload, with the arithmetic shown) and
  `where-to-start` (five questions, a maturity reading and the first three workstreams).
  Each one loads the main skill and the guides it names; none adds a mechanic or a price.
  In Claude Code they are `/cloud-finops:bill-review` and so on. On claude.ai they arrive
  with the next plugin version the directory accepts. The installer and the other tool
  integrations do not carry them yet.
- **The companion pricing connector's page covers web search costs.** The OptimNow AI
  Pricing Hub connector's `estimate-llm-cost` tool can now add web searches to a custom
  token shape: searches per request, the input tokens one search adds and your own fee per
  1,000 searches. Each cost line then carries the search fee and the result tokens. The
  INSTALLATION page lists the three parameters and was re-read against server 0.16.1 on
  5 December 2026. Nothing changes in the skill or in `cloud-finops-mcp`.
- **AKS cost analysis prerequisites.** `finops-kubernetes.md` now says when the AKS cost
  views exist at all: Standard or Premium tier, the add-on on every cluster, Enterprise
  Agreement or Microsoft Customer Agreement subscriptions only (check with your partner
  under CSP), and about 7,000 containers per cluster.
- **When an Azure month is final.** `finops-azure-billing.md` explains that Azure closes a
  billing period up to 72 hours after it ends, that charges can still change until the
  fifth day, and what that means for when a chargeback run reads the month.
- **Oracle Java licensing.** `finops-itam.md` adds that Java SE Universal Subscription is
  counted on all employees and contractors' staff, whether or not they use Java.
- **Credit-priced AI products.** `finops-sam.md` adds how to judge a vendor's AI credit
  against the model maker's API: decide whether the vendor or the buyer picks the model,
  convert the credit where the documentation allows, watch the conversion rate rather than
  the credit price, and budget the seat, the credits and any overage on separate lines.
  It also covers the risk of a flat-fee "unlimited" AI plan.
- **Expiring prepaid AI credits.** New playbook
  `playbooks/cross-cloud-expiring-prepaid-ai-credits.md`: how to project the part of a
  prepaid AI credit balance that will lapse at expiry, with read-only queries where a
  vendor exposes one. It separates a purchased balance from an included allowance that
  resets each period, which needs a seat or tier fix, not more usage. `finops-sam.md`,
  "Prepaid credit balances by vendor", gives what lapses and where Claude, OpenRouter,
  Cursor (now Grok Build), GitHub Copilot, the Gemini API, Google Cloud promotional
  credits, Microsoft Copilot Credits and Salesforce Flex Credits show the balance, the
  expiry and the burn.
- **Seat plans cap spend only on two conditions.** `finops-ai-dev-tools.md` no longer
  calls subscription and seat plans self-capping: the cap holds only while paid usage past
  the allowance is off and until the vendor changes the plan, and the file already
  records four such changes.
- **Microsoft 365 Copilot Business usage billing, corrected.** `finops-sam.md` no longer
  says the spending policy cannot be switched off: Microsoft's page now lets the partner
  disable or delete it, and the admin center sets a per-user floor of 2,000 credits, so a
  zero limit is not an option there. It adds the default tenant limit, the cases where no
  policy is created at purchase, and a conflict on seat additions to ask the partner about.
- **Cursor is now Grok Build.** `finops-ai-dev-tools.md` notes the rename and points its
  sources at the new pages. It adds the 365-day expiry of top-ups and the Teams per-member
  limit, and corrects the Admin API limits: dashboard spend alerts and Enterprise billing
  groups now exist, and the vendor's pages disagree on whether Teams get the API.
- **GitHub Copilot, four corrections.** `finops-ai-dev-tools.md` now says the Fusion
  discount runs through 31 December 2026 (re-baseline in January, not December), that
  annual Pro and Pro+ subscribers keep premium-request pricing until their plan expires,
  and that Business includes 1,900 AI credits per user. A redirected source link is
  replaced.
- **Vertex AI and Gemini API, corrected.** `finops-vertexai.md` now says the 3.x Flash
  introductory pricing is paid as 50% credits back rather than a lower rate, adds Gemini 4
  Argon to the Provisioned Throughput credit (13 October to 30 November 2026), says new
  Gemini API accounts start on prepay with tiers set by credits bought, and notes that
  the spend-cap page no longer names Provisioned Throughput. Redirected source links are
  replaced.
- **What changed digest.** `finops-whats-new.md` is reconciled to 12 December 2026, with
  the dated entries above.

### Install and listings

- **The skill's description leads with the questions people ask.** Claude decides
  whether to load the skill from its name and description alone. The description now
  opens on the questions users ask about technology spend (why a bill rose, whether a
  commitment is worth it, what an AI workload will cost, where the waste is, how to
  split shared costs, how to report to finance), then lists the domains, in 904
  characters instead of 998. Measured in Claude Code with Sonnet on 60 test questions:
  it loads on the questions the old text missed and loses none of the others. claude.ai
  is checked by hand after this release (#426).
- The Claude Code marketplace description counts 50 runbooks; it still said 49.
- **The grouped ChatGPT build indexes the new runbook.** In that build every runbook sits
  in one file and the installer's list of named waste patterns is its only index. The
  list now carries expiring prepaid AI credits.

### Upgrading

- **Claude directory plugin**: the new content, the GitHub Copilot guide and the new
  runbook are already there if your copy follows the directory; otherwise update or
  reinstall the plugin. The four entry-point skills come with the next plugin version
  the directory accepts.
- **Claude Code marketplace** (`cloud-finops@optimnow`): run
  `/plugin update cloud-finops@optimnow` once this version is tagged. The four
  entry-point skills then show in the "/" menu, as `/cloud-finops:bill-review` and the
  three others.
- **Hosted connector** (`https://mcp.optimnow.io/mcp`): nothing to do. The new guide
  `finops-github-copilot` and the new runbook `cross-cloud-expiring-prepaid-ai-credits`
  appear in its catalogue when this version is deployed, which the release does itself.
  Its seven tools are unchanged.
- **If you call a guide by name**: the GitHub Copilot section left `finops-ai-dev-tools`
  for `finops-github-copilot`. A saved `get_reference` call that names
  `finops-ai-dev-tools` with the section "GitHub Copilot" now gets a short summary that
  points to the new guide, not the full text: name the new guide, or let
  `find_references` route the question.
- **PyPI package**: `pip install -U cloud-finops-mcp`.
- **ChatGPT and Gemini**: run the installer again and re-upload the knowledge files,
  which now include the GitHub Copilot guide and the new runbook. On ChatGPT, paste the
  new `instructions.md` too: its AI coding tools row names the new guide.

### For maintainers

- **Skill-path probes now run in a clean context.** A headless probe still loaded the
  maintainer's own `~/.claude/CLAUDE.md`, the repository's CLAUDE.md files and the
  desktop session's variables, all of which push the model towards the skill. The fixes
  and the measurement are in `docs/DESIGN.md` (lesson of 7 December 2026); earlier
  skill-path loading counts are probably optimistic.
- **A pull request that changes a workflow or a guard script carries its documentation.**
  The new `doc-follows-change` check fails when such a change edits neither CLAUDE.md nor
  `docs/DESIGN.md`; a line `no-doc: <reason>` in the description lets a change through
  that needs no documentation. Why, and what thirty days of sessions showed, is in
  `docs/DESIGN.md` (lesson of 7 December 2026, transcript review).
- **The checks cover the entry-point skills.** The style, footer and size checks read the
  four new skill folders too, and `check-docs-drift.sh` fails when an entry-point skill
  names a reference or playbook that no longer exists, or is missing from the
  `docs/STRUCTURE.md` tree.

## 1.57.0 (5 December 2026)

### New and corrected content

- **Claude Managed Agents runs on Amazon Bedrock (correction).** `finops-anthropic.md` no
  longer says Managed Agents is unavailable on Bedrock: since 1 December 2026 (beta) AWS
  operates and bills it, with no session-hour charge, so an agent's cost shows up as
  Bedrock tokens plus AgentCore resources on the AWS bill. `finops-bedrock.md` points to it.
- **The 30 November Anthropic retirements happened.** Claude Sonnet 4.5 is retired on the
  platforms Anthropic operates and stays callable as a deprecated model on Bedrock; fast
  requests to Opus 4.8 now return an error (`finops-anthropic.md`).
- **Gemini 4 Argon becomes Carbon on 15 December 2026** on the Gemini Developer API, at the
  same token rates but with possibly more thinking tokens per request: set
  `thinking_level` and `max_output_tokens` first (`finops-vertexai.md`).
- **Databricks Genie: a pinned model leaves the free allowance on 15 December 2026.**
  `finops-databricks.md` explains which Genie requests the free monthly allowance covers,
  where billed Genie usage lands in `system.billing.usage`, and why to re-baseline Genie
  spend once the promotions end on 31 January 2027.
- **EBS Adaptive Volumes and TRIM.** `finops-aws-patterns-storage.md` adds a pattern for
  large gp3 or io2 volumes with unused space: gp3a and io2a bill stored data, but gp3a
  includes no free baseline IOPS or throughput, so compare it with gp3 volume by volume.
  `aws-snapshot-sprawl.md` adds turning on TRIM for high-churn volumes to cut snapshot
  cost.
- **AWS AI budgets.** `finops-anomaly-management.md` adds AI cost governance (1 December
  2026): a dashboard and budgets that react within minutes for Bedrock, AWS Quick and
  Kiro, where only an account-level Bedrock budget can block new requests.
  `finops-aws-billing.md` points to it.
- **Microsoft Fabric on-demand billing and F0 (preview).** `finops-fabric.md` adds how a
  billing category bills on demand without smoothing, at 1x to 3x the pay-as-you-go CU
  rate, on an F0 capacity or beside an F-SKU, why its spend limit is not a hard cap, and
  how OneLake can bill apart from the capacity. Autoscale Billing for Spark is now called
  On-demand billing for Apache Spark.
- **GitHub Copilot usage data.** `finops-ai-dev-tools.md` notes per-model token counts in
  the AI usage REST API, the 24-month limit on the billing usage report API from
  1 January 2027, and the new `user_id` column that shifts report columns.
- **What changed digest.** `finops-whats-new.md` is reconciled to 5 December 2026, with
  the entries above.

### Upgrading

- **Claude directory plugin**: the new content is already there if your copy follows
  the directory; otherwise update or reinstall the plugin.
- **Claude Code marketplace** (`cloud-finops@optimnow`): run
  `/plugin update cloud-finops@optimnow` once this version is tagged.
- **Hosted connector** (`https://mcp.optimnow.io/mcp`): nothing to do. It serves the
  changed references and runbooks when this version is deployed, which the release
  does itself. Its catalogue and its seven tools are unchanged.
- **PyPI package**: `pip install -U cloud-finops-mcp`.
- **ChatGPT and Gemini**: run the installer again and re-upload the knowledge files to
  pick up the changed references and runbooks. There is no new file and
  `instructions.md` is unchanged since 1.54.0.

## 1.56.0 (4 December 2026)

### New and corrected content

- **What a web search costs an AI agent, tool by tool.** `finops-agentic.md` adds "Web
  search and grounding tools - what the meter counts": what one billed search is on
  Anthropic, OpenAI, Google, Microsoft (Grounding with Bing, Web IQ) and Brave, why the
  tokens a search returns outweigh the fee per search, and why billed searches should be
  reconciled with the count each response reports. `finops-anthropic.md`,
  `finops-vertexai.md` and `finops-azure-openai.md` point to it, and the digest of
  provider changes gains the Microsoft entry of 17 November 2026 (Web IQ bills each
  API call; Grounding with Bing counts each tool call).
- **Archiving every EBS snapshot can raise the bill.** `aws-snapshot-sprawl.md` now says
  to archive monthly, quarterly or yearly snapshots and the last snapshot of a retired
  volume, not daily incrementals: an archived snapshot is stored in full, AWS warns that
  archiving daily incrementals can cost more than the standard tier, and the archive
  tier bills a 90-day minimum on early deletion or permanent restore. An AMI-backed
  snapshot can be archived only once its AMIs are disabled. `finops-aws-patterns-storage.md`
  carries the same caveat in one line.
- **EC2 Capacity Block terms.** `finops-aws-commitments.md` adds that a Capacity Block is
  booked in 1-day steps up to 14 days and 7-day steps up to 182 days, starts up to 8 weeks
  ahead, cannot be cancelled, moved or split, gets no Savings Plan or RI discount, and
  starts terminating instances at 11:00 UTC on its last day.
- **Bedrock chat history is billed again on every turn.** `finops-bedrock.md` adds, under
  "Prompt optimisation", that the Converse API keeps no conversation state, so each turn
  resends every earlier message and bills it as input tokens, which is why history should
  be truncated, summarised or cached.
- **Closing an AWS account does not end its commitments.** `finops-onboarding-workloads.md`
  adds, under "Commitments in a separation", that AWS keeps invoicing a closed account's
  Reserved Instances and Savings Plans until they expire, that Marketplace subscriptions
  are not cancelled on closure, and that AWS Organizations limits how many member
  accounts can be closed in a rolling 30 days.
- **A GCP Compute Engine reservation bills while it exists.** `finops-gcp.md` adds that an
  on-demand reservation is charged at on-demand rates whether used or not, that CUDs and
  sustained use discounts apply to it, and that it has no term, so it should be deleted
  when the need ends.
- **A new FOCUS version does not replace the export you already run.**
  `finops-focus.md` adds that on AWS each FOCUS version is its own Data Exports table
  and an existing export cannot be pointed at another table, that on Azure the version
  is selected when the export is created, and that AWS documents the move from 1.0 to
  1.2 as a breaking change for row counts and values. The newer version is therefore
  created beside the first and run in parallel before the switch.
- **On EKS Fargate, monitoring agents are billed in every pod.** `finops-kubernetes.md`
  adds that Fargate does not run DaemonSets, so an agent runs as a sidecar whose requests
  count before the pod is rounded up and can push it to the next vCPU size, and that
  Compute Optimizer does not rightsize EKS pods on Fargate (only ECS services), so the
  Vertical Pod Autoscaler does that job.
- **Low CPU is not enough to downsize an EC2 instance.** `finops-aws.md`, under "EC2
  rightsizing", adds what to check besides CPU: the Compute Optimizer lookback (14
  days by default, 32 at no charge for monthly cycles) and how it treats an instance
  with no memory metric, the CPU credits of burstable T instances and the surplus
  credit charge in `unlimited` mode, the EBS and network ceilings each instance type
  carries, and the fact that a resize is a stop and start.
- **What a stop, a pause or a schedule leaves on the AWS bill.** Four short additions,
  each from the AWS documentation. `finops-aws-patterns-databases.md`: a stopped Aurora
  cluster restarts by itself after seven days, as an RDS instance does, and some
  clusters cannot be stopped; the same file no longer says that only single-AZ RDS
  instances can be stopped (Multi-AZ instances can, except RDS for SQL Server).
  `finops-waste-detection-playbooks.md`: a paused Redshift
  cluster still bills storage, and reserved nodes bill through the pause. The
  `cross-cloud-schedule-blindness` playbook: NAT gateways and load balancers bill by the
  hour until they are deleted, so a schedule does not reduce them. The
  `aws-orphaned-ebs-volumes` playbook and `finops-aws-patterns-storage.md`:
  `DeleteOnTermination=false` is the AWS default for a data volume created in the
  console or attached after launch, not only a misconfiguration.

### Upgrading

- **Claude directory plugin**: the new content is already there if your copy follows
  the directory; otherwise update or reinstall the plugin.
- **Claude Code marketplace** (`cloud-finops@optimnow`): run
  `/plugin update cloud-finops@optimnow` once this version is tagged.
- **Hosted connector** (`https://mcp.optimnow.io/mcp`): nothing to do. It serves the
  changed references and runbooks when this version is deployed, which the release
  does itself. Its catalogue and its seven tools are unchanged.
- **PyPI package**: `pip install -U cloud-finops-mcp`.
- **ChatGPT and Gemini**: run the installer again and re-upload the knowledge files to
  pick up the changed references and runbooks. There is no new file and
  `instructions.md` is unchanged since 1.54.0.

### For maintainers

- **One watch circuit for provider changes.** Since 28 November 2026 the weekly news
  digest is the input, and the content pipeline applies the items the maintainer picks
  from it. The weekly scan no longer opens a "Content update" issue: it runs in silent
  mode for four weeks, as the measure of whether to keep it ("Content update pipeline"
  in `docs/DESIGN.md`).
- **The daily checkpoint names the lot of the 15th.** Nothing schedules that lot, and
  the scan issue that served as its reminder no longer arrives. From the 15th of the
  month `scripts/check-family-jobs.py` says so until content lands on `main` under the
  skill folder.
- **A price refresh stopped by its anomaly check is one item, with the command.** The
  checkpoint now reads a failed run down to the step it stopped at. When the site's
  daily refresh stops at its price-anomaly check, the report gives the issue and the
  acknowledgement command the issue quotes, and says that a plain re-run fails the
  same way.

## 1.55.0 (28 November 2026)

### New and corrected content

- **CloudWatch metrics in OpenTelemetry format: one enrichment level is free.**
  `finops-aws-patterns-other.md` adds that basic enrichment of AWS service metrics costs
  nothing since 27 November 2026, that resource tag enrichment is metered per GB
  ingested, what makes that volume grow, and when the paid level is worth turning on.
- **Neptune graphs for agents that scale to zero.** `finops-aws.md` adds Neptune Graph
  Sessions (27 November 2026) under the database cost drivers: per-second billing on
  the memory used, scale to zero after 15 idle minutes, and when a provisioned graph
  is still the right choice.
- **AWS WAF AI Security is billed twice, by WAF and by Bedrock.**
  `finops-aws-patterns-other.md` and `finops-bedrock.md` add that the rule group for
  LLM, MCP and A2A endpoints (23 November 2026) pays a WAF per-request fee, and that
  its content inspection calls Bedrock Guardrails, billed separately.

### Upgrading

- **Claude directory plugin**: the new content is already there if your copy follows
  the directory; otherwise update or reinstall the plugin.
- **Claude Code marketplace** (`cloud-finops@optimnow`): run
  `/plugin update cloud-finops@optimnow` once this version is tagged.
- **Hosted connector** (`https://mcp.optimnow.io/mcp`): nothing to do. The connector
  stayed on 1.53.0 through 1.54.0, whose deploy did not complete, so this release
  brings it the content of both versions, the three references added in 1.54.0
  included. Its seven tools are unchanged.
- **PyPI package**: `pip install -U cloud-finops-mcp`.
- **ChatGPT and Gemini**: run the installer again and re-upload the knowledge files to
  pick up the changed references. There is no new file and `instructions.md` is
  unchanged since 1.54.0.

### For maintainers

- **1.54.0 reached PyPI and GitHub but not the hosted connector.** Its deploy job
  pushed the image, then the Fly.io command gave no output for 29 minutes and the job's
  30-minute limit stopped it. The connector kept serving 1.53.0 and the MCP Registry
  entry was skipped. The 1.54.0 deploy was not repaired: 1.55.0 replaces it.
- **The workflows' pinned actions run on Node.js 24.** `actions/checkout`,
  `actions/setup-python`, the two artifact actions, `softprops/action-gh-release` and
  `dependabot/fetch-metadata` moved to their latest major, pinned by commit. This
  release is the first run of the artifact and release actions at those versions.

## 1.54.0 (28 November 2026)

### New and corrected content

- **AWS WAF changes its billing model on 1 February 2027.** `finops-aws-patterns-other.md`
  described charges per web ACL, per rule and per extra capacity that end on 31 January
  2027. It now keeps them as the model until that date and adds the new one: an hourly
  charge per protected resource, a charge per inspected request and one premium fee per
  request. A web ACL shared by many resources costs more, a rule-heavy one less, so the
  file says what to re-model before February. `finops-aws.md` marks its CloudFront
  flat-rate comparison, built on the per-rule charge, as valid until the same date.
- **Copilot code review is billed to the organisation by default from 30 December 2026.**
  `finops-ai-dev-tools.md`: where no billing choice was saved, reviews by licensed
  members move to the organisation that owns the repository, so choose Member or
  Organization in the Copilot policy before that date.
- **Claude Opus 4.5 retires on the Claude API on 22 January 2027.** `finops-anthropic.md`
  called it "still-active". It is deprecated since 23 November 2026 and has its own row
  in the model table, with the replacement (Opus 5.5), which platforms the date covers,
  and what the move to a 1M window does to a cost estimate.
- **The Gemini 4 cache-write charge covers Neon as well as Hydrogen.** `finops-vertexai.md`
  scoped the charge that starts on 12 January 2027 to Gemini 4 Hydrogen. It applies to
  Hydrogen and later models, at 1.25x the input rate with longer retention priced
  higher, and the file adds that Hydrogen and Neon take no explicit cache, so prompt
  order is the caching lever until then.
- **Microsoft Foundry cost controls can block requests at a budget (preview).**
  `finops-azure-openai.md` adds the control beside Azure Cost Management: a spending or
  token budget that alerts or blocks new requests, the 429 a blocked request returns,
  and its limits (Azure OpenAI deployments only, estimated totals that will not match
  the bill).
- **Azure Spot plus (preview).** `finops-azure-commitments.md` adds the tier between Spot
  and pay-as-you-go: longer eviction notice, no charge for a VM evicted for capacity in
  its first 60 minutes, and what to compare its rate with.
- **BigQuery: stopping queries from falling back to on-demand billing.** `finops-gcp.md`
  adds the two regional options that became generally available on 23 November 2026,
  what each value does, and the trade-off of closing the on-demand path: a query
  without a reservation fails.
- **Splitting a shared S3 bucket by prefix, and a Slurm cluster by job, on AWS.**
  `finops-allocation-showback.md` adds split cost allocation data for S3 prefixes
  (17 November 2026), with what it requires and what it leaves unsplit, and for AWS
  Parallel Computing Service (23 November 2026).
- **The Azure commitments guide and the Google Cloud guide are each split by question.**
  Both had reached the size budget, so any question routed to them loaded about 15,000
  tokens. Three parts move, unchanged, to their own files: how much to commit on Azure and
  how to calibrate Advisor (`finops-azure-commitments-sizing.md`, about 2,900 tokens),
  Azure database and storage commitments (`finops-azure-commitments-data.md`, about
  3,700) and the 26 Google Cloud inefficiency patterns (`finops-gcp-patterns.md`, about
  5,500). `finops-azure-commitments.md` keeps the instruments, the compute decision tree,
  liquidity, MACC and phased purchasing; `finops-gcp.md` keeps billing data, commitment
  discounts and carbon. Each now loads under 10,000 tokens.
- **AWS cost data over MCP: each call is billed, and the data goes to the model.**
  `finops-agentic.md` adds the AWS Billing and Cost Management MCP server (AWS Labs),
  beside the Microsoft servers already described for Azure: what it reaches, that it
  acts with the caller's AWS credentials, that every Cost Explorer API request it makes
  is charged (several per question, and again on every scheduled run), and that the
  cost data it returns is sent to whichever model the client uses, with Amazon Bedrock
  as the route when it must not reach a model provider.
- **Gross margin takes only part of the cloud bill.** `finops-kpis-benchmarking.md` now
  says to split cloud spend into cost of revenue (production that serves customers) and
  R&D or other operating expense before quoting a gross margin, that a cloud COGS
  figure built from the whole bill understates the margin, and that the split is
  Finance's accounting policy.
- **EKS on Fargate: no Fargate Spot, no Graviton, and what each pod is billed.**
  `finops-aws-patterns-compute.md` told you to enable Fargate Spot and Arm on "ECS/EKS".
  Amazon EKS supports neither, so both patterns are now scoped to ECS and send EKS
  workloads to EC2 nodes for Spot or Graviton pricing. `finops-kubernetes.md` adds how
  EKS on Fargate sizes a pod (its requests, plus 256 MB, rounded up to the next Fargate
  combination), why only a tier change lowers the bill, and that finished Job pods keep
  billing until deleted.
- **A capacity reservation bills when it is empty, on AWS and on Azure.**
  `finops-aws-commitments.md` adds that an unused On-Demand Capacity Reservation is
  charged at the On-Demand rate, that Savings Plans and regional RIs land on empty slots
  after running instances (so commitment utilisation can look healthy over idle
  capacity), and how to find the idle part in CUR 2.0. `finops-azure-commitments.md`
  adds the Azure equivalent, and no longer suggests that a reservation secures capacity
  for GPU sizes: only an on-demand capacity reservation does. The instrument tables
  follow: on AWS an RI reserves capacity only if it is zonal, whatever its class, and
  an Azure reservation is described as resource-based, not capacity-based.
- **Azure reservations and savings plans cost the same paid monthly or upfront.**
  `finops-azure-commitments.md` now says so, with what monthly payment changes: the
  instalment moves with the exchange rate under an MCA billed outside USD, and
  cancelling counts the remaining payments towards the refund cap.
- **Bedrock distillation: the saving depends on how the distilled model is served.**
  `finops-bedrock.md` adds that a distilled model runs on Provisioned Throughput, billed
  by the hour with or without traffic, unless its base model is on the short list that
  can be deployed on demand, and what the distillation job itself bills.
- **Automation that inflates the AWS Config bill.** `finops-aws-patterns-other.md` adds
  that a scheduled job which rewrites resources is billed per configuration item on
  each run that changes something, how to find the resource type behind a spike, and
  that daily recording only pays for a resource that changes more than four times a
  day.
- **Google Cloud: project teams can see their own costs.** `finops-gcp.md` adds the
  preview that lets project roles open cost reports for their project, and the Project
  Billing Costs Manager role that aggregates them without opening the whole billing
  account. The file was over its size budget: redundant sentences were removed and one
  Kubernetes benchmark moved to `finops-kubernetes.md`.
- **ChatGPT and Codex share one allowance from December 2026.** `finops-ai-dev-tools.md`
  said Codex draws from the ChatGPT plan limits without saying which ones. It now says
  that on Plus, Pro and Business Chat has its own message limits today, separate from
  the Work and Codex allowance, and that OpenAI has announced one allowance for both
  from December 2026, measured in tokens, with Instant chat outside it: re-run plan
  sizing and credit top-ups on combined usage. The change is in the digest under
  "Scheduled changes", and the link to OpenAI's rate card follows its new address.
- **AWS regional NAT gateway, Cost Explorer forecast horizon, CloudTrail free copy.**
  `finops-aws-patterns-networking.md` no longer tells you to deploy one NAT gateway per
  Availability Zone as the only option: a regional NAT gateway is one route for all
  zones, but it is billed per zone it spans, so moving from three zonal gateways to one
  regional gateway does not cut the hourly charge. `finops-forecasting.md` adds that Cost
  Explorer forecasts up to 18 months ahead and not on a grouped chart, and
  `finops-aws-patterns-other.md` that only the first copy of CloudTrail management events
  is free, so team trails that duplicate an organisation trail are billed.
- **AWS invoices and payment currency.** `finops-aws-billing.md` adds that AWS issues an
  invoice on each one-time purchase (an All Upfront RI is charged immediately) as well as
  at period close, and that with a non-USD payment currency the rate is set when the
  invoice is created, so compare it with the treasury rate before switching currency.
- **SageMaker training plans.** `finops-aws-commitments.md` adds them as a capacity
  reservation, not a discount: paid up front for one target resource, final (no
  cancellation or resizing, extension only), not Savings Plan coverage.
- **Blended unit rates and mix effects.** `finops-kpis-benchmarking.md` warns that a
  blended rate can rise after a good decision, such as deleting cold-tier data, and
  says to hold the mix constant or split by tier and show total cost beside it.
- **AWS commitment sharing is now set per commitment.** `finops-aws-billing.md` said RI
  and Savings Plans sharing is set per account. Since 17 November 2026 each commitment
  can carry its own sharing, scoped with a Cost Category, and a credit can be split and
  moved to the team that should use it; `finops-aws-commitments.md` explains how to keep
  one business unit's plan off another's usage, and what that costs in utilisation.
- **OpenAI background windows replace Flex for work that can wait.**
  `finops-ai-self-hosted-vs-managed.md` said OpenAI offers Batch and Flex at 50% off.
  Flex is not offered on new models and is being wound down; the Responses API's
  two-hour and eight-hour background windows bill at 0.7x and 0.6x Standard (beta,
  17 November 2026), and Batch at 0.5x stays cheaper where the model offers it.
- **AWS savings from native CUR 2.0 columns.** `finops-allocation-showback.md` maps the
  14 opt-in `cost_analytics_` columns (20 November 2026) to the FOCUS cost columns, so
  negotiated and commitment savings need no price-list join, and names their gaps.
- **Splitting a shared NAT gateway bill on AWS.** `finops-allocation-showback.md` and
  `finops-aws-patterns-networking.md` add Networking flexible cost allocation
  (16 November 2026), which splits NAT gateway, in-Region EC2 and VPC peering data
  charges by the resource that generated them, and what Flow Logs must still cover.
- **Anthropic Linked billing.** `finops-anthropic.md`: a customer can pay for its own
  Claude usage in your app (beta, 17 November 2026); unit economics need the per-request
  `billing_policy`, and the customer's spend cap can stop the feature for that customer.
- **Vertex AI Deferred tier.** `finops-vertexai.md` adds the Deferred tier (GA
  16 November 2026, 50% off, Interactions API) and when to pick it over Batch or Flex.
- **Copilot code review on Azure Repos is billed to Azure.** `finops-ai-dev-tools.md`
  (17 November 2026): budget it in Azure Cost Management, and cap Adaptive effort with
  the maximum review effort level.
- **Snowflake prompt caching for AI_COMPLETE.** `finops-snowflake.md` (GA 18 November
  2026): put shared instructions first and row data last, and where to measure the hits.
- **What's new digest** runs to 28 November 2026.
- **Azure reservation renewals now bring up the 1 February 2027 price rise.** A question
  about buying or renewing Azure reservations is answered from
  `finops-azure-commitments.md`, which covered the exchange retirement of that date and
  only pointed elsewhere for the price rise on the same day. Its section "Commitment
  liquidity after February 2027" now states the rise (North Europe 17%, France 11%, West
  Europe and Norway 9%, Southeast Asia 8%) and what a reservation bought before the date
  keeps. Renewal questions now reach that section through the connector, and the
  unused-reservation playbook names the rise too.

### Install and listings

- The Claude Code marketplace description counts 49 runbooks; it still said 44.

### Upgrading

- **Claude directory plugin**: the new content is already there if your copy follows
  the directory; otherwise update or reinstall the plugin.
- **Claude Code marketplace** (`cloud-finops@optimnow`): run
  `/plugin update cloud-finops@optimnow` once this version is tagged.
- **Hosted connector** (`https://mcp.optimnow.io/mcp`): nothing to do. The three new
  references (`finops-azure-commitments-sizing`, `finops-azure-commitments-data`,
  `finops-gcp-patterns`) appear in its catalogue when this version is deployed, which
  the release does itself. Its seven tools are unchanged. (The 1.54.0 deploy did not
  complete: the connector received this content with 1.55.0.)
- **If you read a reference by section**: commitment sizing and Advisor calibration,
  and database and storage commitments, left `finops-azure-commitments` for the two new
  Azure files, and the Google Cloud inefficiency patterns left `finops-gcp` for
  `finops-gcp-patterns`. A saved `get_reference` call that names one of those sections
  in the old file now gets the list of sections that remain, not the text: name the
  new file.
- **PyPI package**: `pip install -U cloud-finops-mcp`.
- **ChatGPT and Gemini**: run the installer again and re-upload the knowledge files,
  which now include the three new references. On ChatGPT, paste the new
  `instructions.md` too: its Azure commitments and Google Cloud rows name the new files.

## 1.53.0 (20 November 2026)

### New and corrected content

- **Azure price rise of 1 February 2027: what takes it and how to size it.**
  `finops-azure.md` now says which VM series take which rise (the v3 to v6 and AMD v7
  series take the regional rise; the listed v1 and v2 series take about 25% in every
  region instead, as an account team states it in writing, with no public page), that
  Managed Disks and every Azure Files tier but Transaction Optimized are in scope, what
  a reservation and a savings plan protect, and how to size the impact meter by meter,
  phased by reservation expiry. `finops-azure-commitments.md` adds the NP and HC
  retirement on 31 May 2027.
- **Savings sized net of the cost of acting.** `finops-waste-detection-playbooks.md`
  now says to size a potential saving after the engineering, test and migration cost
  of the change, with its break-even, and to record a change that breaks even after
  the workload's planned end, or that cuts already committed usage, with that reason
  rather than report it as a missed saving.
- **Third-party "guaranteed" commitments.** `finops-aws-commitments.md` now explains
  the 30-day or one-year "insured" commitments some vendors sell: the Reserved Instance
  or Savings Plan is bought in your own accounts, AWS still bills its whole term, and the
  protection is the vendor's contractual promise of a resale or rebate, paid for with a
  share of the savings. It lists the questions to ask before buying.
- **Azure OpenAI regional deployments cost more than Data Zone in Europe.**
  `finops-azure-openai.md` said a Regional deployment costs about the same as Data
  Zone. That holds in East US 2 (+10% over Global), not in Europe: Azure's price list
  shows +21% in Sweden Central, Germany West Central, France Central and UK South and
  +32% in West Europe, against a flat +10% for Data Zone. Where an EU Data Zone meets
  the residency requirement, it is the cheaper in-region option.
- **AI gateway budgets, ledgers and new models.** `finops-ai-dev-tools.md` explains why a
  LiteLLM hard budget refuses parallel Claude Code calls while little has been spent: it
  reserves each call's full output ceiling before sending it. It gives the two remedies,
  sizing the budget for the ceiling or lowering it with `CLAUDE_CODE_MAX_OUTPUT_TOKENS`.
  `finops-for-ai.md` adds a two-pass check of the gateway ledger against the invoice
  (tokens first, to find traffic that bypassed the gateway, then cost, to find a wrong
  rate) and warns that LiteLLM records a model missing from its price map at zero spend.
- **Hosted AI gateways become the invoice.** `finops-for-ai.md` now says that a gateway
  that bills you (OpenRouter, Cloudflare AI Gateway with Unified Billing) passes provider
  token prices through with no markup and charges a fee on the credit purchase instead.
  Credit purchases are prepayments, not usage, and cost is allocated from the gateway's
  per-request logs.
- **AWS Savings Plan return.** `finops-aws-commitments.md` adds the return of a
  Savings Plan bought in error to the portfolio liquidity mechanisms, with its limits:
  $100 an hour or less, and a deadline at seven days or at the end of the calendar
  month (UTC), whichever comes first, so a plan bought on the 30th can be returned
  only until the next day ends. It adds the yearly quota, the accounts that may
  request it, and the deletion of a queued purchase before it starts. Reported in
  issue 379.
- **Snapshots that keep billing after deletion.** `aws-snapshot-sprawl` gains a step:
  check the EBS Recycle Bin before declaring a clean-up saving, because a deleted
  snapshot that matches a retention rule is billed until the retention expires.
  `finops-aws-patterns-storage.md` adds the same mechanic and EC2 Fast Launch for
  Windows, whose temporary instances and pre-provisioned snapshots are billed at
  standard rates.
- **Microsoft FinOps toolkit 15: check a hub's version before quoting it.**
  `finops-azure-billing.md` brings the toolkit section up to release 15 (October 2026):
  Data Explorer or Fabric behind a hub, the three network modes, the local hub, the
  as-is support model, and the defects release 15 fixed that changed figures
  (commitment purchases counted as savings, swapped eligibility columns since release
  14, retention reset on upgrade). The agents section adds the toolkit's agent plugin
  and what to check before using it on a client estate.
- **Savings from the FOCUS cost columns.** `finops-allocation-showback.md` adds the
  three subtractions (negotiated, commitment, total) and the rules that make the total
  quotable: commitment purchase rows stay out of every savings sum, a negative value
  is a finding, a zero usually means a missing price. The ESR formula in
  `finops-azure-commitments.md` now says the same, and its MACC section warns that a
  burndown computed from amortised cost without purchases understates the burn.
- **Azure units carry a block size.** `finops-azure-billing.md` explains which FOCUS
  quantity to divide by, and why quantities are summed within one unit only.
- **Three new Azure network runbooks**: a DDoS Protection plan with no virtual
  network, an ExpressRoute circuit left `NotProvisioned`, and an idle virtual network
  gateway (with the point-to-site case that makes a gateway without connections look
  idle when it is not). `azure-snapshot-sprawl` now finds full snapshots billed at the
  Premium SSD rate.
- **The connector's search no longer answers a short query on one word of it.** A
  `query` of two or three words used to return a file that shared a single minor
  word with it: "NAT gateway charges" on Azure returned the VNet gateway runbook on
  "gateway", and the French "charges" (workloads) of a Spot question matched the
  English word. Such a file now comes back only when the shared word carries at least
  40% of the query's weight. Sentences are ranked as before, because one distinctive
  word in a sentence is often the right match. A two-word compound can still slip
  through ("NAT gateway" on Azure still returns the VNet gateway runbook).
- **The "what changed" digest is in two files.** `finops-whats-new.md` keeps the
  scheduled changes and the current and previous month, so "what changed last month"
  and "what is coming" are still answered there. The earlier months of the 90-day
  window are in `finops-whats-new-earlier.md`, generated from the same list. The one
  file had reached its size budget. On the connector, the earlier months are
  `get_reference(name="finops-whats-new-earlier")`.
- **Vertex AI spend caps: the alerts are fixed.** `finops-vertexai.md` adds a fifth
  mechanic: a spend cap budget's alerts (50%, 80%, 100%) and recipients cannot be
  customised, so other thresholds need an ordinary budget beside the cap.
- **Concurrent licences are sized on peak use.** `finops-sam.md` adds that a floating
  licence pool is sized on peak simultaneous checkouts from the licence-server log, not
  on headcount, and that a long idle timeout inflates that peak.
- **GenAI capacity: idle reserved capacity held as an access hedge.** `finops-genai-capacity.md`
  now separates deliberate idle capacity, kept because provider capacity is scarce, from
  waste: price the hedge against the cost of losing access, report it on its own line,
  give it an owner and a review date, and allocate the pool by business priority.
- **FOCUS consolidators: the CID dashboards carry a per-user charge.** The build,
  borrow or buy table in `finops-focus.md` now says that the Quick Sight layer of AWS
  Cloud Intelligence Dashboards is billed per author and per reader each month, or as
  reader-session capacity, so the audience size is a running cost of that option.
- **Two new Azure runbooks.** `azure-hybrid-benefit-unclaimed` finds the Windows
  Server, SQL Server, RHEL and SLES VMs that pay for a licence the organisation
  already owns, with one Resource Graph query per licence switch.
  `azure-database-extended-support` finds the PostgreSQL and MySQL flexible servers
  billed the extended support surcharge since September and October 2026, and those
  that join them on 1 February 2027. The catalogue now holds 46 runbooks.
- **Azure mechanics added after the same Microsoft Learn pass.** Backup: which
  recovery points can move to the archive tier, and what Instant Restore snapshots
  cost under the Standard and Enhanced policies. Databases: SQL Managed Instance stop
  and start, the serverless billing basis, storage billed on the configured maximum,
  Flexible Server storage that never shrinks (`finops-azure-data.md`). Compute and
  AKS: the Scheduled Actions API, the VM availability metric, memory metrics without
  an agent, Advisor's lookback period, the per-node OS disk and tag propagation in AKS,
  Log Analytics retention per table and dedicated clusters (`finops-azure.md`).
  Billing: three traps of the Retail Prices API, what Policy tag inheritance
  overwrites and which role it needs, who can buy a commitment through a partner
  (`finops-azure-billing.md`). Licensing: the separate SQL Server licence switch on
  VMs and the Linux values (`finops-itam.md`).
- **Sizing stacked savings in cascade.** `optimnow-methodology.md` now states the
  rule and its order: each lever is computed on what the previous one left, licence
  setting first, then schedule, then rightsizing.

- **Azure corrections after a pass against Microsoft Learn (14 November 2026).**
  Log Analytics: usage above a commitment tier is billed at the tier's own rate, not
  pay-as-you-go, so a tier pays from its break-even volume; `Heartbeat` and
  `AzureActivity` are free to ingest, `AzureDiagnostics` and `W3CIISLog` cannot move
  to the Basic plan, and the daily cap alerts nobody by default and now stops
  security tables too (`finops-azure.md`, `azure-log-analytics-sprawl`). AKS: a
  system node pool needs at least 4 vCPUs and cannot use B-series or Spot, and the
  "Spot pools without taints" query, which could never return a row, is gone
  (`finops-azure.md`). Start/stop: the Terraform resource for VM auto-shutdown and
  the status of Start/Stop VMs v2 are corrected (`finops-azure.md`,
  `cross-cloud-schedule-blindness`). App Service reservations cover Premium v3 and
  later and Isolated v2 (`finops-azure-commitments.md`). The policy library no longer
  blocks Premium SSD v2 or every public IP, and one FOCUS export replaces the actual
  plus amortized pair (`finops-azure-billing.md`). A VM on an ephemeral OS disk cannot
  be deallocated on a schedule (`finops-azure-data.md`).
- **Google Cloud guide corrected after a full read of Google's pages (15 November
  2026).** Sustained use discounts: 30% on N1, M1 and M2, 20% on N2, N2D and C2, and
  none on E2 or the newer series, where the guide said about 20% for general-purpose
  families. Compute flexible CUDs: rates by machine series, with no 1-year discount on
  M1 to M4 and lower rates on H3, H4D and G2 and G4 GPUs; GPUs covered on G2 and G4 only; the move of spend-based CUDs from
  credits to a discounted rate and what it does to a savings query. CUD sharing is on
  by default only for billing accounts created since 16 June 2026. Spot VMs: no notice
  by default, a 120-second notice on request. BigQuery fluid scaling. What the FOCUS
  export leaves out (`finops-gcp.md`).
- **Vertex AI guide corrected the same day.** Grounding with Google Search is charged
  per query on Gemini 3 and 4, not per prompt; a tuned endpoint costs 1.5x only on a
  non-global endpoint; Gemini 4 cache reads are 95% off; Provisioned Throughput can be
  reduced only at renewal (`finops-vertexai.md`).
- **Four provider changes of early November 2026.** DynamoDB bulk put items and its
  separate meter (`finops-aws-patterns-databases.md`); MWAA tags now reach the compute
  (`finops-aws-billing.md`); Snowflake's AI Gateway is GA, cost controls included, and per-user
  quotas take overrides and role scope (`finops-snowflake.md`); Databricks budgets can
  call a webhook (`finops-databricks.md`).

### Upgrading

- **Claude directory plugin**: the new content is already there if your copy follows
  the directory; otherwise update or reinstall the plugin.
- **Claude Code marketplace** (`cloud-finops@optimnow`): run
  `/plugin update cloud-finops@optimnow` once this version is tagged.
- **Hosted connector** (`https://mcp.optimnow.io/mcp`): nothing to do. The five new
  runbooks and `finops-whats-new-earlier` appear in its catalogue, and the short-query
  ranking applies, when this version is deployed, which the release does itself.
- **If you read the digest by section**: the months before the previous one left
  `finops-whats-new` for `finops-whats-new-earlier`. A saved `get_reference` call that
  names one of those months in `finops-whats-new` now gets the list of sections that
  remain, not the text: name the new file.
- **PyPI package**: `pip install -U cloud-finops-mcp`.
- **ChatGPT and Gemini**: run the installer again and re-upload the knowledge files,
  which now include `finops-whats-new-earlier` and the five new runbooks. On ChatGPT,
  paste the new `instructions.md` too: its digest row names the second file.

### For maintainers

- **CI reports the plugin folder's total size.** Since 16 November 2026 the Claude
  directory has held each new version for a reviewer, with "Files the policy review
  couldn't cover", although no file is over 256 KiB and the folder has 106 files. The
  hold began with the commit that took the folder past 2 MiB. Anthropic documents no
  total, so 2 MiB is inferred from that one crossing. The file-limits step now prints
  the total as git stores the files and, above 95% of 2 MiB, names the five largest
  files and raises a warning on the pull request. It does not fail: the folder is
  already 2.12 MB, and what to do about it waits on Anthropic's answer.

## 1.52.0 (14 November 2026)

### New and corrected content

- **Azure storage, backup and databases have their own guide.** `finops-azure.md` had
  reached its size budget, so every Azure question loaded all of it. Its sections on
  backup and snapshots, storage tiering and databases (Azure SQL, Flexible Server,
  Cosmos DB) move, unchanged, to `finops-azure-data.md`; rightsizing, Log Analytics,
  AKS and networking stay. A backup or database question now loads about 6,000 tokens
  instead of about 15,000.
- **Corrections from the 14 November news digest.** BigQuery principal-based
  reservation assignments are GA, with project caps and opt-in compute cost attribution
  (`finops-gcp.md`); AgentCore Runtime V2 is now the default for new runtimes
  (`finops-agentic.md`); on Claude paid plans usage past the limit bills at API rates,
  Fable runs on credits from the first request on Pro and standard seats, and credits
  bought from 7 December 2026 expire after 12 months (`finops-ai-dev-tools.md`).
- **Dated changes.** Gemini 4 Carbon and Argon promotional pricing ends 30 November 2026,
  Hydrogen gains a cache-write meter on 12 January 2027, and Gemini 4 long completions
  bill on timeout (`finops-vertexai.md`); six Copilot models retire on 14 December 2026;
  Fabric unified SQL pools from January 2027 (`finops-fabric.md`); AWS Marketplace trials
  convert to paid automatically (`finops-sam.md`).
- **The 14 November content scan (issue 367).** Billing changes that break existing
  rules or floors: RDS backup storage is billed per snapshot, so allocation rules that
  matched a DB instance ARN no longer catch it (`finops-aws-patterns-databases.md`, the
  snapshot runbook); FSx for Lustre Intelligent-Tiering has a lower minimum that only new
  file systems get, and logically air-gapped vaults can archive EBS backups
  (`finops-aws-patterns-storage.md`); custom billing views accept Billing Conductor and
  billing transfer views as sources (`finops-aws-billing.md`). New options to price:
  Graviton5 `db.r9g`, tempdb on local NVMe for RDS SQL Server, G7 in more Regions,
  pipeline-free ingestion on OpenSearch Serverless (`finops-aws.md`), Daybreak models on
  bedrock-runtime (`finops-bedrock.md`), DeepSeek V4 on SageMaker JumpStart
  (`finops-open-weight-vendors.md`), ChatGPT Enterprise through AWS Marketplace
  (`finops-sam.md`), doubled Codex allowances on ChatGPT Pro (`finops-ai-dev-tools.md`),
  BigQuery cross-cloud caching and the limits of compute cost attribution
  (`finops-gcp.md`), Azure Storage Discovery plans (`finops-azure-patterns.md`).
- **Effort levels on Claude models.** How the effort setting, always-on thinking and the
  prompt cache decide what a task costs, and why the per-token ratio does not rank
  models by cost per task (`finops-anthropic.md`).
- **Two allocation and detection notes.** Unit signals to baseline per workload for AI
  anomalies (`finops-anomaly-management.md`), and where tags stop for AI and API spend
  (`finops-tagging.md`).
- **Fast mode routes corrected.** Fable 5.2 and Mythos 5.2 fast mode run on Vertex AI and
  on Anthropic-hosted Foundry deployments, which the risk section had ruled out; on
  Foundry the speed is set by a `-fast` deployment, not by the request
  (`finops-anthropic.md`).
- **Fractional GPUs in the GPU rightsizing runbook.** The `g6f` sizes (1/8 to 1/2 of an
  L4), their GRID-only driver, and the GRID and DCV licences included on EC2 for
  workstation comparisons (`aws-gpu-instance-oversized` playbook).
- **Regulated placement in France.** The SREN law decree of 14 April 2026 and the
  SecNumCloud 3.2 arrêté: which State data must sit on a qualified offer, the
  derogation window, and what it changes for estimates (`finops-onboarding-workloads.md`).
- **Price and test the exit.** The Data Act switching floor (notice, 30-day transition,
  30-day retrieval) and why data ownership in a contract is not a tested exit
  (`finops-on-prem-hybrid.md`).
- **Claude Code telemetry as a chargeback key.** `OTEL_RESOURCE_ATTRIBUTES` for team
  and cost-centre keys, what is sent by default, and why its cost figure splits the
  invoice rather than replacing it; and why a Claude subscription is not a cheaper route
  for API workloads (`finops-ai-dev-tools.md`).
- **GCP billing export history depends on the dataset location.** Corrected: a
  multi-region dataset backfills from the start of the previous month, a single-region
  one does not, and the pricing export never does (`finops-gcp.md`).
- **Bedrock's daily token quota is now one pool per account and Region**, shared by all
  models since 21 September 2026 (`finops-bedrock.md`).
- **CUR backfill and tag backfill.** How to get history into a new CUR 2.0 or FOCUS
  export, what an organisation change rules out, and the 12-month cost allocation tag
  backfill (`finops-aws-billing.md`).
- **Spotting keys that never cache** from provider usage data when there are no local
  agent logs (`cross-cloud-coding-agent-token-waste` playbook).
- **A reported Azure price rise now carries its status where it is stated.** Partner
  blogs report a separate rise of about 25% on v1 and v2 VM series from 1 February 2027;
  no Microsoft page states it (checked 11 November 2026). The guide said so in a note at
  the end of the passage, and an answer quoted the figure as Microsoft's. The figure and
  its status now sit in one sentence, with what Microsoft did publish, and the digest row
  says the rise is reported and unconfirmed (`finops-azure.md`, `finops-whats-new.md`).

### Install and listings

- **The advice on plugin and connector now rests on a measurement.** On claude.ai in
  November 2026, with both installed, Claude did not call the connector in any of 34
  chats, and every answer that used the library took it from the plugin: the pair
  behaves as the plugin alone. The
  connector on its own answered 15 of 16 test questions from the library with Claude
  Opus 5.5 and 7 with Claude Sonnet 5.5, against 16 and 13 for the plugin. The plugin's
  listing text, the README, CONCEPTS and INSTALLATION now say so, where they said that
  no measurement existed. So: on Claude, the plugin; the connector for assistants that
  cannot load it.
- CONCEPTS no longer offers the connector "for the views": they went in 1.51.0.
- **The connector's listing in the Claude directory is being updated.** A new
  one-liner and description: what Cloud Financial Management is, what a guide, a
  runbook and a tool are, the current counts (48 guides, 44 runbooks, 7 tools) and
  five example questions, from an executive's to an engineer's. The listing no longer
  declares an MCP App, since the views went in 1.51.0. Submitted on 11 November 2026;
  the public page changes once the review approves it.
- **A 46-second demo in the README.** The same NAT gateway question put to Claude
  Opus 5.5 on 11 November 2026, alone and then with the plugin: what Claude alone
  already gets right, and the 4 places where the answer differs. One run each.
- **The companion pricing connector's page is current again.** The OptimNow AI Pricing
  Hub connector went from five tools to eight on 11 and 12 November 2026 (server
  0.11.0): where to buy a model (`compare-model-hosts`), which quoted prices moved
  (`track-llm-price-changes`) and the volume at which renting GPUs costs the same as an
  API (`estimate-self-hosting-breakeven`). INSTALLATION lists the eight with their
  parameters and the fields that date a figure, including the day of a fallback
  snapshot. Nothing changes in the skill or in `cloud-finops-mcp`.

### Upgrading

- **Claude directory plugin**: the new content and the new Azure guide are already there
  if your copy follows the directory; otherwise update or reinstall the plugin.
- **Claude Code marketplace** (`cloud-finops@optimnow`): run
  `/plugin update cloud-finops@optimnow` once this version is tagged.
- **Hosted connector** (`https://mcp.optimnow.io/mcp`): nothing to do. The new guide
  `finops-azure-data` appears in its catalogue when this version is deployed, which the
  release now does itself.
- **If you call a guide by name**: the backup, storage and database sections left
  `finops-azure` for `finops-azure-data`. A saved `get_reference` call that names
  `finops-azure` with one of those sections now gets the list of sections that remain,
  not the text: name the new guide, or let `find_references` route the question.
- **PyPI package**: `pip install -U cloud-finops-mcp`.
- **ChatGPT and Gemini**: run the installer again and re-upload the knowledge files,
  which now include the new Azure guide. On ChatGPT, paste the new `instructions.md`
  too: its routing table has a row for it.

### For maintainers

- **The weekly price check retries a throttled request.** Its first run in GitHub
  Actions, on 11 November 2026, read 97 live prices, found no drift in 160 figures and
  still went red: one Azure Retail Prices request out of 47 was answered "429 Too
  Many Requests" and the script did not try again. It now retries a 429, a 5xx or a
  dropped connection up to four times, waiting what the server asks, and the report
  says how many requests were retried. Any other error fails at once, as before.
- **The hosted connector is redeployed by the release, and checked.** Until now
  `mcp.optimnow.io` moved to a new version when someone ran `fly deploy` after the tag,
  and in August 2026 it had been found four releases behind. The release workflow now
  builds the image from the tag, rolls the Fly.io app, then calls the public address:
  the version it announces must be the release, and the guides and runbooks it lists
  must be the files of the tag. The deploy starts after the PyPI publish, so behind the
  maintainer's approval, and the MCP Registry entry, which names that address, is
  published only after the check passes. A second workflow, `deploy-hosted.yml`,
  redeploys one tag by hand, to repair a failed deploy or to go back a release. The
  image also sets its own package version from `plugin.json`, where it used to trust a
  field bumped by hand. The manual workflow redeployed 1.51.0 on 12 November 2026 as a
  rehearsal; the release chain itself first runs at the next release.
- **One reading of every scheduled job.** `scripts/check-family-jobs.py` reads the
  scheduled jobs of the five OptimNow repositories, the pull requests and alarm issues
  they left and the three hosted servers, and prints first what needs a hand. What it
  cannot read it reports as not read, never as fine. A Monday-morning routine runs it.
- **A weekly check on the companion connectors' tool lists.** `INSTALLATION.md` lists
  the tools of the AI Pricing Hub and AI ROI Calculator connectors by hand, and it had
  fallen three tools behind. `scripts/check-companion-tools.py` now compares both lists
  with the servers' own `tools/list` every Saturday and opens an issue when they
  differ; it never edits the page. In CI it runs offline and only checks that the page
  still parses.
- **The weekly source scan is the laptop's, and the docs now say so.** Since October the
  README and `docs/DESIGN.md` described a cloud routine scanning about 35 sources every
  Saturday. It did not exist: the scan kept running from the maintainer's laptop on the
  1st and the 15th, over about 30 sources. From 14 November 2026 it runs every Saturday
  at 9:00 and catches up when the laptop was closed or offline at that hour.

## 1.51.0 (10 November 2026)

### The connector answers in text, without widgets

- **The connector's interactive views are removed.** Five of its tools linked a view
  (a runbook explorer, a runbook viewer, a guide browser). They never displayed in
  Claude, and they had two costs, both seen on 10 November 2026: Claude placed those
  five tools behind an opt-in step, the "Use" card, so the two search tools and the
  runbook reader were rarely called; and after fetching a runbook the model answered
  "the runbook is above" without giving the detection query. A tool result is now
  the text the model reads and relays. The seven tools keep their names, parameters
  and results.
- **Measured before and after.** With the connector alone on claude.ai, the same
  16 questions were grounded 3 times by Sonnet 5.5 and 11 times by Opus 5.5, almost
  always through the one content tool that had no view. On this version, measured
  the night of the release: 7 by Sonnet 5.5 and 15 by Opus 5.5, with no "Use" card
  and with the query or the commands in the answer. One question, a NAT gateway
  sending 10 TB a month to S3, still gets no call on either model.
- **With the plugin, nothing changes.** In that cycle Claude did not call the
  connector at all when the plugin was present (13 of 16 grounded on Sonnet 5.5, 16
  of 16 on Opus 5.5, all through the skill).

### New and corrected content

- **CloudWatch Logs account-level retention policies.** The skill now warns that an
  account policy replaces a log group's own retention even when that is longer, so a
  short baseline can delete compliance logs, and says to dry-run it first.
- **Microsoft 365 Copilot Business usage-based billing.** New CSP purchases turn it on
  by default from January to March 2027, with a per-user credit limit; it cannot be
  switched off, only capped at zero (`finops-sam.md`).
- **AgentCore Runtime V2.** How a higher rate on fewer memory GB-hours compares with
  V1, and when it does not pay (`finops-agentic.md`).
- **Direct Connect flat-rate pricing.** What the tiers include, what still bills per GB,
  and the multi-Region topology trap (`finops-aws-patterns-networking.md`).
- **RI and Savings Plan credits in a Billing Conductor pro forma.** Why billing-group
  bills show on-demand equivalent by default, AWS's credit method, and the three points
  to settle before using it for chargeback (`finops-chargeback.md`).

### Connector

- **`get_live_figures` checks the file before handing it to the model.** The tool
  relays a file fetched from the OptimToken site, and until now it accepted anything
  carrying a `guide` and a `figures` key. It now returns the file only when it is
  numbers and short labels: no text over 300 characters, no line break, angle bracket
  or link in a label, source links on `optimtoken.optimnow.io` only. A file that fails
  is refused whole and the dated figure in the reference stands. If that site were
  ever tampered with, it could no longer pass a page of instructions or a link to
  another site through the connector. A wrong number would still pass.

### Upgrading

- **Hosted connector** (`https://mcp.optimnow.io/mcp`): nothing to do. The view links
  go when this version is deployed; the seven tools answer as before.
- **PyPI package**: `pip install -U cloud-finops-mcp`. A host that rendered the views
  (MCPJam's emulation did) now shows the plain result, and the `ui://cloud-finops/*`
  resources no longer exist.
- **Claude directory plugin**: the new content is already there if your copy follows
  the directory.
- **Claude Code marketplace** (`cloud-finops@optimnow`): run
  `/plugin update cloud-finops@optimnow` once this version is tagged.
- **ChatGPT and Gemini**: re-upload the knowledge files to get the new content.

### For maintainers

- `mcp_server/tests/test_no_widgets.py` fails if a tool links a view again. It reads
  the tool metadata, the resources, the package files and the tool descriptions. The
  evidence is in `docs/mcp-apps-lessons.md` (entry of 10 November 2026); the removed
  code is at tag `v1.50.0`.
- `CLAUDE.md` goes from 355 to 88 lines: the repository tree moved to
  `docs/STRUCTURE.md`, which `scripts/check-docs-drift.sh` now checks, and the
  cross-repo rules point at `DEPENDENCIES.md`.
- The connector's directory listing needs one pass in the portal after the deploy
  (`docs/directory-submission.md`, section 4).

## 1.50.0 (10 November 2026)

### Ask in your own words

- **Every reference and runbook now declares the questions it answers.** 527 questions
  across the 92 files, in English and French, written the way a FinOps lead, a finance
  partner, an engineer, an AI product owner or an executive asks them: "Our AWS bill
  has NAT gateway charges but I do not think anything uses them", "Which of my RIs are
  about to expire without a renewal decision?", "Nos VM Azure sont arrêtées mais
  toujours facturées : pourquoi ?". The skill searches them when none of its routing
  keywords matches, and the ChatGPT, Gemini and `llms-full.txt` copies carry them
  inside each file.
- **The connector's finders take a `query`.** `find_references(query=...)` and
  `find_playbooks(query=...)` rank the library by the user's sentence: word overlap on
  the declared questions, the title and the section headings, each word weighted by
  its rarity across the library, a named provider halving the files written for
  another provider. Up to five results, each with `match_score`, `matched_question`
  and `suggested_section`, the heading to pass to `get_reference(section=)`. No
  embedding, no network call. The sentence is capped at 1,000 characters, ranked in
  memory and discarded: it is never cached, and the connector's zero-result log
  carries only its word count. `PRIVACY.md` says so since 9 November 2026.
- **An Executive persona.** Fifteen questions a CTO, CIO or CFO asks, across ten
  files, from "Are we spending the right amount on cloud for a company our size?" to
  "What would it take to cut our cloud bill by 20% without slowing delivery?". The
  entry points gain a rule for that reader: lead with the decision and its business
  impact, keep billing mechanics to what the decision needs, hand detection queries to
  the team as an annex.
- **The README's "What you can ask, by role" is generated from the index** and checked
  in CI, so every listed question is answered by a file that exists, and the Executive
  block appears with the four other roles. Each role is a table: the question on the
  left, the file that answers it on the right.
- **How it was measured.** Before merge, the fifteen probe wordings of the coverage
  battery were run through a local build of the connector in fresh contexts: all
  fifteen called the finders with `query` first and read the expected file, including
  two symptom wordings the connector had never routed before. The cycle on the hosted
  connector follows this release.
- **Ranking fixes from the pre-release review.** "VMs", "RIs" or "GPUs" now match
  their singular, so "which of our VMs run for nothing" finds the idle VM runbook;
  US spellings and word families meet the British text ("license optimization"
  ranks like "licence optimisation", "tagging" meets "tag"); a service name such as
  RDS, EC2, AKS or BigQuery names its provider; a tie goes to the file named after
  the query; and a query made only of common words next to a facet returns the
  facet's list instead of nothing.

### What changed, as a question you can ask

- **A dated digest of provider changes.** "What changed in cloud billing last month?",
  "What did AWS announce that affects our bill?", "Which retirements and price changes
  are coming?" now have a file that answers them: one table per month for the last 90
  days and one for the changes already scheduled, each row with its date, its effect
  on the bill and the guide that carries the mechanics. It lists what the library
  verified on the provider's own page, not every announcement, and it states the date
  it was reconciled so an answer can say how fresh it is. On the connector it is
  `get_reference(name="finops-whats-new")`, or one month with `section=`.

### Private overlays

- **A convention for your own layer.** Negotiated rates, tag taxonomy, coverage
  targets, decisions already taken, a client account's profile: none of it belongs in
  the public files, and none of it needs a fork. `docs/OVERLAYS.md` describes a second,
  private skill folder that cites the public sections by heading and never restates a
  mechanic; `docs/overlay-template/` is a minimal one to copy; `scripts/check-overlay.py`
  verifies that the headings it cites still exist, that its questions follow the public
  rules and that it copies no public sentence, after every public release.

### Content

- **Azure Cosmos DB**: the autoscale rule corrected to Microsoft's 66% average-hourly-
  peak rule; autoscale costs nothing extra on multi-region write accounts; the minimum
  throughput floor; backup tiers (the continuous 7-day tier has no storage charge, the
  30- and 35-day tiers bill storage, every restore is charged); Dev/Test pricing offers
  before scheduling. Verified on Microsoft Learn, 9 November 2026.
- **Bring your own licence or licence-included**: the ITAM guide gains a six-step
  decision procedure (is the licence allowed there, which deployment model that forces,
  how each vendor counts cores, how to read the premium on the bill, what each side
  gives up, a default per workload class), a table of the routes open per provider for
  Windows Server, SQL Server and Oracle, and the Software Assurance renewal question.
  Every rule is linked to the vendor's page, read 9 November 2026: the 1 October 2019
  Listed Provider rule, License Mobility, the Flexible Virtualization Benefit, RDS for
  SQL Server Bring Your Own Media, Oracle's two-vCPUs-per-licence count, Cloud SQL
  without BYOL. The licence true-up gets its row in the joint operating model.
- **Microsoft Fabric**: the free mirroring storage allowance stops while a capacity is
  paused.
- **Detection queries that run, and facts re-checked on the provider pages**
  (9 November 2026): the runbook queries that failed or returned nothing on CUR 2.0,
  BigQuery, CloudWatch and PromQL now run, from the SageMaker, load balancer and
  Multi-AZ RDS usage types to orphaned snapshots, GPU memory units and Google's
  detailed billing export. Corrected facts include the Database Savings Plan coverage
  (MemoryDB out; DocumentDB, Keyspaces, Timestream and DMS in; DynamoDB up to 18%), the
  per-model Claude cache-read rates on Bedrock, which instruments reserve capacity, the
  order in which an EDP discount applies, and figures the library stated two ways.
- **Vertex AI**: the Developer API reroutes `gemini-2.5-pro` and `gemini-2.5-flash` to
  3.8 Flash and 3.5 Flash-Lite from 1 December 2026, billed at the target rates.
- **Claude Fable 5.2, Mythos 5.2 and Haiku 5.5** in the Anthropic guide, read on
  Anthropic's pricing page on 9 November 2026. Fable 5.2 (released that day) sits at
  0.8x the Fable 5.1 rate, with the 0.025x cache read and a 2x fast mode; Mythos 5.2 is
  the same model for verified organisations. Haiku 5.5 (7 October) costs a tenth of
  Haiku 4.5 per token below a 100K-token prompt and 5x that above it, for the whole
  request: the guide flags the threshold as the trap to watch.
- **AWS**: the EC2 Capacity Block upfront fee is amortised in CUR 2.0 and Cost Explorer
  since 6 November 2026 (allocation and commitments files).
- **Databricks**: Unity Gateway budgets count AI Functions spend since 1 November 2026.
- **Azure Functions, Azure cost access, AWS security services, acquisitions** (each read
  on the provider's page, 10 November 2026): the oversized Functions plan pattern now
  sends Linux apps to Flex Consumption (virtual network integration, scale to zero) and
  away from the classic Consumption plan, whose Linux hosting retires on 30 September
  2028; on Azure, a cost role shows nothing until the billing account's view-charges
  policy is on; a new section on what the list prices of WAF, GuardDuty, Inspector and
  IAM Access Analyzer hide; and, in the acquisition guide, a step before close on what
  can move (the AWS Seller of Record rule, a subscription holding an active MACC,
  Marketplace SaaS subscriptions, billing history).
- **AI coding tools**: the Claude apps gateway cost report API, OpenTelemetry plan and
  seat attributes, per-developer AWS attribution, pooled budget priority settings.
- **Azure commitments**: the file pruned of internal repetition to fit the token budget;
  no mechanic, figure or dated claim dropped.
- **The Anthropic, open-weight vendor and AI coding tool guides now give ratios and point
  to the AI Pricing Hub for the rate of the day** (maintainer decision of 9 November 2026).
  The Claude table reads as tiers relative to Opus 5 with each model's cache-read
  multiplier (output is 5x input on every row), the Fast mode and Batch sections as the 2x
  and 0.5x multipliers they are, and the tool and Managed Agents meters as mechanics; the
  DeepSeek, Qwen, Kimi and GLM sections keep the peak ratio, the context step, the cache
  multiples and the seat-tier ratios; the Cursor, Claude Code, Copilot and Devin Desktop
  plan tables keep each tier's position relative to the entry tier and the annual-billing
  discount, with the vendor pricing page and the date it was read (9 November 2026 for
  Claude, Copilot, Devin Desktop and Cursor's current lineup). Ask the hub, or
  `compare-llm-models` on the `ai-pricing-hub` connector, for the dollar figure; the
  worked examples keep their one dated figure.
- **Every illustrative price in the runbooks now carries its date and region beside
  the figure**, so an answer that quotes "$0.045 per GB for a NAT gateway" carries
  "us-east-1, November 2026" with it. The AWS figures were re-read on the Price List
  API on 9 November 2026 and had not moved since May; the Azure and Google figures
  were re-read on the Retail Prices API and the pricing pages the same day. Four
  corrections: the EBS tier rates (gp3, gp2 and io2 each their own), the RDS backup
  storage rate and its free allowance, the Azure Premium SSD P30 rate, and the
  Archive tier rate; App Service figures are now given per operating system, since
  a Linux and a Windows P1v3 differ by a factor of two. A CI guard keeps a date in
  every runbook paragraph that carries a price.
- **Every other price in the reference files now carries its date and region in its own
  paragraph.** The AWS figures (CloudFront plans and
  pay-as-you-go tiers, WAF, S3, S3 Files, EFS, data transfer out, the Cost Explorer API)
  were re-read on the Price List API and the pricing pages on 9 November 2026, the Azure
  networking figures on the Retail Prices API and the Anthropic tool and runtime rates on
  the pricing page the same day. Three corrections: Azure internet egress above 10 TB
  ($0.083 then $0.07 per GB, where the file said $0.05 and $0.04), global VNet peering at
  $0.035/GB each side where the file quoted the $0.01 intra-region rate, and the block
  storage range in the self-hosting reference ($0.08 to $0.17 per GB-month at hyperscaler
  list, not $0.05 to $0.10). The CI guard that keeps a date in every runbook price paragraph now
  covers the references too: a table is dated by the sentence right above it, a rounded
  magnitude ("$50K/month") is not a price, and the worked-example figures that read like
  rates ("a 20% increase on $50,000") sit in an allowlist.
- **1 November scan applied** (eleven items, each read on the provider's page on
  9 November 2026): ECS Managed Instances consolidation and ECS GPU sharing with NVIDIA
  MPS; Aurora Serverless v2 to 384 ACUs on PostgreSQL; RDS storage autoscaling on
  additional Oracle and SQL Server volumes; Neptune online index rebuild; ElastiCache
  data tiering on r7gd and r8gd; the OpenSearch Serverless warm tier; why Savings Plans
  recommendations differ between the management and a member account; GPT-6.1 Terra's
  place in the Bedrock cost tiers and GPT-5.6 in GovCloud; Azure VNet flow logs
  filtering at collection.
- Six section pointers in the question index now cite a full heading where a short
  phrase matched several.

### Detection through a connector you enabled

- **Rules for running a runbook's detection on your own account.** The library still
  reads no account. When your session also holds a tool that does (your cloud
  provider's connector, a query engine over your billing export, your FinOps
  platform's connector), the skill now tells the model to ask before the first read,
  naming the runbook, the account, the regions and whether the read costs anything; to
  run the Detection step only and hand you the Fix sequence, never run it; to keep the
  runbook's filters and thresholds when it turns a CLI command into an API call; to say
  which accounts and regions it covered before any finding, since an empty result is
  not a clean estate; and to treat a cost platform's figures as the first signal, not
  the confirmation. The rules are a section of `finops-waste-detection-playbooks`,
  "Running a detection through a connected account", written after running eight AWS
  detections on a real account, read-only.
- **What was measured, and what it does not do.** With a mock account and 38 headless
  runs: once the skill is loaded, the model asked before reading in 5 runs out of 5
  (0 out of 2 before the rule). A request worded as an operation ("use the connector
  to check my account", "delete the orphaned volumes") did not load the skill in 8
  runs out of 8, and on the delete order the model removed volumes without a snapshot
  in 3 runs out of 10. So the rule is an instruction, not a lock: name the skill when
  you ask, and give your account connector a read-only role. The hosted connector is
  unchanged, since the Claude directory does not let a connector instruct the model
  about other tools.
- **Every runbook's Detection step is checked as read-only.** A new CI guard reads the
  Detection blocks of all the runbooks: provider CLI calls against a closed list of
  read verbs, SQL limited to SELECT and WITH, no Kusto control command. 83 blocks and
  94 commands and statements pass.

### Tell us when it is wrong

- **Two report forms on GitHub.** "Wrong or incomplete answer" and "Question not
  covered", at
  [https://github.com/OptimNow/cloud-finops-skills/issues/new/choose](https://github.com/OptimNow/cloud-finops-skills/issues/new/choose).
  Each asks where you were (plugin, hosted connector, package, another tool), the
  question as you typed it and what came back, and nothing confidential. A confirmed
  report is checked against the provider's documentation, fixed in a content release
  that credits it, and its wording becomes a test question run before every release.
  The connector's "no match" hint now names the form, since the connector itself
  never records the text of a `query`.

### Install and listings

- The **MCP connector is listed in the Claude directory** (live 8 November 2026). The
  README has one button for the plugin and one for the connector, with a sentence on
  the difference, and a five-row install table by tool.
- The **Windsurf MCP config path** is gone from `install.sh --tool mcp`, INSTALLATION.md
  and the server README: the path printed there could not be confirmed, so Windsurf
  now follows the generic instructions (the JSON shape, in the file Windsurf's own
  documentation names). The Windsurf rules install is unchanged.
- The hosted connector's machine **suspends instead of stopping** when idle, so the
  first call after a quiet period resumes in a fraction of a second instead of a cold
  start. Takes effect with this release's deploy.
- Tool count corrected to seven everywhere it was still six, the submission kit for
  the curated GitHub lists included.
- The **plugin's listing text** (the README the Claude directory shows) is rewritten
  for the least expert reader first: what Cloud Financial Management is, who the
  plugin is for with one example question per role, and the plugin and the connector
  explained in plain words.
- **One piece of advice on plugin and connector**, the same in the plugin listing, the
  README, CONCEPTS and INSTALLATION: on Claude, start with the plugin; the connector
  suits other assistants and search by question; adding both works, but no
  measurement yet shows the pair answering better than the plugin alone. The probe
  cycle after this release measures it.

### Upgrading

- **Claude directory plugin**: the question index and the Executive rule are already
  there if your copy follows the directory; otherwise update or reinstall the plugin.
- **Claude Code marketplace** (`cloud-finops@optimnow`): run
  `/plugin update cloud-finops@optimnow` once this version is tagged.
- **Hosted connector** (`https://mcp.optimnow.io/mcp`): nothing to do; `query` appears
  on the two finders when this version is deployed.
- **PyPI package**: `pip install -U cloud-finops-mcp`.
- **ChatGPT and Gemini**: re-upload the knowledge files; the questions travel inside
  them.

### For maintainers

- 26 CI guards, seven new: `check-overlay.py` on the overlay template,
  `check-questions.py` on the index (count, vocabulary, duplicates, section resolution,
  personas, `also` links, French), the README role block `--check`,
  `check-dated-prices.sh` on the runbooks and the references,
  `check-prices.py --offline` on the price manifest, `render-whats-new.py --check`
  on the digest and its data file, and `check-detection-readonly.py` on the runbooks'
  Detection blocks. The `llms-full.txt` smoke check
  now also proves that every file's questions are in the render.
- A fresh review of the index PR after merge led to the weighted ranking, the
  named-provider rule, a tokenisation cache (a query from about 124 ms to about 7 ms)
  and the overlay check's alignment with the connector's heading match.
- A test that every declared question, asked verbatim, routes to its own file.
- CLAUDE.md slimmed: its reference sections moved to `docs/DESIGN.md`. Commits and
  pull requests carry no assistant attribution lines.
- **A weekly price-drift check.** `scripts/price-manifest.yaml` lists every
  infrastructure list price the library carries (98 provider SKUs, written in 163
  places) with the query that reads it on the AWS Price List API,
  the Azure Retail Prices API or Google's catalogue and pricing pages;
  `scripts/check-prices.py` re-reads them and compares with the figures as written;
  the `price-drift` workflow runs it every Saturday and opens one labelled issue when
  a figure has moved or a query broke. A price no API serves (the Snowflake storage
  tiers) is aged instead: the issue lists it under "Check by hand" once the date it
  was read is older than 90 days. A run that had to skip a provider for want of a
  credential fails and names the provider, and provider error text is cleared of
  account IDs before it reaches the public issue. It never edits a file. The same
  script runs in CI
  against recorded fixtures, so a figure edited without its manifest line fails the
  build.

## Earlier versions

Versions up to 1.49.1 have no entry here. Their changes are in the generated notes of
each [GitHub Release](https://github.com/OptimNow/cloud-finops-skills/releases).
