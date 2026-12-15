---
name: finops-ai-self-hosted-vs-managed
fcp_domain: "Optimize Usage & Cost"
fcp_capability: "Architecting & Workload Placement"
fcp_capabilities_secondary: ["Usage Optimization", "Rate Optimization"]
fcp_phases: ["Inform", "Optimize"]
fcp_personas_primary: ["FinOps Practitioner", "Engineering"]
fcp_personas_collaborating: ["Product", "Leadership", "Finance"]
fcp_maturity_entry: "Walk"
business_coverage: ["ai-platforms:ai:deep", "on-prem:ai:partial"]
questions:
  - q: "Should we self-host an open-weight model on rented H100s instead of paying per token, and what hidden costs do TCO calculators miss?"
    persona: "AI product owner"
    section: "The hidden cost surface"
  - q: "At what volume does running our own model become cheaper than a managed API?"
    section: "Where self-hosted wins"
  - q: "Which GPU rental vendor should we pick, and what should we check before committing?"
    section: "Vendor selection costs"
  - q: "Can we route some traffic to our own model and the rest to a managed API?"
    section: "The hybrid pattern"
  - q: "Are we mature enough to run inference ourselves?"
    section: "maturity-driven decision rubric"
  - "Faut-il héberger nous-mêmes un modèle open-weight ou payer au token ?"
---

# AI inference: self-hosted vs managed APIs - a FinOps perspective

> FinOps decision framework for AI inference: self-hosted vLLM/SGLang/llama.cpp on rented or
> owned GPUs versus managed APIs (Anthropic, OpenAI, Bedrock, Vertex AI, Azure OpenAI). Covers
> cost mechanics, hidden cost surfaces, organisational maturity prerequisites, hybrid routing
> patterns, and a maturity-driven decision rubric. Use this reference whenever a client raises
> "should we self-host our LLM?" or "build vs buy" for inference workloads.
>
> Built by OptimNow from hands-on enterprise FinOps delivery.

---

## TL;DR

Self-hosted inference looks cheaper on paper at every TCO calculator. The paper
advantage
rarely survives contact with operations, because the calculators omit the operational
maturity tax. The right question is
not "what is cheaper per million tokens?" but "does the client have the in-house expertise
to operate this stack at production grade without burning the savings on incident response,
re-tuning, and migration debt?"

In OptimNow's view, managed APIs (Bedrock, Anthropic, OpenAI, Azure OpenAI, Vertex AI)
are the right default for most organisations in 2026. Self-hosting earns its place only
when a client has genuine ML-Ops maturity in-house, runs predictable high-volume
workloads, and has compliance or cost arbitrage reasons that managed APIs cannot meet.

## Why this matters now

Three drivers make this conversation more common in 2026:

1. **Managed model pricing moves, in both directions.** Rates changed several times during
   2026: Opus 5.5 launched below the Opus 5 rate (`finops-anthropic.md`), Gemini SKU rates
   changed several times and three are scheduled to double on 1 January 2027
   (`finops-vertexai.md`), and DeepSeek's August 2026 repricing raised its rate card
   (`finops-open-weight-vendors.md`). A per-token rate assumed at the start of a project can
   be wrong by its end, which is one reason clients ask whether owning capacity would fix the
   unit cost. Pull the current rates from a live source (<https://optimtoken.optimnow.io>)
   when you build the TCO model, and test the break-even across a range of rates, not one.
2. **Open-weight models have closed the quality gap** for many use cases. Qwen3.6, Llama 4,
   GLM-5.1, Gemma 4 deliver production-grade quality across reasoning, coding, multimodal.
   Self-hosting a capable model is now a production option.
3. **Cloud GPU rental markets are mature**. RunPod, Lambda, CoreWeave, Modal, AWS Capacity
   Blocks, Azure GPU spot. A100/H100/B200 are rentable on-demand or reserved at competitive
   per-hour rates.

The result: more clients ask the question, and many get the answer wrong because they
benchmark on per-token cost without weighing operational reality.

## How each model bills

### Managed APIs (per-token)

| Vendor | Pricing dimension | Optimisation levers |
|---|---|---|
| Anthropic API | Input/output tokens, separate caches, separate batch | Prompt caching (5-minute or 1-hour TTL; reads at 0.1x input, 0.05x or 0.025x on the newest models, see `finops-anthropic.md`), Batch API (50% off), model selection (Haiku/Sonnet/Opus). Note: Fast mode is a speed *premium* (2x, Opus-tier only; out of research preview on Opus 5.5 since 15 October 2026), not a cost lever |
| OpenAI API | Input/output tokens, cached tokens, cache writes (GPT-5.6+), batch, fine-tuned variants | Prompt caching (implicit by default; writes billed at 1.25x input from GPT-5.6, reads discounted), Batch (50% off), background completion windows at 0.7x Standard token rates (two hours) or 0.6x (eight hours) on GPT-6.2 Astra and Sol, GPT-6.1 Terra and GPT-6 Luna (Responses API beta, 17 November 2026). Flex (50% off) stays on older models only and is being wound down, retirement date not yet published: a job that can wait hours goes to Batch where the model offers it (GPT-6.2 Astra and Sol do, and 0.5x is below either window), else to a background window, not Flex (OpenAI [pricing](https://developers.openai.com/api/docs/pricing) and [changelog](https://developers.openai.com/api/docs/changelog), read 21 November 2026). Also model selection, fine-tuning vs prompting tradeoff. Note: Fast (2x) and Ultrafast (6x, on GPT-6 Astra and GPT-6.1 Sol as of October 2026) are speed *premiums*, not cost levers |
| AWS Bedrock | Input/output tokens, provisioned throughput (model units), batch | On-demand vs PT, Application Inference Profiles for cost allocation, prompt caching, batch inference |
| Azure OpenAI | Input/output tokens, PTU reservations, batch | PTU reservations with locality constraint, AOAI spillover, regional placement, fine-tuning costs |
| Vertex AI | Input/output tokens, provisioned throughput, batch | Provisioned throughput with default-PAYG spillover, batch prediction or the Deferred tier for agent calls (both 50% off), model garden alternatives |

You pay only for what you generate. Capacity is the vendor's problem. Quality, uptime, model
updates, security patches, all included in the per-token price.

### Self-hosted (per-hour)

You rent or own GPUs. You pay 24/7 for the time the GPU is allocated, regardless of
utilisation. The rates below are working estimates as of 2026, not vendor quotes or a
benchmark; pull current figures from the providers before building a model.

| Cost line | Per-hour rate (typical 2026) | Notes |
|---|---|---|
| A100 80GB | $1.50 to $2.00 on-demand | Sweet spot for 27B-32B BF16 models |
| H100 80GB | $2.50 to $4.00 on-demand | Faster than A100, premium for large models or low-latency |
| H200 141GB | $3.50 to $5.50 on-demand | Larger memory for 70B+ at full precision |
| B200 192GB | $5.00 to $8.00 on-demand | Frontier hardware, 70B+ MoE workloads |
| RTX PRO 6000 96GB | $1.80 to $2.20 on-demand | Blackwell consumer-class, NVFP4 quants |

These rates are **on-demand**. Reserved or spot can be 40-60% cheaper, with the same caveats
as cloud compute commitments: liquidity risk on reserved, preemption risk on spot.

To this you add:
- **Volume disk** (model weights, caches): block storage runs $0.08 (EBS gp3, us-east-1) to
  $0.17 per GB-month (GCP pd-ssd, us-central1) at hyperscaler list rates read in November
  2026, GPU clouds price volumes in the same order; often $50-200/month
- **Egress** if your traffic leaves the GPU provider
- **Engineer time** (the dominant hidden cost, see below)

## The hidden cost surface of self-hosting

This is the part TCO calculators omit. It is also where most self-hosting projects bleed
their savings. In seven-layer terms (the Tokenomics Foundation stack referenced in
`finops-for-ai.md`), self-hosting on rented GPUs means taking ownership of L2, L3 and
L4 - infrastructure management, inference stack, model management - while a managed
API leaves you only L5 and L6, access and control and demand. Everything below is the
operational bill for those three layers.
The figures in this section are working estimates, not measurements: indicative ranges
to replace with the client's own numbers.

### Operational costs

- **Infrastructure debugging time**: driver/CUDA/vLLM/transformers version mismatches are
  the norm, not the exception. Expect 5-20 hours per upgrade cycle.
- **Capacity planning**: you have to size GPUs, KV cache budgets, batch sizes,
  concurrency limits. Get it wrong and you under-utilise (waste money) or over-commit
  (queue, drop requests).
- **Migration friction**: GPU providers preempt or migrate your pods. Each migration changes
  endpoints, breaks downstream clients unless you have a load balancer or DNS layer.
- **Model lifecycle**: every model update requires re-quantization, re-validation,
  re-deployment. New SOTA models drop monthly.
- **Observability**: logging, metrics, alerting, anomaly detection - all DIY. Managed APIs
  ship this in their console.

### Reliability costs

- **SLA**: managed APIs commit to 99.9% or better, with credits if breached. Your self-hosted
  endpoint is as reliable as your engineers and your GPU provider. Without redundancy and
  failover, expect 95-99% in practice.
- **Latency variance**: cold starts after preemption, queue buildup at peak, GPU memory
  fragmentation. Managed APIs absorb this through their fleet.
- **Incident cost**: when the endpoint goes down at 2am, someone fixes it. Managed: the
  vendor. Self-hosted: your team, on call.

### Compliance and security costs

- **Data residency**: you control where the data sits, which is sometimes a benefit and
  sometimes an obligation (EU clients, HIPAA, regulated industries).
- **Audit trail**: you build it. Managed APIs ship logging, IAM, billing-as-cost-allocation.
- **Network architecture**: PrivateLink, VPC peering, egress control, you design and pay for
  it. Bedrock/Azure OpenAI ship this with the service.
- **Model licensing**: open-weight models have licences (Llama Community, Apache, Qwen).
  Some restrict commercial use, redistribution, or specific industries. You verify and
  comply. Vendors do this for you on managed APIs.

### Talent costs

- **Engineering FTEs**: a credible self-hosted production stack typically requires 0.5-2
  FTE of dedicated ML-Ops/platform engineering. At loaded cost of $150-250k/year per FTE in
  Western Europe or North America, this alone exceeds many clients' projected savings.
- **Specialised expertise**: Triton/TensorRT, vLLM tuning, Kubernetes for GPU workloads,
  model quantization, observability for LLM-specific metrics (TTFT, ITL, throughput per GPU).
  This skill set is scarce and expensive in 2026.

### Vendor selection costs

At scale, self-hosting rarely means one GPU provider. Supply is tight enough that teams
running open-weight models in production spread across several GPU and managed-inference
vendors just to cover peak, and each added vendor is chosen on its hourly rate. Three
costs sit outside that rate and decide whether the cheap vendor is cheap once everything
is counted:

| Hidden cost | What it looks like | What to check before signing |
|---|---|---|
| **Cost-data quality** | No usage export, or an invoice-level total with no per-workload breakdown. Someone rebuilds the visibility by hand, or the spend goes dark and drifts. | Ask for a sample billing export. Can it be split by model, endpoint and team? Does it land in the same allocation pipeline as the rest of the AI spend? |
| **Time to new models** | Some managed-inference vendors take materially longer than others to support a newly released model, so the vendor's roadmap becomes the pace of your own. | When did the vendor make the last two or three relevant open-weight releases deployable, relative to release day? |
| **Contract flexibility** | Reserved GPU terms are hardening: longer commitments, less room to resize or exit. A good rate on a rigid contract is lock-in priced as a discount. | Term length, resize and exit rights, whether reserved and on-demand can be mixed, and what happens to the commitment if the workload moves to a different GPU class. |

The first row is the one FinOps owns outright. A vendor with poor cost data does not
just cost analyst hours: it removes the early warning that stops a spend spiral, which
is the larger exposure. Treat billing-data quality as a selection criterion with a
weight, not as something to fix after the contract is signed, and price the manual
reconciliation effort into the comparison when a vendor fails it.

These stack with the liquidity risk on reserved capacity noted above: every additional
vendor is another commitment to track, another data feed to normalise, and another
place for idle reserved capacity to hide.

*Sourcing note:* these three costs are practitioner-reported, from a FinOps lead running
open-weight inference at very high request volume across multiple GPU vendors (panel
"From AI Spend to AI Economics", https://www.youtube.com/watch?v=jenButL70oY, viewed
20 September 2026). They describe operating experience, not vendor billing mechanics -
verify each against the specific vendors on your shortlist.

### Documented example: capacity classes on a shared GPU fleet

Once inference is self-hosted, idle capacity is a line the provider's bill never shows.
One voice-AI company serving several products from a shared, autoscaled GPU fleet on AWS
splits fleet cost into three capacity classes before it allocates anything to products:

| Class | What it is | What it usually means |
|---|---|---|
| In use | Instance time spent serving work | The cost that unit metrics should carry |
| Idle reserved | Instances running while the fleet scales up or down | The price of elasticity; tune it with scaling policy |
| Dark reserved | Instances running and idle with no scaling activity to explain them | Waste, or an incident |

The third class earned its place in that team: a spike in dark-reserved cost matched a
scaling-policy incident (cached scaling behaviour that kept capacity up), and the
breakdown became the evidence for a credit request to the provider. Treat a dark-reserved
spike as an alert condition, not a month-end finding.

How the split can be built on AWS (mechanics from AWS documentation; the classification
itself is the team's):

- **Group instances into fleets** with the `aws:autoscaling:groupName` tag, which EC2
  Auto Scaling applies to every instance it launches. To see it in the CUR it has to be
  activated as a cost allocation tag in the payer account. AWS's page on AWS-generated
  cost allocation tags documents only `aws:createdBy`, and the activation path for the
  Auto Scaling tag is described in AWS re:Post answers rather than in the billing docs,
  so confirm it appears in your account's cost allocation tag list before building on it.
  Either way, cost allocation tags apply only from activation forward.
- **Separate used from unused instance capacity** where the fleet runs containers.
  Split cost allocation data carries `splitLineItem/ParentResourceId` (the EC2 instance a
  task or pod ran on) and `splitLineItem/UnusedCost` (instance capacity no task or pod
  used). On EKS it covers NVIDIA and AMD GPUs, Trainium and Inferentia since
  September 2025; on ECS it covers vCPU and memory only, so a GPU fleet on ECS needs an
  approximation (the team applied the CPU-based split logic to GPU instances and said
  so). Split cost allocation data is a CUR 2.0 and legacy CUR option, not part of the
  FOCUS 1.2 export (see `finops-focus.md`).
- **Tell idle reserved from dark reserved** with the Auto Scaling group's scaling
  activity history: idle time inside a scaling window is idle reserved, idle time with
  no activity is dark reserved. This join happens outside the CUR.

The same team set unit metrics at the granularity of its own price list (product by model
by region) and smoothed volatile allocation keys over a two-week rolling window, accepting
that a new model or language lags in the numbers for its first two weeks.

*Sourcing note:* practitioner-reported, from Caitlin Johnson (AssemblyAI), "What Does It
Really Cost to Serve an AI Product?", Tokenomicon FinOps X Amsterdam, September 2026
(https://www.youtube.com/watch?v=KacOh4sKhZU, viewed 13 October 2026). AWS mechanics:
split cost allocation columns
(https://docs.aws.amazon.com/cur/latest/userguide/split-line-item-columns.html),
accelerated-instance support
(https://aws.amazon.com/about-aws/whats-new/2025/09/split-cost-allocation-data-amazon-eks-nvidia-amd-gpu-trainium-inferentia-ec2),
Auto Scaling instance tags
(https://docs.aws.amazon.com/autoscaling/ec2/userguide/ec2-auto-scaling-tagging.html),
AWS-generated cost allocation tags
(https://docs.aws.amazon.com/awsaccountbilling/latest/aboutv2/aws-tags.html).

## Where self-hosted wins (when it does)

When the conditions align, self-hosted is meaningfully cheaper and operationally sensible.
The conditions are stricter than GPU vendors' marketing suggests.

1. **High-volume, predictable workloads.** A workload that consistently consumes
   hundreds of millions of tokens per day per model, 24/7, with low variance. One working
   band, used throughout this file (a working estimate, not a benchmark; run the model with
   the estate's own rates): under about 50M tokens/day per model, managed wins; from 50M to
   200M the answer depends on model size, quantisation and utilisation, so run the TCO
   model; the per-token math tips toward dedicated capacity around 200-500M tokens/day.
2. **Strict latency SLOs.** Sub-100ms TTFT requirements that cross-region API calls cannot
   meet. Dedicated GPU close to your application stack wins on tail latency.
3. **Compliance requirements that managed APIs do not satisfy.** Air-gapped environments,
   national security, specific certifications. Note: Bedrock, Azure OpenAI, Vertex AI cover
   most enterprise compliance scenarios in 2026 (HIPAA, FedRAMP, IRAP, ISO 27001, PCI DSS).
4. **Custom model requirements.** Heavily fine-tuned models, abliterated variants, specific
   domain models (legal, biomedical, code) that managed vendors do not host.
5. **IP and data sovereignty as a competitive moat.** Some clients sell trust as a feature
   (defence, healthcare, sovereign clouds). Self-hosting is part of their value proposition.

## Where managed APIs win (most cases)

1. **Variable or growing workloads.** Pay-as-you-go scales naturally. No capacity decisions
   to revisit monthly.
2. **Multi-model needs.** Routing across Sonnet/GPT-5/Gemini/Claude based on task is trivial
   on managed APIs, expensive to replicate self-hosted.
3. **Frontier model requirements.** Anthropic Claude Opus, OpenAI GPT-5, Google Gemini 3 Pro
   are not available as open weights. Self-hosting cannot replicate them.
4. **Limited engineering bandwidth.** Many organisations cannot dedicate 1-2 FTE to
   ML-Ops.
   Managed APIs let small teams ship.
5. **Fast-moving roadmap.** Vendors update models monthly. Managed APIs give you the new
   model with a config change. Self-hosted requires a deployment and validation cycle.

## The hybrid pattern (often the right answer)

Mature organisations rarely pick one and stick with it. They route:

- **Frontier reasoning, agentic workflows, code generation**: managed API (Claude Opus,
  GPT-5, Gemini 3 Pro) where quality matters most
- **High-volume RAG, classification, routing, summarisation**: self-hosted (Qwen3.6, Llama 4,
  Gemma 4) where token volume justifies dedicated capacity
- **Fallback and burst**: managed API absorbs spillover when self-hosted capacity saturates

This requires a routing layer (LiteLLM, custom proxy, or commercial gateway like Portkey,
Helicone). It also requires the team to operate both stacks. The complexity is real and
should be priced into the decision.

## The maturity-driven decision rubric

This is the OptimNow point of view: cost mechanics and compliance matter, but the best
predictor of
self-hosted success is the client's in-house ML-Ops maturity.

### Recommend self-hosted only when **all** of the following are true:

1. **Dedicated platform/ML-Ops team in place.** A dedicated function with budget and
   accountability, rather than "the data team will pick it up" or "our DevOps engineer
   is curious."
2. **The team has shipped GPU workloads in production before.** Not just experimented in a
   notebook. Real production traffic on GPU-backed services, with documented SLOs and
   incident history.
3. **Observability and CI/CD for ML are already running.** If basic ML platform hygiene
   (model registry, evaluation harness, deployment pipelines, drift monitoring) is
   missing, self-hosted inference will exacerbate, not solve, operational problems.
4. **Workload pattern is high-volume and predictable.** Backed by 90 days of usage data
   showing consistent traffic, not aspirational projections.
5. **Cost arbitrage is meaningful, not marginal.** A credible TCO model showing 30%+ savings
   net of operational overhead. If the savings are 10-15%, the operational tax described
   above usually consumes them.

If any of the above is missing, default to managed APIs. Revisit in 12-18 months.

### Recommend managed APIs when:

- The client is at FinOps Crawl or Walk maturity on AI workloads
- The team is small (<10 engineers total, <2 dedicated to AI)
- Workload is variable, exploratory, or under 50M tokens/day per model (the lower edge of
  the working band in "Where self-hosted wins")
- Compliance is met by Bedrock, Azure OpenAI, Vertex AI, or Anthropic Enterprise
- Speed-to-market matters more than per-token cost optimisation
- The client wants frontier model access (Opus, GPT-5, Gemini Pro)

### Consider hybrid when:

- The client is at FinOps Run maturity with a dedicated AI platform team
- They have at least one workload meeting all five self-hosted criteria
- They also have variable or frontier workloads better suited to managed
- They have or are willing to build a routing layer with operational maturity to match

## What to ask a client before recommending

Before pricing self-hosted vs managed, run these diagnostic questions:

1. Who would own this stack day-to-day? Name them. What else is on their plate?
2. What is your current incident response capability for production AI services?
3. Show me 90 days of token usage data, broken down by use case and model.
4. What is the latency SLO of your end-user application? Have you measured tail latencies on
   managed APIs vs your candidate self-hosted setup?
5. What compliance requirements does your AI workload have, specifically? (Not generic
   "we are regulated.")
6. If you go self-hosted and the model needs an upgrade in 6 months, who validates,
   re-deploys, and rolls back if needed?
7. What is the cost of one hour of downtime on this service to the business?
8. Have you priced the routing/fallback layer if you go hybrid?
9. For each GPU or inference vendor on the shortlist: have you seen a sample billing
   export, and can it be allocated by model and team without manual rework?

If they cannot answer 1, 2, 3, 6 with concrete specifics, they are not ready for
self-hosted. Frame this honestly. Recommending self-hosted to a client who cannot operate it
is not a cost-optimisation strategy. It is creating future technical debt that will be
billed to the same FinOps budget as remediation.

## Common anti-patterns

These are the failure modes OptimNow has seen repeatedly in 2024-2026; the figures are
from those cases, not a benchmark:

- **TCO calculator without operational tax.** Putting the self-hosted per-token rate next
  to the managed per-token rate and stopping there, omitting the FTE cost, oncall burden,
  migration overhead, retuning cycles. The headline gap is usually several-fold in favour
  of self-hosting, which is exactly why it survives scrutiny for so long. In those cases
  the TCO model was wrong by a factor of 2-5x.
- **"We will figure it out" sizing.** Provisioning A100s without 90 days of usage data,
  ending up at 15-25% utilisation. The per-token math collapses immediately.
- **No fallback plan.** Single-pod self-hosted in one region, no redundancy. First
  preemption causes a P1 incident and a panicked email to the FinOps team about "why is
  managed API so expensive in this report?"
- **Decision driven by data residency theatre.** "We must self-host because EU." Bedrock has
  EU regions. Azure OpenAI has EU regions. Claude is served from EU Regions on Bedrock,
  although Anthropic's own API offers only US-only or global inference, with no EU option
  ([Anthropic data residency](https://platform.claude.com/docs/en/manage-claude/data-residency),
  read 9 November 2026). Verify the actual requirement before assuming managed APIs cannot
  meet it.
- **Custom model when off-the-shelf would do.** Self-hosting a fine-tuned model that
  marginally beats Claude Sonnet on a narrow benchmark, while costing 3x more all-in.
- **Self-hosting frontier alternatives.** "We will run Llama 3.1 405B instead of Claude
  Opus." The infrastructure cost of running a 405B model in production is high, and
  clients who attempt it have underestimated it by an order of magnitude.

## Connecting back to FinOps phases

| Phase | Self-hosted vs managed posture |
|---|---|
| Inform | Default to managed APIs. Establish token usage visibility, model cost allocation, by use case and team. Without this data, the self-hosted question cannot be answered. |
| Optimize | Apply commitment, caching, batch, model selection on managed APIs. Most savings come from these levers, not from self-hosting. |
| Operate | Now, and only now, evaluate self-hosted for specific workloads meeting the criteria above. Build routing/fallback layers. Treat self-hosted inference as a capability the FinOps practice manages alongside cloud commitments. |

## Connecting back to OptimNow methodology

This sits squarely in the **diagnose before prescribing** principle. The self-hosted vs
managed question is one of the most frequent AI FinOps questions, and one where the
recommendation often goes wrong because the operating cost is left out. The
OptimNow approach is to:

1. Refuse to answer the question without 90 days of usage data and a clear view of the
   client's ML-Ops maturity.
2. Use managed APIs as the default unless the client demonstrably meets all five
   self-hosted criteria.
3. Frame the operational tax honestly. Hidden costs are real costs. A 30% TCO saving that
   requires hiring two engineers is not a 30% saving.
4. When self-hosted is justified, recommend hybrid first: self-host the predictable
   high-volume workloads, keep managed APIs for frontier and variable workloads.
5. Treat the routing layer (LiteLLM, gateway) as part of the self-hosted commitment, not an
   afterthought.

## References (other files in this skill)

- `finops-for-ai.md` for AI cost mechanics, allocation, ROI framework
- `finops-open-weight-vendors.md` for the third channel: buying an open-weight model
  from the lab that trained it (DeepSeek, Qwen, Kimi, GLM hosted APIs)
- `finops-genai-capacity.md` for provisioned vs shared capacity and traffic shape
- `finops-anthropic.md`, `finops-bedrock.md`, `finops-azure-openai.md`, `finops-vertexai.md`
  for managed API specifics
- `finops-ai-value-management.md` for AI investment governance, stage gates

---

> *Cloud FinOps Skill by [OptimNow](https://optimnow.io) - licensed under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).*
