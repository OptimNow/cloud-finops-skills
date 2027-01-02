---
name: finops-bedrock
fcp_domain: "Optimize Usage & Cost"
fcp_capability: "Usage Optimization"
fcp_capabilities_secondary: ["Rate Optimization"]
fcp_phases: ["Optimize"]
fcp_personas_primary: ["FinOps Practitioner", "Engineering"]
fcp_personas_collaborating: ["Product", "Finance"]
fcp_maturity_entry: "Walk"
business_coverage: ["aws:ai:deep", "ai-platforms:ai:deep", "ai-platforms:bill:deep", "ai-platforms:commitments:deep", "ai-platforms:waste:deep"]
questions:
  - q: "We spend $40K a month on Bedrock and do not know which features it goes to. Where do we start?"
    persona: "AI product owner"
    section: "Cost visibility and allocation"
  - q: "How do we see Bedrock cost per model, per team and per application?"
    section: "Cost Explorer integration"
  - q: "When is Bedrock provisioned throughput worth it instead of on-demand?"
    section: "When provisioned throughput makes sense"
  - q: "Does prompt caching or batch inference cut our Bedrock bill, and by how much?"
    section: "Prompt caching"
  - q: "Our Bedrock bill jumped overnight. How do we find which application caused it?"
    section: "Cost Anomaly Detection"
  - q: "Is Bedrock model distillation worth it, and what does the distilled model cost to run?"
    section: "Model distillation"
  - "Combien nous coûte Bedrock par application, et comment l'attribuer aux équipes ?"
---

# FinOps on AWS Bedrock

> AWS Bedrock-specific guidance covering the billing model, model pricing, provisioned
> throughput, token cost management, cost allocation, and governance. Covers on-demand
> vs provisioned capacity trade-offs, model selection economics, cross-region inference,
> and cost visibility within AWS Cost Explorer.
>
> Distilled from: "Navigating GenAI Capacity Options" - FinOps Foundation GenAI Working Group, 2025/2026.
> See also: `finops-genai-capacity.md` for cross-provider capacity concepts.

---

## AWS Bedrock billing model overview

AWS Bedrock is a managed inference service that provides access to foundation models
from multiple publishers (Anthropic, OpenAI, Meta, Mistral, Amazon, Cohere, AI21,
Moonshot, and others) through a unified API.

### Billing dimensions

| Dimension | Description |
|---|---|
| Input tokens | Tokens sent in the prompt (including system prompt and context) |
| Output tokens | Tokens generated in the response |
| Model choice | Each model has its own per-token rate |
| Capacity model | On-demand (PAYG) vs Provisioned Throughput |
| Cross-region inference | Routes to alternate regions for availability; may affect cost. For Claude 4.5+ models, regional endpoints carry a 10% premium over global endpoints. OpenAI GPT-5.6 and GPT-6 family models carry the same 10% premium on In-Region and Geo cross-region inference, while Global cross-region inference matches OpenAI's first-party Standard rate (per model card) |
| Service tier | Standard, Priority (+75%) and Flex (50% off), where the model offers them; some models offer a speed tier instead (see "Service tiers and speed tiers" below) |
| Batch inference | Asynchronous processing at discounted rates |

**Key cost driver:** output tokens are billed at a multiple of the input rate that
varies by model family: 4x on Amazon Nova and 5x on Claude (as of August 2026), and
higher on the OpenAI GPT-5.6 and GPT-6 family, whose ratio follows OpenAI's
per-generation structure at 6x or more (see `finops-azure-openai.md` for the ratios by
generation). Workloads with high output ratios (agentic tasks, long-form generation) carry
disproportionately higher costs. Size against the multiplier, not the input rate.

**Claude Managed Agents on Bedrock (beta since 1 December 2026) has no session-hour
charge:** AWS bills its tokens and the AgentCore resources it uses, see
`finops-anthropic.md`, "Billing model differences from standard API".

**Video models bill per second of input, and some bill outside Bedrock.** TwelveLabs
Pegasus 1.5 (on Bedrock since 8 October 2026) takes a video and returns text, including
time-coded segment metadata. It carries two meters: a price per second of video input
and a price per 1M output tokens, the same structure as Pegasus 1.2. Three things shape
the bill:

- **Output can grow with the video.** The output cap rose from 4,096 tokens on 1.2 to
  98,304 on 1.5, and segment-by-segment metadata over a two-hour video uses it. Set
  `maxOutputTokens` to what the downstream step needs.
- **It runs only through cross-Region inference** (US geo or Global profiles), on
  InvokeModel and its streaming variant, Standard tier only. Video up to 25 MB can be
  sent inline; longer video (up to 2 hours) is read from S3.
- **It is billed through AWS Marketplace.** AWS states that the charges appear "under
  the model provider (not under Amazon Bedrock)", so a Cost Explorer view or CUR query
  filtered on the Bedrock service misses them. Filter on the provider as well.

Sources: [model card](https://docs.aws.amazon.com/bedrock/latest/userguide/model-card-twelvelabs-pegasus-v1-5.html),
[request parameters](https://docs.aws.amazon.com/bedrock/latest/userguide/model-parameters-pegasus-1-5.html),
[Bedrock pricing](https://aws.amazon.com/bedrock/pricing/) (all read 16 October 2026).

**Guardrails bill per text unit, per safeguard, on prompt and response.** A text unit is
up to 1,000 characters, and each enabled safeguard charges separately: content filters,
denied topics, sensitive-information filters and contextual grounding per text unit,
image filters per image, Automated Reasoning per text unit per policy. Word filters and
regex filters are free. AWS's example counts a 200-character query as 1 unit and a
1,500-character response as 2, for each safeguard. Grounding counts source, query and
response together. A blocked prompt is charged for the evaluation but not for inference.
Calls made through the `InvokeGuardrailChecks` API have their own price table, with
three safeguards (content filters, prompt attack as a filter of its own, sensitive
information). AWS WAF's AI Security rule group uses that API for content inspection
since 23 November 2026, so a WAF deployment can create Guardrails spend in an account
that runs no inference (pricing page, read 28 November 2026).
The AWS Price List carries separate `Guardrail-*UnitsConsumed` usage types; confirm the
string in your CUR. Sources: [Bedrock pricing](https://aws.amazon.com/bedrock/pricing/),
[How Guardrails works](https://docs.aws.amazon.com/bedrock/latest/userguide/guardrails-how.html),
AWS Price List for AmazonBedrock, us-east-1 (version 20261030160456), all read 2 November 2026.

---

## Model pricing reference

### On-demand pricing structure

AWS Bedrock on-demand pricing is per-million tokens, billed per API call. There is no
minimum spend and no upfront commitment.

Pricing varies significantly by model and model size. Representative examples (verify
against current AWS pricing documentation):

| Model family | Relative cost tier | Typical use case |
|---|---|---|
| Amazon Nova Micro / Lite | Low | Classification, summarization, lightweight tasks |
| Amazon Nova Pro | Mid | General purpose, RAG, moderate reasoning |
| Meta Llama 3 (8B-70B) | Low-Mid | Open-weight, cost-sensitive workloads |
| Mistral (7B-Large) | Low-Mid | EU data residency, general purpose |
| Anthropic Claude Haiku | Low | High-volume, latency-tolerant tasks |
| Anthropic Claude Sonnet | Mid | Balanced capability and cost |
| Anthropic Claude Opus | High | Complex reasoning, agentic workflows |
| OpenAI GPT-6.1 Terra | Mid (AWS states at least 50% below GPT-6.1 Sol and GPT-5.6 Terra on both token types, 26 October 2026) | Agentic and everyday workloads; 1M-token input context, text and image input |

**FinOps principle:** model selection is the cost decision with the widest range.
Benchmark task quality across model tiers before defaulting to the most capable model.

**Gated models are not a forecast input until access is granted.** OpenAI's
cybersecurity models, Daybreak Red (GPT-5.6 Cyber) and Daybreak Blue (GPT-5.6 Sol),
are served on bedrock-runtime since 10 November 2026, through US and Global
cross-Region inference profiles only, and only after enrolment in OpenAI's Daybreak
access programme and a request through the AWS account team. Being on bedrock-runtime,
their spend can be attributed with Application Inference Profiles (InvokeModel, Converse)
or Projects (preview). Check the pricing page for
the profile chosen: the GPT-5.6 family carries a 10% premium outside Global routing
([AWS What's New](https://aws.amazon.com/about-aws/whats-new/2026/11/openai-gpt-daybreak-on-amazon-bedrock-runtime/),
read 14 November 2026).

### Batch inference discount

AWS Bedrock Batch Inference processes requests asynchronously with up to 50% discount
on token rates. Use for:
- Bulk document processing
- Offline classification or enrichment pipelines
- Non-latency-sensitive evaluation workflows

**Constraint:** not suitable for interactive or real-time workloads.

---

## Provisioned throughput on AWS Bedrock

### How it works

On AWS Bedrock, provisioned throughput is purchased as **model-specific units**, either
with **no commitment** (billed hourly, deletable at any time) or for a fixed term
(1 month or 6 months, with deeper hourly discounts for the longer term). Each purchase
provides a defined number of model units (MUs) - a measure of throughput capacity for
that specific model. The no-commitment option changes the risk profile below: model
lock and utilisation risk apply to the term commitments, not to hourly provisioned
capacity spun up for a burst.

### Key characteristics

- **Model-locked:** you reserve capacity for a specific model (e.g., Claude Sonnet 4.5).
  If you want to switch to a newer model, you must wait for the reservation term to end
  or purchase additional capacity.
- **No spillover built in:** if provisioned capacity is exhausted, requests return HTTP 429
  unless you build custom failover logic to route overflow to on-demand.
- **Capacity guarantee:** a Bedrock provisioned throughput purchase guarantees a
  specific throughput level (input plus output tokens per minute) for that model.

### When provisioned throughput makes sense on Bedrock

| Condition | Recommendation |
|---|---|
| Consistent 24/7 workload, stable model choice | Strong candidate for provisioned |
| Latency-sensitive, user-facing application | Justified for TTFT/OTPS improvement |
| Data privacy requirement | Not a provisioned differentiator - Bedrock does not expose prompts or completions to model providers on any capacity mode |
| Bursty or unpredictable traffic | On-demand or hybrid with manual failover logic |
| Workload likely to switch models within 6 months | Avoid - model lock is a real risk |

### Provisioned throughput governance checklist

- [ ] Confirm workload has run stably for 90+ days before committing
- [ ] Load-test to validate vendor TPM estimate against your actual input/output token mix
- [ ] Calculate break-even utilization (provisioned unit cost ÷ on-demand equivalent)
- [ ] Build failover logic to on-demand for overflow traffic (spillover is not built in)
- [ ] Set utilization alerts - target >80% to justify the reservation
- [ ] Assess model roadmap: is a better model likely within your commitment term?
- [ ] Apply existing AWS enterprise discounts - verify they apply to Bedrock reservations

---

## Cost visibility and allocation

### Cost Explorer integration

AWS Bedrock costs appear in AWS Cost Explorer under the Bedrock service namespace,
with the usual dimensions (usage type, operation such as InvokeModel,
InvokeModelWithResponseStream or BatchInference, Region, linked account).

**Bedrock product attributes (since 8 October 2026).** Cost Explorer and Cost
Management Dashboards can group and filter Bedrock cost by four standardised
attributes, and AWS Budgets can filter by them (not group), at no extra charge, in all
commercial Regions except GovCloud and China:

| Attribute (API key) | Values look like |
|---|---|
| Model (`model`) | Claude Sonnet 5, Claude Haiku 4.5 |
| Model provider (`provider`) | Anthropic, Cohere, OpenAI |
| Inference type (`inferenceType`) | input tokens, output tokens, prompt cache read input tokens |
| Feature (`feature`) | on-demand inference, reranker |

The values above are the ones AWS documents; list the full set in your own account
(`get-dimension-values`, below) before building a filter on a value not shown here.

In the API they are the `PRODUCT_ATTRIBUTE` group-by type and the `ProductAttributes`
filter (`aws ce get-dimension-values --dimension PRODUCT_ATTRIBUTE` lists the keys).
Attribute data starts on **1 September 2026** (AWS documentation), so a
13-month model-level trend is not available before September 2027; expect a query on
an earlier date to fail or return nothing rather than to fall back to usage types.
Costs with no value for the chosen attribute are grouped into one bucket. The attributes combine with cost allocation tags on Application
Inference Profiles, Projects or Workspaces and with IAM principal tags, which is what
turns "spend by model" into "spend by model by team". Since 15 December 2026 the same
four attributes also work in **Cost Category rules** (Is, Is not, Contains, Starts with,
Ends with; combined with accounts and tags), so "all Claude models used by accounts X
and Y" becomes a named grouping that Cost Explorer, Budgets and CUR read, with no tag on
the request. Prefer a rule on the model name (AWS's own example is Model Contains
Claude) to a rule on the provider, which misses models with an empty provider value
(below), and set the category's default value so that rows with no attribute value stay
visible ([AWS What's New](https://aws.amazon.com/about-aws/whats-new/2026/12/aws-cost-categories-amazon-bedrock/),
read 19 December 2026).

The same four attributes reached **CUR 2.0 through AWS Data Exports on 20 July 2026**:
model provider, model name, inference type and feature sit in the `product` map
column, pricing unit is its own column, and a unified "Amazon Bedrock" product family
groups every Bedrock line. A warehouse built on CUR 2.0 therefore has model-level
attribution without parsing usage-type strings; the FOCUS 1.2 export was not named in
the announcement, so check the table dictionary before assuming the attributes are
there too.

Two things seen in early hands-on use (a practitioner write-up, October 2026, not AWS
documentation; verify in your own account): some models carry an empty `provider`
value, so a filter on Model provider silently drops them, and grouping by model inside
a SERVICE filter on "Amazon Bedrock" returned a subset of models where grouping without
the SERVICE filter returned all of them. Build model-level reports by grouping on the
attribute without a service filter, and check for the empty-provider bucket. AWS
documents that third-party foundation models on Bedrock appear in Cost Explorer and on
the bill under the AWS Marketplace billing entity, which may explain the second
observation: check the Billing entity dimension before trusting a service-filtered total
([Cost Anomaly Detection page](https://docs.aws.amazon.com/cost-management/latest/userguide/manage-ad.html),
read 27 October 2026).

**What this does and does not close.** Model-level dollars and token-type dollars are
now native. Per-request cost, cost per conversation or per feature call, and anything
that needs the prompt itself still come from model invocation logging and application
telemetry (see "Bedrock model invocation logging" below); the native path's finest
grain remains per usage type per day.

Sources: <https://aws.amazon.com/about-aws/whats-new/2026/10/aws-bedrock-attributes-in-cost-explorer/>,
<https://aws.amazon.com/about-aws/whats-new/2026/07/aws-data-exports-amazon-bedrock-product-metadata/>,
<https://docs.aws.amazon.com/bedrock/latest/userguide/cost-management.html>,
<https://docs.aws.amazon.com/cost-management/latest/userguide/ce-filtering.html>
(re-checked 16 October 2026)

### Cost Anomaly Detection for Bedrock foundation models

Since 19 August 2026, **AWS Cost Anomaly Detection** monitors spend on third-party
foundation models on Bedrock, such as Anthropic Claude and other provider-hosted models,
through the AWS services managed monitor with no setup required (all commercial Regions
except GovCloud and China). Detected anomalies come with a root-cause breakdown ranked by
dollar impact across service, account, Region and usage type. This reduces reliance on
CloudWatch-only detection for this specific gap:
spend spikes on Bedrock foundation models can now be surfaced through the native
anomaly-detection path rather than requiring custom CloudWatch alarms on token metrics.

**FinOps positioning:** use native Cost Anomaly Detection as the first line of spend-spike
detection for Bedrock foundation models, and complement it with usage-telemetry-based
detection (token-count metrics, invocation logging) for the token-level granularity that
billing-based anomaly detection does not provide. A project spend limit in AWS
Settings (limited release, October 2026) with the pause-top-cost-drivers control adds a
monthly ceiling for sandbox projects; it pauses Bedrock by denying every invocation in
the project and acts on the billing forecast, so it is a backstop behind quotas and
token alarms, not a detector (see `finops-aws-billing.md`, spend limits). See
`finops-anomaly-management.md` for the AI/token-workload anomaly approach.

Source: https://aws.amazon.com/about-aws/whats-new/2026/08/aws-cost-anomaly-detection-bedrock-3P/

### Tagging strategy for Bedrock

AWS Bedrock supports resource tagging on provisioned throughput resources. For on-demand
API calls, attribution historically required account separation or application-level
instrumentation. As of 2026, **IAM Principal Cost Allocation** adds a native attribution
path by recording the caller's IAM principal ARN on Bedrock inference line items.

**Recommended allocation approach:**

| Allocation need | Method |
|---|---|
| Team / product attribution | Separate AWS accounts per team, or IAM Principal Cost Allocation with team/cost-centre tags on IAM roles |
| Environment separation | Separate accounts (prod/dev/staging) |
| Application / workload dollars | Application Inference Profiles, or Projects in preview, on bedrock-runtime; Projects or Workspaces on bedrock-mantle (see "Endpoint first, mechanism second") |
| Workload-level unit economics | Application-level instrumentation + CloudWatch metrics |
| Per-user / per-role attribution on shared account | IAM Principal Cost Allocation (see below) |
| Provisioned capacity attribution | Tags on provisioned throughput resources |

#### IAM Principal Cost Allocation

When enabled, AWS records the calling IAM principal ARN for each Bedrock API call and
propagates tags applied to that principal, and session tags passed when a role is assumed,
into the Cost and Usage Report and Cost Explorer. The caller identity is captured even
without tags; tags add dimensions such as team or cost centre.
As of August 2026, this coverage extends to the **bedrock-mantle** endpoint in addition
to the original **bedrock-runtime** support, closing a per-application/team attribution
gap for inference costs routed through that endpoint.

**How it shows up in CUR 2.0:**

- A caller-identity column, `line_item_iam_principal`, holding the ARN of the caller
  (IAM user, role, or assumed-role session). The CUR 2.0 line-item dictionary marks it
  as supported for Amazon Bedrock only
- Tags applied to the IAM principal, and session tags passed at role assumption or
  federation, both appear in the CUR 2.0 tags column with an `iamPrincipal/` prefix -
  e.g. `iamPrincipal/team`, `iamPrincipal/cost-centre`. When a session tag and a
  principal tag share a key, the session tag wins for that session
- For an assumed role the ARN carries the session name
  (`arn:aws:sts::<account>:assumed-role/<role>/<session-name>`)
- In Cost Explorer, these tags become available as a grouping and filter dimension

**Activation (three steps, up to 48 hours end-to-end):**

1. Apply tags to IAM users and roles, or pass them as session tags (optional: identity is
   captured without them)
2. Activate those tag keys in Billing > Cost Allocation Tags, from the management account
   (up to 24 hours for keys to appear, then up to 24 hours to activate)
3. Create a new CUR 2.0 export with "Include caller identity (IAM principal) allocation
   data" selected (an export that predates the feature must be recreated, see below)

As of August 2026, this activation covers inference calls on both the **bedrock-runtime**
and **bedrock-mantle** endpoints - no additional setup step is needed to pick up
bedrock-mantle traffic once caller-identity allocation is enabled.

**Structural consequences to plan for:**

- **CUR size grows significantly.** AWS states that row count increases "by a factor of
  the number of calling identities accessing each model". Budget for larger S3 storage,
  longer Athena scans, and higher Athena query cost in proportion to the extra rows
- Tags only become visible after the principal, assumed-role sessions included, has made
  at least one API call - new roles will not appear in cost allocation UI until used
- Follow standard tag hygiene: avoid high-cardinality values (session IDs, timestamps,
  GUIDs) as they inflate CUR without analytical value
- The feature gives visibility, not chargeback automation - downstream showback or
  chargeback still needs to be built on top of the CUR

**Coverage caveat:** some Bedrock features do not execute under the calling IAM role.
As of August 2026 the bedrock-runtime and bedrock-mantle inference endpoints are both
covered, which narrows the list of Bedrock surfaces lacking a principal-based
attribution path. **Guardrails** usage, notably, may still appear in CUR without the
caller-identity value - only resource tags carry the attribution (unconfirmed in AWS
documentation; validate in your own CUR before relying on it). IAM Principal Cost Allocation therefore does
not eliminate the tagging requirement: teams still need tag discipline for guardrails
and similar non-principal line items. Note that a CUR 2.0 export created **before**
enabling IAM principal attribution must be **recreated**, per the Bedrock guide - existing
exports do not retroactively include identity data. (The Data Exports edit page lists
"additional export content" as editable without naming caller identity; follow the
Bedrock guide.) Cost allocation tags are not retroactive either: only costs incurred
after activation carry them.

**Gateways and shared roles.** A proxy (LiteLLM or a custom gateway) or a single
application role concentrates all cost on one principal, so `line_item_iam_principal`
shows the gateway, not the user. Four ways to recover the user:

- **Session tags per user.** The gateway assumes its Bedrock role once per user with
  `sts:AssumeRole` and `Tags` (the trust policy must allow `sts:TagSession`), and caches
  the credentials for the session lifetime: assuming the role on every request can hit
  AWS STS request rate quotas. Federated users (IAM Identity Center, Okta, Entra) get the
  same result when the identity provider passes attributes as session tags; Identity
  Center sends its attributes for access control as session tags.
- **Gateway logs.** The gateway's own request log, keyed by user and model, priced
  against the CUR at the model and usage-type grain.
- **Model invocation logging.** Logs carry the caller's `identity.arn`, not session tags,
  so a per-user `RoleSessionName` is what makes users distinct there.
- **Request metadata per call.** The gateway stamps tenant, user, feature or agent on
  each request: `requestMetadata` on Converse and ConverseStream, the
  `X-Amzn-Bedrock-Request-Metadata` header on InvokeModel and its streaming variant, up
  to 16 entries of 256 characters. Values land in the invocation log's `requestMetadata`
  field, only where logging is on in that Region, and never in Cost Explorer or CUR:
  price log token counts and reconcile to CUR at the model and usage-type grain. Bedrock
  does not enforce it, it is not available on bedrock-mantle or the Responses API, and
  it should carry no personal data.

**Enforce the gateway path.** An SCP denying `bedrock:InvokeModel` and
`bedrock:InvokeModelWithResponseStream` to every principal except the gateway role
closes bedrock-runtime, including Converse, the OpenAI-compatible APIs on it and Bedrock
API keys, which act as their IAM principal. Add `bedrock-mantle:CreateInference` (a
separate action) and `bedrock:CreateModelInvocationJob` for batch. Agent and batch
service roles call InvokeModel themselves, so exempt them deliberately. SCPs never bind
the management account or service-linked roles.

Sources (read 28 October 2026):
<https://docs.aws.amazon.com/bedrock/latest/userguide/cost-mgmt-iam-principal-tracking.html>,
<https://docs.aws.amazon.com/awsaccountbilling/latest/aboutv2/iam-principal-cost-allocation.html>,
<https://docs.aws.amazon.com/bedrock/latest/userguide/cost-mgmt-understanding-cur-data.html>,
<https://docs.aws.amazon.com/IAM/latest/UserGuide/id_session-tags.html>,
<https://docs.aws.amazon.com/singlesignon/latest/userguide/attributesforaccesscontrol.html>;
request metadata and gateway enforcement (read 2 November 2026):
<https://docs.aws.amazon.com/bedrock/latest/userguide/cost-mgmt-request-metadata.html>,
<https://docs.aws.amazon.com/bedrock/latest/APIReference/API_runtime_Converse.html>,
<https://docs.aws.amazon.com/bedrock/latest/userguide/security_iam_id-based-policy-examples.html>,
<https://docs.aws.amazon.com/bedrock/latest/userguide/endpoints.html>,
<https://docs.aws.amazon.com/organizations/latest/userguide/orgs_manage_policies_scps.html>

**When to use it vs. account separation:**

| Scenario | Preferred approach |
|---|---|
| Multiple teams share one account and need per-team Bedrock attribution | IAM Principal Cost Allocation |
| Teams need independent budgets, IAM boundaries, and quota ceilings | Separate accounts |
| Per-user chargeback inside a team (e.g. internal AI sandbox) | IAM Principal Cost Allocation on user tags |
| Users reach Bedrock through a gateway or one shared role | Session tags per user at role assumption, request metadata per call, or gateway logs (see "Gateways and shared roles") |
| Per-feature attribution inside a single application | `requestMetadata` on each call (invocation logs only), or an SDK/proxy wrapper - IAM principal is too coarse |

**Feature-level attribution (still relevant):** IAM principals identify *who* called the
API, not *which feature*. For per-feature unit economics inside one application, keep
using an SDK wrapper that attaches feature/tier/model metadata and combines with
CloudWatch `InputTokenCount` / `OutputTokenCount` metrics.

#### Application Inference Profiles - native per-application attribution

AWS introduced **Application Inference Profiles** as the first-party way to attribute
Bedrock costs across applications, features, or teams without an SDK wrapper. An
Application Inference Profile is a tagged inference profile that callers reference
instead of raw model IDs - the tags propagate to CUR 2.0 and
Cost Explorer alongside `line_item_iam_principal`.

**What this adds that IAM Principal alone does not:**
- **Cross-region inference attribution.** Cross-region inference profiles route to
  alternate regions for availability. Without an Application Inference Profile or a Project, the
  resulting cost lines do not carry the originating application context. With one,
  the application tag survives the cross-region routing.
- **Per-feature attribution within a single IAM principal.** A single role can call
  Bedrock from multiple features, each via a different Application Inference Profile,
  and CUR will distinguish them.
- **Tag-based budget alerts at the application level**, not just the principal level.

**Setup pattern:**

1. Create an inference profile per application (or per feature within an application)
   with tags like `application`, `feature`, `cost-centre`, `environment`.
2. Update application code to call Bedrock with the inference profile ARN instead of
   the raw model ID.
3. Activate the relevant tag keys in Billing > Cost Allocation Tags.
4. Verify tags appear in CUR 2.0 and Cost Explorer (24-48h propagation).

**Limits to plan for:**

- **One profile per model.** Each profile references a single model, so the count is
  models x teams x tag sets, and a new model version needs new profiles. AWS's
  mitigations: tag at team or cost-centre level rather than per user, take per-user
  attribution from IAM principals, and use Projects, where one project spans many
  models (in preview on bedrock-runtime).
- **InvokeModel and Converse are the safe surface.** The profile page states that a
  Responses or Chat Completions request naming an application inference profile is
  rejected with a 400 error, on either endpoint. AWS's attribution overview still lists
  Chat Completions as supported (both read 2 January 2027), so test before relying on it. IAM principal attribution covers Responses and Chat Completions on both
  endpoints either way. System, geographic and global inference profiles work with all
  of these APIs: the restriction applies to application profiles only.

**When to choose IAM Principal vs Application Inference Profiles vs Projects:**

| Scenario | Preferred approach |
|---|---|
| Per-user chargeback or shared-account team attribution | IAM Principal Cost Allocation |
| Per-application or per-feature unit economics (InvokeModel, Converse) | Application Inference Profiles |
| Per-application dollars on Responses or Chat Completions | Projects (preview on bedrock-runtime) |
| Per-application dollars on the Anthropic Messages API | Workspaces on bedrock-mantle; Projects on bedrock-runtime (preview) |
| Many models per application, one cost bucket | Projects (preview on bedrock-runtime) |
| Cross-region inference cost attribution | Application Inference Profiles, or Projects on bedrock-runtime (preview) |
| Maximum granularity | IAM principal plus a profile or a project (principal X via app Y) |

Sources: https://docs.aws.amazon.com/bedrock/latest/userguide/cost-mgmt-application-inference-profiles.html, https://docs.aws.amazon.com/bedrock/latest/userguide/cost-mgmt-understanding-cur-data.html,
<https://docs.aws.amazon.com/bedrock/latest/userguide/cost-management.html>,
<https://docs.aws.amazon.com/bedrock/latest/userguide/cost-mgmt-faq.html> (read 4 November 2026)

#### Bedrock Projects and Workspaces

A Bedrock **Project** is a workload boundary. On the **bedrock-mantle** endpoint it
covers the OpenAI-compatible APIs (Responses, Chat Completions): it is created and tagged
through the Projects API, and a request joins it through the `OpenAI-Project` header or
the `project` parameter of the OpenAI client. A **Workspace** is the same resource seen
from the Anthropic-compatible Messages API on bedrock-mantle: created through the
Projects API, selected with the `anthropic-workspace-id` header, carrying the project's
tags. It is not an Anthropic Console workspace (`finops-for-ai.md`, "Team boundary"):
that one lives in Anthropic's organisation and is reported by Anthropic's usage and
cost APIs, while a Bedrock Workspace is an AWS resource whose tags reach the AWS bill.

What matters for cost:

- **One project spans many models.** The model is a per-request parameter, so projects
  do not multiply with models the way Application Inference Profiles do. The limit on
  bedrock-mantle is 1,000 projects per account.
- **Project tags are ordinary cost allocation tags.** They reach Cost Explorer and CUR
  (classic and 2.0) up to 24 hours after activation, carry only costs incurred after
  activation, and share the per-usage-type-per-day grain of every native method. AWS
  lists four tag sources for Bedrock in CUR: IAM principal tags, session tags passed
  during role assumption or federation, Project tags (Workspaces included) and
  Application Inference Profile tags. Alongside them sit the caller ARN itself and
  resource tags on provisioned throughput.
- **A request with no project ID lands in the account's default project**, which AWS
  documents as untaggable, so without an application profile that traffic stays unallocated unless IAM principal
  attribution is on.
- **Projects on bedrock-runtime are in preview** (read 2 January 2027), in commercial
  Regions, for all five inference APIs. They are a separate set, made with `aws bedrock
  create-project` (10,000 active per account and Region); neither endpoint accepts the
  other's project IDs. A request takes a project or an application profile, not both.
  Converse reads `projectIdentifier` in the body: sent as InvokeModel's header, it is
  ignored and the cost falls into the default project. In CUR 2.0 the resource ID becomes
  the project ARN, so read the model from the usage type. Provisioned Throughput and
  custom models run without a project; knowledge bases and flows need a profile. AWS's
  cost pages still call Projects mantle-only: find one test request in CUR first.
- **No per-prompt view on mantle.** Request metadata and model invocation logging both
  cover bedrock-runtime only, and AWS states that per-prompt cost detail "is not
  currently available" for mantle workloads. Per-prompt or per-feature cost on mantle
  comes from a gateway or application telemetry, priced from its token counts and
  reconciled to CUR at the model and usage-type grain.

**Endpoint first, mechanism second.** Choose the endpoint on functional grounds; the
attribution mechanism follows from it. AWS recommends bedrock-runtime for new
applications. Moving a workload to bedrock-mantle for model-spanning Projects gives up
request metadata and invocation logging, the only native per-prompt view; where a
preview is acceptable, Projects on bedrock-runtime avoid that trade.

Useful FinOps angle: standardise the project name as a tag value across IAM roles,
Projects and Application Inference Profiles for the same application, so the project
tag in CUR and the principal and profile tags reconcile cleanly.

Sources (read 4 November 2026; Projects and Workspaces pages 2 January 2027):
<https://docs.aws.amazon.com/bedrock/latest/userguide/projects.html>,
<https://docs.aws.amazon.com/bedrock/latest/userguide/workspaces.html>,
<https://docs.aws.amazon.com/bedrock/latest/userguide/cost-mgmt-projects.html>,
<https://docs.aws.amazon.com/bedrock/latest/userguide/cost-mgmt-faq.html>; the
attribution-by-API framing also appears in AWS's CFM Technical Implementation Playbook
[Tokenomics](https://catalog.workshops.aws/awscff/en-US/playbooks/aiml/3-tokenomics).

### SageMaker training job allocation

SageMaker training jobs support resource tagging at job creation. Apply tags for `team`,
`project`, `environment`, and `cost-centre` directly on the training job. These tags
propagate to Cost Explorer and the Cost and Usage Report (CUR), enabling per-project GPU
spend breakdowns without post-processing.

Account-level separation remains the cleanest boundary for training workloads. One AWS
account per team or product line eliminates tag compliance risk - costs flow to the right
owner by construction, not by discipline.

### CloudWatch metrics for Bedrock

Key metrics to monitor for cost and performance:

| Metric | Use |
|---|---|
| `InputTokenCount` | Track input token volume by model |
| `OutputTokenCount` | Track output token volume by model |
| `CacheReadInputTokenCount` / `CacheWriteInputTokenCount` | Cache effectiveness; reads bill at a reduced rate and do not count toward TPM, writes do |
| `InvocationLatency` | End-to-end latency baseline |
| `TimeToFirstToken` | Streaming latency (ConverseStream and InvokeModelWithResponseStream only) |
| `InvocationThrottles` | Requests the service throttled; requests rejected for exceeding a quota count as `InvocationClientErrors` instead |
| `EstimatedTPMQuotaUsage` | Approximate quota consumption; AWS warns it does not reflect the reservation that drives throttling |

The `ModelId + ContextWindow` dimension is published only for requests billed at a model's
long-context rate, a subset of the `ModelId` series, so it isolates long-context spend.
AWS's metric list carries no provisioned-throughput utilisation metric; check
`aws cloudwatch list-metrics --namespace AWS/Bedrock` before building an alarm on one.

**Quota is not billing.** On bedrock-runtime each request reserves its input tokens plus
`max_tokens` against the TPM and TPD quotas when it starts, then settles at input + cache
write + output x the model's burndown rate; cache reads are not counted. The burndown
rate is 1x unless the model card says otherwise (5x to 15x for recent Anthropic and
OpenAI models, as of 28 October 2026). Billing is on actual tokens only, so an oversized
`max_tokens` throttles early without raising the bill: size it from the
`OutputTokenCount` distribution before requesting more quota or buying Provisioned
Throughput. Since 21 September 2026 the daily quota on bedrock-runtime is one
**Cross-Model Max Tokens Per Day** pool per account and Region, shared by every
supported model; it replaced the per-model daily quota, while tokens per minute stay
per model. AWS estimates the count from on-demand pricing, so it varies with model,
input/output ratio and cache use. One runaway job on any model can exhaust the day for
every workload in that account and Region: keep sandboxes and batch experiments in
their own account, and bound them with `max_tokens` and token alarms. Sources:
<https://docs.aws.amazon.com/bedrock/latest/userguide/quotas-runtime.html>,
<https://docs.aws.amazon.com/bedrock/latest/userguide/doc-history.html> (the change
is dated there, read 11 November 2026),
<https://docs.aws.amazon.com/bedrock/latest/userguide/monitoring-runtime-metrics.html>,
<https://docs.aws.amazon.com/bedrock/latest/userguide/quotas-token-burndown.html>

### Bedrock model invocation logging - the missing FinOps data source

By default, Bedrock emits only high-level aggregates to CloudWatch (token counts and
latency per model). **Model invocation logging** is off by default, enabled per account
and per region, and pushes full request-level records - prompts, completions, input and
output token counts, and caller identity (the `identity.arn`; session tags are not
logged) - to S3 and/or CloudWatch Logs. It covers bedrock-runtime calls only: AWS states
that the same APIs on bedrock-mantle are not currently captured
(<https://docs.aws.amazon.com/bedrock/latest/userguide/model-invocation-logging.html>, read
2 November 2026).

Without it, several optimisation decisions are guesswork. With it, the logs answer:

| Question | Optimisation decision it supports |
|---|---|
| Are the same prompts (or prefixes) recurring? | Prompt caching candidacy - quantify expected hit rate before enabling |
| Which roles/services call which models, at what avg token counts? | Model right-sizing per workload, chargeback sanity checks |
| Is prompt routing sending traffic to the cheaper model? | Verify routing policies deliver the promised mix |
| What is the real input:output token ratio per application? | Capacity and commitment sizing (ratios drive provisioned throughput maths) |

**Operational notes:**

- A default **automatic CloudWatch dashboard for Bedrock** exists in every account
  (Dashboards > Automatic dashboards > Bedrock): per-model invocations, token counts,
  latency. Zero setup - useful as the first artefact to show a client.
- CloudWatch Logs Insights includes a **natural-language query generator** - practitioners
  can query invocation logs (e.g. "prompts with total input/output tokens") without
  writing Logs Insights syntax.
- Full request/response logging at scale has its own ingestion cost. Apply the tiered
  logging strategy from `finops-for-ai.md`: metadata always, full content sampled.

---

## Cost optimisation patterns

### Model right-sizing

The optimisation with the widest range of outcomes, because of the rate spread between
tiers. Before committing to a model tier:
- Define a quality benchmark for your specific task (not a generic leaderboard score)
- Test Haiku, Sonnet, and Opus (or equivalent tiers for other publishers) against that benchmark
- Use the lowest-cost model that meets your quality threshold

### Model evaluation tooling - make selection an evidence decision

Two AWS tools operationalise the benchmarking step behind model right-sizing:

| Tool | What it does | When to use |
|---|---|---|
| **Amazon Bedrock Evaluations** | Built-in; evaluates multiple models against your prompts/data; supports LLM-as-judge scoring | First pass, no tooling investment |
| **FMBench** (open source, AWS) | Benchmarks cost AND performance across Bedrock, SageMaker, EC2; per-instance-type comparisons, charts | Deeper analysis; also serves GPU serving instance selection |

Evaluate on three axes: **modality** (does the workload need vision/audio, or is a
text-only model sufficient and cheaper?), **domain strengths** (code, finance), and
**efficacy on your own data** - not leaderboard scores.

### Intelligent Prompt Routing

Native Bedrock feature: routes each request within one model family (e.g. between
Haiku and Sonnet) based on predicted response quality at lowest cost. AWS-reported
savings up to 30% versus sending everything to the larger model, with internal tests
reaching higher on some workloads. Complements - does not replace - explicit tiered
routing logic. For cross-family or cross-provider routing, use a gateway
(LiteLLM, Portkey, OpenRouter - see `finops-ai-self-hosted-vs-managed.md`).

Verification step: use invocation logging (see "Cost visibility and allocation") to
confirm the realised routing mix and savings - routers are probabilistic, not
guaranteed.

### Model distillation

Train a small "student" model on outputs of a large "teacher" model for a specific
task. AWS-reported results for Bedrock Model Distillation: distilled models up to
500% faster and up to 75% less expensive than the teacher, with <2% accuracy loss on
use cases like RAG. FinOps positioning: distillation trades a recurring per-token
premium for a one-off training cost plus the cost of serving the distilled model
(below) - a candidate when a task is narrow, stable, and high-volume. Contrast with fine-tuning (static-knowledge injection) and RAG
(fresh-data injection): distillation targets capability transfer at lower unit cost.

**The saving depends on how the distilled model is served.** A distilled model is a
custom model, and Bedrock serves a custom model in one of two ways (pages read
26 November 2026):

- **Provisioned Throughput.** Billed per hour and per model unit, at the price of the
  base model it was customised from, with no commitment, one month or six months, and
  billing runs until the Provisioned Throughput is deleted. The hours bill with or
  without traffic, so the per-token saving exists only above the utilisation at which
  the hourly charge undercuts the teacher's on-demand bill for the same traffic.
- **On-demand custom model deployment.** Per token, nothing provisioned. It is limited
  to models customised on or after 16 July 2025 from Amazon Nova Micro, Lite, 2 Lite
  or Pro (US East, N. Virginia) or Meta Llama 3.3 70B Instruct (US West, Oregon).

For any other student model, Provisioned Throughput is the only route, and AWS's
Provisioned Throughput page still words that requirement as applying to every
customised model.
So check the student model against the on-demand list before the business case: a
distilled model that needs a model unit around the clock is a fixed cost, and a
low-volume or bursty task can cost more distilled than it did on the teacher.

The job bills as well. When Bedrock generates the teacher's responses for the training
set, those calls are charged at the teacher's on-demand rate (its data synthesis can
grow the set to 15,000 prompt-response pairs); supplying prompt-response pairs from
existing invocation logs of the same teacher skips that generation. The student's
fine-tuning and the monthly storage of the custom model are priced on the Bedrock
pricing page. Sources:
<https://docs.aws.amazon.com/bedrock/latest/userguide/prov-throughput.html>,
<https://docs.aws.amazon.com/bedrock/latest/userguide/model-customization-use.html>,
<https://docs.aws.amazon.com/bedrock/latest/userguide/deploy-custom-model-on-demand.html>,
<https://docs.aws.amazon.com/bedrock/latest/userguide/model-distillation.html>

### Related patterns: MoE and plan/execute model splitting

- **Mixture-of-experts models** (DeepSeek, Qwen) activate sub-models per query -
  often cheaper and faster per token, and viable on smaller hardware.
- **Plan/execute splitting**: e.g. Claude Code "Opus Plan" mode uses Opus to plan and
  Sonnet to execute, cutting cost versus Opus-only (no primary-source savings figure
  is published; benchmark on your own workload). The general pattern
  (expensive model for decomposition, cheap model for execution) applies to any
  agentic architecture (see task decomposition in `finops-for-ai.md`).

### Prompt optimisation

Input token volume is directly controllable:
- Audit system prompt length - verbose instructions inflate every API call
- Truncate or summarise conversation history for multi-turn applications: Converse
  stores nothing between calls, so each turn resends, and bills as input tokens,
  every earlier message; cache the stable prefix
  ([Converse API](https://docs.aws.amazon.com/bedrock/latest/userguide/conversation-inference.html))
- Avoid sending redundant context in retrieval-augmented generation (RAG) pipelines
- For repetitive context, use **prompt caching** (see below) - this is the prompt-side
  lever with the largest effect for long-context and agentic workflows

### Prompt caching - direct FinOps lever for long-context and agentic workloads

Bedrock supports prompt caching for selected models, with two distinct token types
that bill differently from regular input tokens. **The shape depends on the model
family**, and on Claude by model, so do not carry one number across the catalogue (as of
2 October 2026; Claude row re-read 26 December 2026):

| Model family on Bedrock | Cache write | Cache read | TTL |
|---|---|---|---|
| Claude | 1.25x base input (5-minute TTL) or 2x (1-hour TTL) | 0.1x standard. On Anthropic's own price list, 0.05x on Opus and Sonnet 5.5 and 5.6, 0.025x on Fable and Mythos 5.1 and 5.2: check the Bedrock pricing page per model and Region | 5 minutes or 1 hour |
| OpenAI GPT-5.6 and later, GPT-6 Astra | 1.25x | 0.1x (0.05x on GPT-6.1 Sol) | single 30-minute TTL |
| OpenAI GPT-5.5 and earlier | no write premium | discounted | per model |
| Kimi K3 (first open-weight model with explicit caching, September 2026) | 1.25x | 0.1x | single 30-minute TTL |

Sources: <https://aws.amazon.com/bedrock/pricing/>,
<https://docs.aws.amazon.com/bedrock/latest/userguide/prompt-caching.html>; for the
per-model Claude read multipliers, Anthropic's pricing page
(<https://platform.claude.com/docs/en/about-claude/pricing>) and AWS's Bedrock FinOps
playbook, which gives 0.05x on Opus 5.5 and Sonnet 5.5 in US East as of October 2026
(<https://aws.amazon.com/blogs/machine-learning/managing-amazon-bedrock-costs-end-to-end-a-playbook-for-finops-and-platform-teams/>). The user
guide's caching table lagged the pricing page for Kimi K3 when read; trust the pricing
page.

**TTL options.** Selected Claude models on Bedrock support both **5-minute** and
**1-hour** cache TTLs. The 1-hour duration was announced for Bedrock prompt caching
in early 2026, extending the original 5-minute window. Choose based on workflow
cadence:

- **5-minute TTL** for interactive sessions where the same context is reused within
  a few minutes (chat, agent loops with tool calls).
- **1-hour TTL** for longer-running workflows: persistent agents, batch evaluation
  passes over the same corpus, multi-step task chains where the system prompt and
  context are stable across hours.

**FinOps math:** the 1-hour write costs ~2x base, but a single cache write that
serves 100 reads at 0.1x base saves roughly 90% on those input tokens. Break-even
versus not caching comes fast: **1 cache hit** at the 5-minute TTL (1.25x write +
0.1x read = 1.35x, versus 2x uncached) and **2 cache hits** at the 1-hour TTL
(2x + 0.2x = 2.2x, versus 3x uncached). For agentic workflows that loop on the
same context dozens of times, the savings are material - often the difference
between economic and uneconomic at scale.

**Where caching matters most:**
- Long system prompts (>1k tokens) reused across many requests
- RAG pipelines with stable retrieved context across user queries
- Agentic loops that repeatedly send the same tool definitions and conversation history
- Batch evaluation against a stable corpus

**Where caching does not help:**
- One-shot calls with unique input
- Workloads where context changes substantively between requests
- Models that do not support caching (verify per model in the Bedrock docs)

Sources: https://docs.aws.amazon.com/bedrock/latest/userguide/prompt-caching.html, https://aws.amazon.com/about-aws/whats-new/2026/01/amazon-bedrock-one-hour-duration-prompt-caching/

**When caching stops working, nothing errors.** A request with a missing or misplaced
cache point still succeeds; it is billed at the full input rate, or it writes the cache
on every call and never reads it. The break-even maths above then runs in reverse: an
agent that writes a 5-minute cache on every turn pays 1.25x on that prefix instead of
1x. Five failure modes were documented together in October 2026 (a practitioner post
by the author of a cache-monitoring tool, drawn from open-source framework bug
reports); the mechanism behind each is confirmed in the AWS and Anthropic caching docs:

| Failure | Mechanism (primary docs) | Signal |
|---|---|---|
| The cache point stays on an early message while the agent loop grows | Only the prefix up to a cache point is cached; the point has to move to the last block of the newest message, whatever its role | Cache reads flat while input tokens climb across a session |
| A wide turn (many parallel tool calls) pushes the last cache entry out of reach | Bedrock "only looks back approximately 20 content blocks" from a cache point; the Claude API counts a run of tool calls as one position, Bedrock's docs do not say so | A zero cache read right after the widest turns |
| Per-request text sits before the cache point | Cache hits need an identical prefix: a timestamp, request ID, user name or reordered JSON keys make every prefix unique, and changing `tools` invalidates the `system` and `messages` caches | Writes on every call, reads near zero |
| A framework or gateway stops sending the cache point | No cache point means no caching and no error | Cache reads and writes both zero |
| A streamed reply is stored as many content blocks | Follows from the lookback limit; observed in one framework, not in AWS docs | Count content blocks in a stored assistant message |

**Monitor the hit rate, not the bill.** The Converse `usage` object returns
`cacheReadInputTokens` and `cacheWriteInputTokens` (with `cacheDetails` splitting writes
by TTL), and `inputTokens` there counts only uncached tokens. CloudWatch publishes
`CacheReadInputTokenCount` and `CacheWriteInputTokenCount` in the `AWS/Bedrock`
namespace per `ModelId`. Alert on a falling read share per model, and re-check after
every framework upgrade, model ID change or switch to an application inference profile
ARN, which are the changes that drop cache points silently. The cache minimum ranges
from 512 to 4,096 tokens per checkpoint depending on the model, counted over the whole
prefix, and caching is not available on batch inference.

Sources: [Bedrock prompt caching](https://docs.aws.amazon.com/bedrock/latest/userguide/prompt-caching.html),
[Anthropic prompt caching](https://platform.claude.com/docs/en/build-with-claude/prompt-caching),
[Converse TokenUsage](https://docs.aws.amazon.com/bedrock/latest/APIReference/API_runtime_TokenUsage.html),
[Bedrock runtime metrics](https://docs.aws.amazon.com/bedrock/latest/userguide/monitoring-runtime-metrics.html)
(all read 16 October 2026); lead: [FinOps Weekly, 14 October 2026](https://finopsweekly.com/blog/five-ways-claude-prompt-caching-quietly-breaks-on-amazon-bedrock/).

### Service tiers and speed tiers

Bedrock prices the same model differently by service tier, selected per request:
**Priority** at +75% over Standard for latency-critical traffic, and **Flex** at 50% off
for work that tolerates slower, lower-priority processing. Flex is priced like batch
(both 50% off Standard) but keeps a synchronous API.

Some models offer a **speed tier** instead. GPT-6 Astra's **Ultrafast** tier (30 September
2026) is priced at 6x Standard on every token type, cache writes and reads
included, and is selected with `service_tier: "ultrafast"`; Priority, Flex and Reserved
are not available on that model. It is the Bedrock counterpart of Anthropic Fast mode:
a per-request latency premium that one misconfigured client can turn into a 6x bill.
Govern it the same way - allow-list the callers that may set it, keep it out of batch,
CI and evaluation jobs, and alert on Ultrafast usage (confirm the CUR usage type name
before building the alert).

The same model card adds a long-context rule: above 272K input tokens the whole request
is repriced (2x input, cache write and cache read; 1.5x output). On the bedrock-runtime
endpoint, output tokens also burn down the TPM quota at 10x, which matters when sizing
quotas, not the bill.

**GPT-6.1 Sol has the same Ultrafast tier (since 8 October 2026).** It is also 6x
Standard on every token type, selected with `service_tier: "ultrafast"` (AWS documents
it for the Responses API), with Priority, Flex and Reserved unavailable and the same
272K long-context rule. Caching still applies under Ultrafast, but inside the 6x tier:
Sol's cache read is 0.05x its own input rate, so a cached Ultrafast request is still
priced at six times the cached Standard one. Routing adds a second premium: In-Region
access on bedrock-mantle and US cross-Region inference cost 10% more than Global
cross-Region inference, on Standard and Ultrafast. AWS has not published the CUR usage type string
for Ultrafast; the tier shows in the `ServiceTier` and `ResolvedServiceTier`
CloudWatch dimensions, which is where to alert until it does.

**GPT-6.2 Astra's Ultrafast doubles on 1 March 2027**: 3x Standard through 28 February
2027, then 6x, with Priority, Flex and Reserved unavailable, so usage billed before 1 March
understates the later cost by half
([model card](https://docs.aws.amazon.com/bedrock/latest/userguide/model-card-openai-gpt-6-2-astra.html), read 2 January 2027).

Sources: <https://docs.aws.amazon.com/bedrock/latest/userguide/model-card-openai-gpt-6-astra.html>
(read 2 October 2026), <https://docs.aws.amazon.com/bedrock/latest/userguide/model-card-openai-gpt-6-1-sol.html>
and <https://aws.amazon.com/about-aws/whats-new/2026/10/openai-gpt-sol-ultrafast-amazon/>
(read 16 October 2026).

### Context window management

Longer context = higher input token cost per call. Monitor:
- Average input token count per request
- P95 and P99 input token counts (outliers can dominate cost)
- Features or agents that silently inflate context (tool results, retrieval dumps)

### Batch where latency is not required

Route non-interactive workloads to Batch Inference for up to 50% token discount.
Candidates: document enrichment, bulk classification, evaluation pipelines, report generation.

---

## Governance checklist

- [ ] Enable Cost Explorer for Bedrock, group by the Bedrock product attributes (model, provider, inference type, feature) and set up daily cost anomaly alerts; set a Budget per model provider or per model where one dominates spend
- [ ] Define model selection policy - default to lower-cost tiers unless justified
- [ ] Instrument applications with token counts per request (input + output)
- [ ] Separate accounts or use tags for team/product cost attribution
- [ ] Review provisioned throughput utilization monthly
- [ ] Establish a model review cadence - AWS Bedrock model catalog changes frequently
- [ ] Document which workloads use provisioned vs on-demand capacity and why
- [ ] SCPs / IAM policies enforcing a **model allowlist** (deny unapproved Bedrock
      models) and denying unapproved GPU instance families - with a documented,
      fast approval path communicated to developers
- [ ] **Cost-safe IaC defaults**: Terraform modules / blueprints default to a small
      model, prompt caching enabled, low temperature, `max_tokens` set. Developers
      must actively opt into expensive configurations (the gp3-as-default pattern
      applied to GenAI)
- [ ] Bedrock invocation logging enabled (S3/CloudWatch) with tiered retention
- [ ] Post-optimisation observability: after each change (model swap, routing,
      caching), verify impact in invocation logs and token metrics - optimisations
      regress silently

---

## AgentCore in GovCloud - regulated-workload cost governance

As of August 2026, AWS Bedrock AgentCore capabilities - **memory** (short and long-term),
**policy** (natural-language-to-Cedar tool-access controls), and a **managed harness**
(declarative agent runtime with no orchestration code) - are available in **AWS GovCloud
(US-West)**. This extends the "policy-generation over direct mutation" and "memory with
cost controls" architectural pillars (see `finops-agentic.md`) to regulated and
government cloud environments.

FinOps implications for GovCloud planning:

- The **managed harness** is a new cost surface: compute, environment, and observability
  are bundled into API calls. Treat it with its own cost attribution approach, similar to
  the Managed Agents session-runtime billing documented in `finops-anthropic.md`.
- Apply the same memory cost controls and policy-generation governance patterns already
  documented for commercial regions to GovCloud (US-West) workloads.
- Verify GovCloud-specific pricing separately - GovCloud rates commonly differ from
  commercial-region rates.

Since 6 October 2026, AgentCore short-term memory bills by data volume (ingestion,
retrieval and storage per GB, with a 12 KB to 64 KB billable size per event) rather
than per event. The cost-design consequences, including event expiry as a storage
lever, are in `finops-agentic.md`, "Memory with cost controls".

OpenAI GPT-5.6 Terra and Luna run in both GovCloud (US) Regions since 30 October 2026,
on the Responses, Converse and Chat Completions APIs of bedrock-runtime, with
cross-Region inference confined to the GovCloud Regions. Usage is itemised per model in
Cost Explorer and the CUR as in commercial Regions, but the product attributes above do
not reach GovCloud, so group by usage type there. AWS does not say whether GovCloud
cross-Region inference carries the regional premium of the billing table: read the
model card before sizing. Source: [AWS What's New, 30 October 2026](https://aws.amazon.com/about-aws/whats-new/2026/10/bedrock-openai-runtime-govcloud/),
read 9 November 2026.

---

> *Cloud FinOps Skill by [OptimNow](https://optimnow.io) - licensed under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).*
