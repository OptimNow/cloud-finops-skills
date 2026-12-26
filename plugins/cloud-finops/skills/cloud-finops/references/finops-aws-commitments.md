---
name: finops-aws-commitments
fcp_domain: "Optimize Usage & Cost"
fcp_capability: "Rate Optimization"
fcp_capabilities_secondary: ["Architecting & Workload Placement", "Forecasting"]
fcp_phases: ["Optimize", "Operate"]
fcp_personas_primary: ["FinOps Practitioner", "Finance"]
fcp_personas_collaborating: ["Engineering", "Procurement", "Leadership"]
fcp_maturity_entry: "Walk"
business_coverage: ["aws:commitments:deep", "aws:contracts:partial"]
questions:
  - q: "How should we size our first Savings Plan when our usage is seasonal?"
    section: "Phased purchasing"
  - "Compute Savings Plan or EC2 Instance Savings Plan: which one, and what does the flexibility cost us?"
  - "Our Savings Plans expire in 90 days. Do we renew the same shape, change instrument or let them lapse?"
  - q: "Can we sell, exchange or shrink AWS reservations we no longer need?"
    section: "Commitment portfolio liquidity"
  - "We have an EDP. Do Savings Plans still make sense, and which discount applies first?"
  - "Is Spot a commitment alternative for our workloads, or a complement to one?"
  - "Combien faut-il s'engager en Savings Plans, et sur quelle durée, quand l'usage est saisonnier ?"
  - q: "How much of our cloud spend should sit under commitment, and what is the risk if the business changes?"
    persona: "Executive"
    section: "Commitment portfolio liquidity"
---

# AWS Commitment Discounts

> AWS rate-optimisation instruments and the decisions around them: Savings Plans
> (Compute, EC2 Instance, SageMaker AI, Database), Reserved Instances, Spot, the
> commitment decision tree, portfolio liquidity and phased purchasing, and how an EDP
> interacts with them (negotiation is in `finops-cloud-contracts.md`). Kept separate from `finops-aws.md` so a commitment question does not
> load the AWS pattern catalogue. For AWS billing data and allocation, see
> `finops-aws-billing.md`; for rightsizing and service-specific optimisation, `finops-aws.md`.

---

## Commitment discounts

### Compute commitment instruments

AWS provides six distinct instruments for reducing compute costs, plus a separate
Database Savings Plan (covered in `finops-aws-commitments-databases.md`). Each has different
flexibility, discount depth, and risk profile. A common mistake is treating them as
alternatives when they are designed to be layered.

AWS now documents **four Savings Plan types** in its plan-types reference: Compute,
EC2 Instance, SageMaker AI, and Database. SageMaker AI Savings Plans are a separate
product from Compute Savings Plans - **Compute Savings Plans no longer cover SageMaker**.
Source: https://docs.aws.amazon.com/savingsplans/latest/userguide/plan-types.html

**Instrument comparison:**

| Instrument | Discount depth | Flexibility | Commitment type | Term | Covers |
|---|---|---|---|---|---|
| EC2 Standard RI | Up to 72% | Lowest - locked to instance type, region, OS, tenancy | Rate; capacity only if zonal | 1yr or 3yr | EC2 only |
| EC2 Convertible RI | Up to 66% | Medium - can change instance family, OS, tenancy | Rate; capacity only if zonal | 1yr or 3yr | EC2 only |
| EC2 Instance Savings Plan | Up to 72% | Medium - locked to instance family and region | Spend-based ($/hr) | 1yr or 3yr | EC2 only |
| Compute Savings Plan | Up to 66% | Highest - any instance family, region, OS | Spend-based ($/hr) | 1yr or 3yr | EC2, Fargate, Lambda |
| SageMaker AI Savings Plan | Up to 64% | Flexible across SageMaker AI usage | Spend-based ($/hr) | 1yr or 3yr | SageMaker AI (training, inference, notebooks) |
| Spot Instances | Up to 90% | Variable - can be interrupted with 2 min notice | None (market-priced) | None | EC2, EKS nodes, EMR, SageMaker Training |

**Critical distinctions that are easy to miss:**

1. **EC2 Instance Savings Plans match Standard RI discount depth** (up to 72%) but
   are spend-based, not capacity-based. They offer the same discount with more
   flexibility (any size within the instance family). In the AWS estates OptimNow
   has reviewed, EC2 Instance SPs have replaced Standard RIs as the default choice.

2. **Compute Savings Plans are shallower** (up to 66%) but cover EC2, Fargate, and
   Lambda. The flexibility premium costs ~6% discount depth vs EC2 Instance SPs.
   The "up to 72%" and "up to 66%" figures are 3-year All Upfront ceilings; with no
   upfront payment the gap is wider. Measured on the 2026-10-25 OptimToken catalogue
   (Linux, US East, no upfront), the median per-row gap between the Compute SP and the
   Standard RI is 9.4 points at 1 year (median discounts 27.4% and 37.0%) and 6.5
   points at 3 years (50.0% and 56.7%), so the premium shrinks with the term. The gap
   is the median of the row differences, not the difference of the two medians.
   **The Standard RI discount is not one number across families.** On the same
   catalogue the 6th and 7th generation families (m6i, m7i, c6i, r6i, m6a, c6a, r6a,
   m7g, c7g, r7g) take 33.6% to 34.1% off at 1 year, where the 5th generation and
   Graviton2 families (t3, m5, c5, r5, t3a, m5a, c5a, t4g, m6g, c6g, r6g) take 36.4%
   to 37.4%; the Compute SP is flat, 26.4% to 28.3%, across all of them. A migration
   between the two groups is therefore costed off the row, not the median. Current
   values: <https://optimtoken.optimnow.io/guides/savings-plans-vs-reserved-instances> (page) and
   <https://optimtoken.optimnow.io/guides/savings-plans-vs-reserved-instances/figures.json> (data);
   with the cloud-finops MCP, `get_live_figures("savings-plans-vs-reserved-instances")`.
   Compute SPs **do not cover SageMaker** - SageMaker AI workloads need their own
   SageMaker AI Savings Plan, which is a separate purchase.

3. **Of the discount instruments, only zonal RIs reserve capacity.** A zonal RI,
   Standard or Convertible, reserves capacity in its AZ; a regional RI and every Savings
   Plan reserve none ([RI scope](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/reserved-instances-scope.html),
   read 9 November 2026). If you need guaranteed capacity in a specific AZ (e.g. GPU
   instances, high-demand regions), the routes are a zonal RI, an On-Demand Capacity
   Reservation (capacity without a discount, which a regional RI or a Savings Plan then
   discounts, and which bills when empty: see "On-Demand Capacity Reservations (ODCR) -
   billed when empty" below), or, for ML accelerators, an EC2 Capacity Block. A Capacity Block
   is paid up front, but since 6 November 2026 CUR 2.0 and Cost Explorer amortise
   that fee over the reservation, so GPU block spend no longer spikes on the purchase
   date in amortised views (see "Deriving the amortised view from CUR 2.0" in
   `finops-allocation-showback.md`). A block is booked in 1-day steps up to 14 days and
   7-day steps up to 182 days, can start up to 8 weeks ahead, is priced by supply and
   demand at purchase, and cannot be cancelled, moved or split; Savings Plans and RI
   discounts do not apply to it. Termination starts at 11:00 UTC on the last day (blocks
   end at 11:30 UTC), so jobs must checkpoint before then
   ([purchase](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/capacity-blocks-purchase.html),
   [billing](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/capacity-blocks-pricing-billing.html),
   [considerations](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/ec2-capacity-blocks.html),
   read 4 December 2026).

   **SageMaker training plans are a capacity reservation, not a discount.** A plan is
   one or more Reserved Capacity blocks of accelerated ml instances (1 to 182 days in
   1-day steps; 1, 2, 4, 8, 16, 32 or 64 instances; bookable up to 8 weeks ahead), paid
   up front, bought for one target resource type (training jobs, HyperPod, inference
   endpoints or Studio apps). The purchase is final: it cannot be cancelled or resized,
   only extended to a new end date. Since 17 December 2026 the owner can add or remove
   other eligible resource types after purchase (never the type the plan was bought
   for, and not on a plan with UltraServer capacity), so idle hours in a training block
   can serve inference or Studio work, and can share the plan through AWS RAM with
   accounts, OUs or the whole organisation, in the plan's Region. The owner pays for the
   whole plan: consumer accounts are not charged for the capacity or for the compute
   time their workloads use on it, so its cost sits in the owner's account and has to be
   allocated by usage in showback. Size it to a scheduled workload, give idle hours
   inside the block an owner, and do not count it as Savings Plan coverage
   ([SageMaker training plans](https://docs.aws.amazon.com/sagemaker/latest/dg/reserve-capacity-with-training-plans.html),
   read 23 November 2026;
   [resource types](https://docs.aws.amazon.com/sagemaker/latest/dg/training-plan-associate-resource-types.html)
   and [sharing](https://docs.aws.amazon.com/sagemaker/latest/dg/training-plan-resource-sharing-ram.html),
   read 19 December 2026).

   **EC2 Auto Scaling fills reservations first only when told to (as of December
   2026).** By default an Auto Scaling group prioritises Availability Zone balance
   when it consumes Capacity Reservations: with On-Demand fallback it spreads
   instances evenly and launches On-Demand in a zone that has no reserved capacity
   left, even while reservations sit empty in another zone. Filling reservations
   first is a setting, the `reservations-then-balanced` Availability Zone
   distribution strategy: the group launches into the reservations it targets (one
   Capacity Reservation ID or a Capacity Reservation resource group, which must be
   named), spreads only the remainder evenly, and on scale-in removes instances
   outside a reservation first. It covers On-Demand Capacity Reservations, Capacity
   Blocks and interruptible Capacity Reservations. Separately, the group's
   Capacity Reservation preference (`capacity-reservations-first`,
   `capacity-reservations-only`, `none`, or `default`, which follows the launch
   template) decides whether reserved capacity is used at all. For an idle ODCR or
   Capacity Block behind an Auto Scaling group, check both settings before
   concluding that demand is missing. Sources:
   [Target Capacity Reservations](https://docs.aws.amazon.com/autoscaling/ec2/userguide/target-capacity-reservations.html)
   and [Availability Zone distribution](https://docs.aws.amazon.com/autoscaling/ec2/userguide/ec2-auto-scaling-availability-zone-balanced.html),
   read 12 December 2026.

4. **Convertible RIs provide mid-term liquidity.** EC2 Instance Savings Plans offer
   similar flexibility at equal or better discount depth, but they are locked for
   the full term - no modifications allowed once purchased, beyond a return in the
   first days after a purchase error (see "Commitment portfolio liquidity" below,
   which sets the limits). Convertible RIs can be
   exchanged mid-term for a different configuration (instance family, OS, tenancy),
   which means you can reshape the commitment as workloads evolve without waiting
   for expiry. They sell in both 1-year and 3-year terms, so mid-term exchange is
   available at either horizon - a 1-year Convertible is the most liquid RI shape
   on offer. This mid-term exchange capability is one of the commitment
   liquidity mechanisms (see "Commitment portfolio liquidity" below). Note:
   Convertible RIs cannot be sold on the RI Marketplace - only Standard RIs can -
   so the liquidity trade-off is mid-term exchange flexibility vs secondary market
   resale.

5. **Standard RI resale is narrow, and closed under discount programmes.** The AWS
   Service Terms (5.6.1) bar reselling an RI purchased "through a discount program
   (Reserved Instance Volume Discounts or otherwise)" without AWS's prior approval,
   which covers RIs bought under an EDP or Private Pricing Agreement; practitioners date
   enforcement for EDP customers to January 2024, which no AWS page states. Without a
   discount, resale is still capped (see "Commitment portfolio liquidity" below), so
   phased purchasing with staggered expiry dates is the primary liquidity strategy for
   most estates.

6. **Spot is not a commitment** - it is a market mechanism. It belongs in the compute
   cost strategy but should not be compared directly against commitment instruments.

### On-Demand Capacity Reservations (ODCR) - billed when empty

**An unused Capacity Reservation bills like a running instance.** An On-Demand Capacity
Reservation (ODCR) is charged at the equivalent On-Demand rate from the moment it is
provisioned, per second (60 seconds minimum), whether or not an instance runs in it;
when a matching instance runs in it, you pay for the instance and nothing for the
reservation. Savings Plans and regional RIs discount it: AWS applies their discount to
running instances first and to unused reservations with what is left; a zonal RI's
discount does not apply to Capacity Reservations.

Two consequences:

- An ODCR left behind after a launch, a DR test or a migration costs a full On-Demand
  instance per empty slot until someone cancels it.
- Spare Savings Plan or regional RI commitment lands on the empty slots, so commitment
  utilisation stays high while the capacity sits idle: read reservation usage, not
  only commitment utilisation.

In CUR 2.0 the idle part is `capacity_reservation_capacity_reservation_status = 'Unused'`
with usage type `UnusedBox`; a cancelled future-dated reservation can carry a
cancellation charge on the same usage type. Give every ODCR an owner and an end date
([Capacity Reservation pricing and billing](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/capacity-reservations-pricing-billing.html),
read 26 November 2026).

### Compute commitment decision tree

```
START: What compute service runs the workload?
│
├── EC2 (including self-managed databases, custom AMIs, GPU workloads)
│   │
│   ├── Is the workload fault-tolerant and interruptible?
│   │   ├── YES → Use Spot Instances (up to 90% discount)
│   │   │         - Diversify across 10+ instance types and all AZs
│   │   │         - Implement interruption handling (2-min warning)
│   │   │         - Fixed On-Demand base in the ASG, not On-Demand failover
│   │   │         - Good for: batch, ML training, CI/CD, stateless web tiers
│   │   │
│   │   └── NO → Is the workload stable and predictable (90+ days)?
│   │       ├── NO → Stay On-Demand. Re-evaluate quarterly.
│   │       │
│   │       └── YES → Has it been right-sized?
│   │           ├── NO → Right-size first (see "Compute rightsizing" in finops-aws.md)
│   │           │
│   │           └── YES → Do you need guaranteed capacity in a specific AZ?
│   │               ├── YES → Zonal RI (reserves capacity in that AZ), or an
│   │               │         ODCR discounted by a Savings Plan or regional RI
│   │               │
│   │               └── NO → Will it stay in the same instance family + region?
│   │                   ├── YES → EC2 Instance Savings Plan (up to 72%)
│   │                   │         Best default choice. Same discount as
│   │                   │         Standard RI, but flexible on size within
│   │                   │         the family. Spend-based, no capacity lock.
│   │                   │
│   │                   └── NO / UNSURE → Compute Savings Plan (up to 66%)
│   │                         Covers any instance family and region.
│   │                         ~6% discount penalty vs Instance SP, but
│   │                         protects against architecture changes.
│   │
│   └── Special case: GPU / accelerated compute (P, G, Inf, Trn families)
│       - Capacity scarcity is the primary risk, not just cost
│       - Zonal RIs, ODCRs or Capacity Blocks may be necessary
│       - EC2 Instance SPs work if capacity is available on-demand
│       - The Compute SP discounts a GPU shape less than CPU families:
│         g5.xlarge 21.3% off at 1 year against 27.5% on the CPU families,
│         while the Standard RI gives it the CPU rate (37.0%); p3.2xlarge
│         has no Compute SP rate in AWS's price file (measured on the
│         2026-10-25 OptimToken catalogue, no upfront; current values:
│         https://optimtoken.optimnow.io/guides/savings-plans-vs-reserved-instances (page),
│         https://optimtoken.optimnow.io/guides/savings-plans-vs-reserved-instances/figures.json (data),
│         or get_live_figures("savings-plans-vs-reserved-instances"))
│       - Spot is viable for ML training with checkpointing
│       - For SageMaker-based ML: see "SageMaker operational FinOps" in finops-aws.md
│
├── Fargate (ECS or EKS on Fargate)
│   │
│   ├── Is usage stable and predictable?
│   │   ├── NO → Stay On-Demand. Fargate scales to zero, so idle cost
│   │   │         is already low. Focus on task right-sizing instead.
│   │   │
│   │   └── YES → Compute Savings Plan (only instrument that covers Fargate)
│   │             - Fargate Spot available for fault-tolerant ECS tasks
│   │               (up to 70% discount, but can be interrupted); EKS
│   │               on Fargate has no Spot and no Arm (Graviton) option
│   │             - EC2 Instance SPs and Standard RIs do NOT cover Fargate
│   │
│   └── Consider: would ECS/EKS on EC2 be cheaper?
│       At sustained high utilisation, EC2-backed containers with
│       Savings Plans or RIs can be 30-50% cheaper than Fargate.
│       Trade-off is cluster management overhead.
│
├── Lambda
│   │
│   ├── Is monthly Lambda spend significant (>$5K/month)?
│   │   ├── NO → Lambda cost is likely immaterial. Optimise duration
│   │   │         and memory allocation, but commitment is not worth
│   │   │         the management overhead.
│   │   │
│   │   └── YES → Compute Savings Plan (only instrument for Lambda)
│   │             - Discount applies to Lambda duration charges
│   │             - Does NOT apply to Lambda requests (invocations)
│   │             - Also consider: is the workload better suited to
│   │               Fargate or EC2? High-volume, long-running Lambda
│   │               functions often cost less on Fargate.
│   │
│   └── Lambda Provisioned Concurrency:
│       Charges for allocated concurrency even when idle. Treat this
│       as a form of capacity commitment - only use for latency-critical
│       functions where cold starts are unacceptable.
│
├── SageMaker AI (ML inference and training)
│   │
│   ├── Training jobs → Spot via SageMaker Managed Spot Training
│   │   (up to 90% discount; requires checkpoint support)
│   │   Scheduled run needing guaranteed accelerators → SageMaker
│   │   training plan (capacity reservation, paid up front, final)
│   │
│   └── Inference endpoints
│       ├── Stable, predictable → SageMaker AI Savings Plan
│       │   (Compute Savings Plans no longer cover SageMaker -
│       │   this is the only Savings Plan that does)
│       ├── Variable → SageMaker Serverless Inference (no commitment)
│       └── Real-time with auto-scaling → evaluate Inference Components
│           for multi-model packing before committing
│
└── EKS (Kubernetes)
    │
    ├── EKS on EC2 → commitment applies to the EC2 node group
    │   (use EC2 decision tree above for the underlying instances)
    │   - Karpenter can shift node types dynamically; favour Compute
    │     Savings Plans over Instance SPs if Karpenter is active
    │   - Spot nodes work well for stateless pods with proper
    │     disruption budgets and node affinity rules
    │   - For cost attribution: see finops-kubernetes.md
    │   - EKS Auto Mode GPU fee reduction (see "GPU node pools and EKS
    │     Auto Mode fee reduction" in finops-kubernetes.md) makes
    │     Auto Mode more cost-competitive vs self-managed node groups
    │     for GPU workloads
    │
    └── EKS on Fargate → use Fargate decision tree above
```

### Savings Plan types - detailed comparison

| Dimension | Compute Savings Plan | EC2 Instance Savings Plan | SageMaker AI Savings Plan |
|---|---|---|---|
| Commitment | $/hr spend for 1yr or 3yr | $/hr spend for 1yr or 3yr | $/hr spend for 1yr or 3yr |
| Discount depth | Up to 66% | Up to 72% | Up to 64% |
| Instance family | Any | Locked to one family (e.g. m6i) | Any SageMaker AI instance |
| Region | Any | Locked to one region | Any |
| OS | Any | Any | N/A |
| Tenancy | Any | Any | N/A |
| Size | Any | Any (flexible within family) | Any |
| Covers Fargate | Yes | No | No |
| Covers Lambda | Yes | No | No |
| Covers SageMaker AI | **No** (changed - was previously included) | No | Yes |
| Payment options | No Upfront, Partial Upfront, All Upfront | No Upfront, Partial Upfront, All Upfront | No Upfront, Partial Upfront, All Upfront |
| Discount by payment | All Upfront > Partial > No Upfront | All Upfront > Partial > No Upfront | All Upfront > Partial > No Upfront |

A separate **Database Savings Plan** also exists (see
`finops-aws-commitments-databases.md`). Plan-types reference:
https://docs.aws.amazon.com/savingsplans/latest/userguide/plan-types.html

**Payment option guidance:**
- **No Upfront** - lowest risk, lowest discount. Best starting point for organisations
  new to commitments or with cash flow constraints.
- **Partial Upfront** - moderate risk, ~2-4% deeper discount. Good for steady-state
  workloads with 6+ months of stable history.
- **All Upfront** - highest discount (~5-8% deeper than No Upfront) but full capital
  outlay. Only justified for workloads with multi-year stability AND when the discount
  delta exceeds your cost of capital.

### Spot Instances

For fault-tolerant, interruptible workloads, Spot offers up to 90% discount over On-Demand.

**Appropriate workloads for Spot:**
- Batch processing, data pipelines, ML training jobs
- CI/CD build environments
- Stateless web tier behind a load balancer (with proper drain handling)
- Development and test environments
- EKS worker nodes for stateless pods (with pod disruption budgets)

**Not appropriate for Spot:**
- Stateful applications without checkpoint/resume logic
- Production databases
- Workloads with strict latency or availability SLAs
- Single-instance workloads with no failover

**Spot best practices:**
- Be flexible across at least 10 instance types per workload and configure every
  Availability Zone: a Spot capacity pool is one instance type in one AZ, so a narrow
  request concentrates interruptions
- Implement interruption handling (2-minute warning via EC2 metadata or EventBridge)
- Use an EC2 Auto Scaling mixed instances policy with the `price-capacity-optimized`
  allocation strategy, and set `OnDemandBaseCapacity` for the floor that must never be
  interrupted. Do not design On-Demand failover as the interruption strategy: AWS
  strongly discourages it, because it can drive further Spot interruptions and On-Demand
  capacity for the same instance type and AZ may be short too
- Do not set a maximum price. Without one you pay the current Spot price; AWS does not
  recommend the parameter, because a maximum price makes interruptions more frequent
- For containers: use Karpenter (EKS) or Fargate Spot (ECS) for managed Spot lifecycle
- Monitor Spot interruption frequency by instance type - some types are more stable

Sources, read 6 November 2026:
<https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/spot-best-practices.html> (10 instance
types, all AZs, the On-Demand failover warning, `price-capacity-optimized`) and
<https://docs.aws.amazon.com/AWSEC2/latest/APIReference/API_SpotMarketOptions.html>
(maximum price).

**Spot savings estimation:**
Spot discounts vary by instance type, region, and AZ. The Spot Placement Score API
indicates how likely a Spot request will be fulfilled. Use the EC2 Spot Advisor for
historical interruption rates. Typical realised savings are 60-80% (not the theoretical
90% maximum).

**Measured interruptions for estates already on Spot:** since 5 January 2026, EC2
Capacity Manager reports Spot Total Count, Spot Total Interruptions and Spot Interruption
Rate by Region, Availability Zone and account, at no extra cost. Capacity Manager must be
enabled first, per account or organisation-wide from the management account. Source:
<https://aws.amazon.com/about-aws/whats-new/2026/01/ec2-capacity-manager-spot-interruption-metrics/>,
read 5 November 2026. To find Spot candidates and check availability before a move, see
`playbooks/aws-spot-candidate.md`.

### Compute commitment layering strategy

The instruments are designed to be stacked, not chosen in isolation. The layering
order matters because AWS applies discounts in a specific sequence.

**Discount application order (steps 2 and 3 AWS-documented):**
1. Spot pricing (market rate, applied first)
2. Reserved Instances (capacity + rate, applied to matching On-Demand usage)
3. Savings Plans (spend-based, applied to remaining eligible On-Demand usage; EC2 Instance
   Savings Plans before Compute Savings Plans, because Compute Savings Plans apply more broadly)
4. EDP / Private Pricing (portfolio discount, applied last, to the already-discounted amount
   of eligible spend, RI- and Savings Plan-covered usage included, not only to what is left
   On-Demand). AWS does not document this step in its public billing pages: it is practitioner
   consensus for current paper, and the addendum's scope clause decides (see
   "Private Pricing (EDP) and the commitment instruments" below)

**Within the Savings Plans layer the order is fixed, not random.** In a consolidated billing
family, a plan covers its owner account's usage first and reaches other accounts only when
discount sharing allows it, through the organisation's setting or, since 17 November 2026,
a setting on the plan itself (next paragraph). AWS then ranks the eligible usage by savings percentage (the Savings
Plans rate against the On-Demand rate) and applies the commitment to the highest first; on a
tie, the usage with the lowest Savings Plans rate goes first. Coverage continues until the
hour's commitment is spent, and the rest is billed On-Demand. Two consequences for showback:
the owning account is served before anyone else, and deep-discount usage absorbs the
commitment before shallow-discount usage. A team's covered share can therefore move when
another team's usage mix changes, with no change in its own usage. Explain that movement from
this rule rather than treating it as a data error, and allocate on the amortised view (see
`finops-allocation-showback.md`). Source:
<https://docs.aws.amazon.com/savingsplans/latest/userguide/sp-applying.html>, read
30 October 2026.

**Sharing set per commitment, and credits split by team (AWS, 17 November 2026).** Each
Reserved Instance or Savings Plan can carry its own sharing preference ("level sharing"),
set from its inventory page whether it was bought in a linked account or the payer. It
names the accounts allowed to use the discount through a Cost Category whose rules use
the Accounts dimension only, and it overrides the organisation's group sharing preference
for that commitment. The rule chosen must include the account that owns the commitment;
the management account can be named in a level-sharing rule but cannot sit in a sharing
group, and one Cost Category can serve credits and commitments alike. This is the answer
to "stop one business unit's plan covering another's usage": scope the plan to the
unit's accounts instead of turning sharing off for the whole organisation. For Reserved
Instances and Savings Plans, group and level sharing each take a mode, chosen when the
preference is set. **Prioritized**
serves the owner, then the named accounts, then lets what is left flow to the other
sharing-activated accounts of the organisation: it fits "our plan covers us first" and
keeps utilisation. **Restricted** keeps the remainder inside the group or rule, and its
cost is utilisation: hours the unit does not use are no longer absorbed elsewhere, so a
Restricted plan needs the unit's own usage floor, not the organisation's. Keep it for a
legal or budget fence. Either mode only narrows sharing among accounts that have sharing
turned on. Credits follow the same model (a credit shared at level has no mode): Credit
Group Sharing in Billing Preferences sets the default every new credit inherits, and a
credit can be split by
amount, percentage or evenly and transferred to other linked accounts of the payer. Each
part keeps the original's expiry date and service eligibility and its sharing setting,
and the receiving account consumes a transferred credit first; splits are permanent, at
most 100 per credit family. Timing: a change made before the month closes is reapplied to
the month to date, and the final bill uses the preferences in place at 23:59:59 UTC on
the last day of the month; AWS restates the rule for group and level sharing alike in
its blog of 15 December 2026. Sources:
<https://aws.amazon.com/about-aws/whats-new/2026/11/aws-benefits-sharing-capabilities/>,
<https://docs.aws.amazon.com/awsaccountbilling/latest/aboutv2/ri-turn-off.html> and
<https://docs.aws.amazon.com/awsaccountbilling/latest/aboutv2/credits-split-transfer.html>,
read 21 November 2026; the modes and the shared Cost Category from the
[AWS Cloud Financial Management blog, 15 December 2026](https://aws.amazon.com/blogs/aws-cloud-financial-management/use-the-same-sharing-controls-and-cost-categories-for-credits-savings-plans-and-reserved-instances/)
and the first Billing guide page above, read 19 December 2026.

**Recommended layering approach:**

```
Layer 1: Spot (for interruptible workloads)
  ↓ removes 15-40% of compute from the commitment equation entirely
Layer 2: Compute Savings Plans (broad baseline)
  ↓ covers the predictable floor across EC2 / Fargate / Lambda
Layer 3: EC2 Instance Savings Plans (high-stability EC2 workloads)
  ↓ captures the extra ~6% discount for workloads locked to a family+region
Layer 4: SageMaker AI Savings Plan (if SageMaker spend is material)
  ↓ separate purchase - Compute SPs no longer cover SageMaker AI
Layer 5: Database Savings Plan (if RDS/Aurora spend is material - see finops-aws-commitments-databases.md)
  ↓ separate purchase - Compute SPs do not cover managed databases
Layer 6: Zonal RIs or ODCRs (capacity reservation needs only)
  ↓ only where guaranteed AZ capacity is required (GPU, scarce types)
Layer 7: EDP (portfolio-wide, if eligible)
  ↓ applies on top of everything above, to the already-discounted spend
Layer 8: On-Demand (variable / new workloads)
  ↓ buffer for growth, experimentation, and workloads under evaluation
```

**Sizing the commitment - the 70/20/10 guideline:**
- **70% of steady-state compute:** covered by Savings Plans and/or RIs. This is the
  floor that will not change during the commitment term.
- **20% variable buffer:** On-Demand capacity for scaling, new workloads, and seasonal
  variation. This is deliberately uncommitted.
- **10% Spot opportunity:** workloads that can tolerate interruption, running on Spot
  to capture the deepest discounts.

These ratios are starting points, not targets. Mature organisations (Run maturity) may
push committed coverage to 80%+ while maintaining Spot at 10-15%.

### Commitment portfolio liquidity

The deepest discount means nothing if you cannot adapt when workloads change.
Commitment liquidity - the ability to reshape, rebalance, or exit your commitment
portfolio without wasting money - is as important as discount depth. Every commitment
purchase decision should be evaluated on two axes: how much does it save, and how
much flexibility does it preserve?

AWS commitment instruments offer four forms of liquidity (AWS documentation read
18 November 2026):

| Liquidity mechanism | How it works | Available on |
|---|---|---|
| **Secondary market resale** | Sell unused Standard RIs on the RI Marketplace to recover value | Standard RIs only, within a lifetime cap; not for RIs bought under a discount programme without AWS's approval |
| **Mid-term exchange** | Exchange a Convertible RI for a different configuration (family, OS, tenancy) without losing the commitment value | Convertible RIs only |
| **Purchase-error return** | Return a Savings Plan bought in error: any upfront payment is refunded in full, and the usage it covered is billed at On-Demand rates or picked up by another plan | Savings Plans only, with an hourly commitment of $100 or less, until seven days after the purchase or the end of that calendar month (UTC), whichever comes first |
| **Staggered expiry** | Purchase commitments in phased blocks so that only a fraction of the portfolio expires in any given quarter | All instruments (SPs, RIs) |

**Resale is a small exit, not a mechanism to size a portfolio against.** An AWS account
can sell at most $50,000 of Reserved Instances and 5,000 RIs over its lifetime, and the
limits cannot be raised. AWS keeps a 12% service fee on the upfront price. Only EC2
Standard RIs with at least a month left, active for 30 days and with the upfront payment
received, qualify; RIs bought with a volume discount cannot be listed; the seller's bank
must have a US address; and buyers are matched to the lowest upfront price first, so
neither the sale nor its price is guaranteed. Sources:
<https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/ri-market-general.html>,
<https://aws.amazon.com/service-terms/> (5.6), read 28 October 2026.

**Third-party guaranteed commitments move the risk by contract, not on the AWS bill.**
Some vendors sell 30-day or one-year "guaranteed" or "insured" commitments. Under one
such vendor's terms, the commitment is bought in the customer's own accounts, often on a
longer term than the one sold, and the vendor promises a resale or a rebate of net losses
from underutilisation, for a fee taken as a share of the savings. AWS still bills a
Reserved Instance for the whole term regardless of use, a Savings Plan cannot be
cancelled, and RI Marketplace resale is capped per account, so the protection is a claim
on the vendor, not a feature of the commitment. Before buying, ask: which account and
which term hold the commitment, how a release is executed and paid, which losses are
excluded (one vendor's terms exclude underutilisation caused by commitments bought
outside its service), and whether the quoted rate is net of the fee. Sources:
<https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/concepts-reserved-instances-application.html>,
<https://docs.aws.amazon.com/savingsplans/latest/userguide/sp-ris.html>, Archera SaaS
Services Terms and Conditions, section 4.1 (<https://www.archera.ai/terms-and-conditions>),
read 19 November 2026.

**A Savings Plan return closes at the end of the month, not after seven days.** AWS
accepts the return of a plan bought in the last seven days *and* in the same calendar
month, and the month ends in UTC. The month boundary often comes first: a plan bought
on the 30th of a 31-day month can be returned only until the end of the next day
(UTC), and a plan bought on the last day of a month only on that day. Compute the
deadline as the earlier of the two dates before answering "how long do we have". The
other conditions: an hourly commitment of $100 or less (a larger plan cannot be
returned at all), a plan in the active state (a payment-pending plan has to activate
first), and a quota of 10 returns per calendar year per management account, or per
account outside an organisation. The return must come from the management account
that was in place at the purchase, and under billing transfer from the account that
bought the plan. All Upfront and Partial Upfront plans cannot be returned under AWS
Brazil or AWS Turkey. It needs the root user or the `savingsplans:returnSavingsPlan`
permission, and cannot be undone; the refund of the upfront payment appears on the
bill within 24 hours. A queued purchase, one set to start at a later date, is not yet
active and can be deleted until it starts. The return corrects a purchase error, not
a sizing decision: the size cap and the yearly quota rule it out as a trial period.
Sources: <https://docs.aws.amazon.com/savingsplans/latest/userguide/return-sp.html>,
<https://docs.aws.amazon.com/savingsplans/latest/userguide/sp-quotas.html>,
<https://docs.aws.amazon.com/savingsplans/latest/userguide/ce-sp-queued-delete.html>,
read 18 November 2026.

Resale, exchange and return are instrument-specific, and a return only covers the
first days. Staggered expiry through phased purchasing is a portfolio management
discipline that works with any instrument and is the most reliable way to maintain
liquidity.

Organisations that buy their full commitment in a single transaction have zero
liquidity until the term expires, once the return window has passed (and from the
start, for a plan above the return's size cap). If workloads shift, they pay for unused commitment
with no recourse. Organisations that build a diversified portfolio with staggered
expiry dates always have a portion of their commitment approaching renewal, creating
a natural rebalancing rhythm.

**Size the first tranche at the keel commitment** - the usage level that has never
left the water across the trailing 12 months. Below the keel, committing needs no
forecast: that spend is already sunk. Every point of coverage above it is a bet on a
forecast, and belongs in the phased blocks below. Re-measure the keel quarterly; it
moves when workloads are decommissioned or migrated, not when traffic fluctuates,
and a falling keel is an early liquidity warning.

**Do not wait for optimisation to finish before buying the keel.** "Optimise first,
commit second" is the right rule for everything above the floor, but applied to the
whole estate it can leave months of on-demand rates on usage that will survive any
optimisation. When rightsizing will take a quarter or more, size the keel against a
conservative estimate of the usage that will remain *after* optimisation, not against
today's run rate, buy it now, and keep the rest uncommitted until the optimisation
lands. The sizing has to be conservative because a commitment bills for its whole term
whatever the usage: AWS Savings Plans and RIs charge the commitment hourly, and Google
states that the CUD monthly fee "applies to your purchased commitments for the entire
duration of the commitment period"
([Google Cloud CUDs](https://docs.cloud.google.com/docs/cuds), read 19 October 2026).
A practitioner case from FinOps X 2026 (StitcherAI, a private-equity carve-in with no
prior FinOps practice) describes this sequence: commit early on the post-optimisation
floor, optimise the rest after.

**Divestiture risk.** If part of the estate could be sold or spun off within the term,
check what happens to each commitment when its account
leaves: see the "Commitments in a separation" table in
`finops-onboarding-workloads.md` ("Divestiture and separation").

**Recommendations differ by account view (AWS, 25 October 2026).** Cost Explorer's
Savings Plans recommendation from the management account analyses the eligible usage of
every account in the Organization with discount sharing on; from a member account it
analyses that account's usage alone, so it reads lower (AWS's example: a 1-year
no-upfront Compute plan recommended at $100 per hour from the management account and
$70 from the member). A member account already covered by a plan shared from elsewhere
can show no recommendation at all, and a plan applies to the purchasing account's own
usage first. Read the management view when commitments are bought centrally, the member
view when business units buy against their own budgets, and never add the two. Source:
[AWS Cloud Financial Management blog, 25 October 2026](https://aws.amazon.com/blogs/aws-cloud-financial-management/understanding-aws-savings-plans-recommendations-management-vs-member-account-views/),
read 9 November 2026.

### Phased purchasing

Avoid buying the full commitment in a single transaction. Purchase in blocks to create
a portfolio of overlapping terms with staggered expiry dates. The cadence and block
size should match your consumption profile - not a fixed rule.

**Why phased purchasing matters:**
- **Reduces lock-in risk:** if architecture changes mid-term, only the current block
  is at risk - not the entire commitment
- **Creates natural re-evaluation points:** each purchase cycle forces a review of
  utilisation, workload stability, and architecture direction
- **Smooths cash flow:** Upfront payments are spread over time instead of concentrated
  in a single month
- **Enables course correction:** if utilisation drops on existing commitments, you
  can pause or reduce the next block instead of over-committing further
- **Captures pricing improvements:** newer instance families and Graviton adoption
  can be reflected in subsequent blocks

<!-- Deliberate mirror: this cadence/block-size table also appears in
finops-azure-commitments.md. Each commitments file is loaded standalone
(one provider per query), so the duplication is intentional - do not
deduplicate into a shared file. -->
**Cadence and block size by consumption profile:**

The purchasing cadence should follow consumption volatility. The more variable the
workload, the shorter the purchase cycle and the smaller each block. The principle:
your commitment refresh rate should be faster than your workload change rate.

| Consumption profile | Examples | Cadence | Block size | Rationale |
|---|---|---|---|---|
| Steady, predictable | Enterprise ERP, internal tools, back-office systems | Quarterly | 20-25% | Workloads barely move quarter to quarter. Larger blocks capture deeper coverage faster. |
| Moderate growth or gradual shifts | SaaS platforms, B2B applications, steady API services | Monthly to bi-monthly | 10-15% | Growth adds new capacity regularly. Smaller blocks incorporate new workloads without over-committing to the old baseline. |
| Seasonal or event-driven | Retail (holiday peaks), media (live events), gaming (launches) | Monthly to weekly | 5-10% | Demand swings mean the baseline shifts frequently. Small blocks commit only to the proven floor; peaks stay on On-Demand/Spot. |
| Highly volatile or early-stage | Startups, experimental workloads, pre-product-market-fit | Weekly or do not commit | 5% or less | If you cannot predict next month, do not lock in for a year. Stay on On-Demand with Spot until patterns stabilise. |

**The cadence can shift over time for the same company.** A retail company might buy
quarterly in Q1-Q3 (steady baseline) and switch to weekly in Q4 (holiday ramp) to
avoid committing to peak capacity that evaporates in January. A SaaS company might
start with monthly cadence during a growth phase and shift to quarterly once the
growth rate stabilises.

**Block size and cadence are inversely related:** higher frequency = smaller blocks.
This keeps the total portfolio size similar but distributes the risk across more,
smaller decisions.

**Purchase Analyzer does not see queued purchases.** AWS's Savings Plans Purchase
Analyzer can size a block from a target coverage percentage, but it replays past usage
and ignores plans already queued. Subtract them from its answer, or rerun it once each
one is active, before buying the next block
([analysis calculations](https://docs.aws.amazon.com/savingsplans/latest/userguide/sp-purchase-analysis-calculations.html),
read 26 December 2026).

**Phased purchasing framework (quarterly example for steady consumption):**

```
Quarter 1: Buy 20-25% of target commitment (the keel commitment - the floor you are certain about)
  → Monitor utilisation for 30 days
  → If utilisation >80%: proceed to next block
  → If utilisation <80%: investigate before buying more

Quarter 2: Buy next 15-20% block
  → Reassess workload stability and architecture plans
  → Adjust instrument mix if workload profile has shifted

Quarter 3: Buy next 15-20% block
  → By now you have 50-65% of target covered
  → Remaining gap is intentional On-Demand buffer

Quarter 4: Evaluate whether to buy more or hold
  → Early blocks from Q1 of previous year start approaching renewal
  → Begin planning the next cycle
```

**Phased purchasing framework (monthly example for moderate growth):**

```
Month 1: Buy 10-12% of target (proven steady-state floor)
  → Monitor utilisation for 2 weeks
Month 2: Buy next 10-12% block
  → Incorporate any new workloads that stabilised last month
Month 3: Buy next 10-12% block
  → Review: are earlier blocks still >80% utilised?
Months 4-8: Continue at 10-12% per month, pausing if utilisation drops
Month 9+: Evaluate - early blocks approaching renewal
  → Shift to maintenance mode: renew justified blocks, drop the rest
```

**Portfolio view - staggered expiry example (1-year terms, quarterly cadence):**

| Block | Purchased | Expires | % of total compute spend | Instrument |
|---|---|---|---|---|
| Block 1 | Jan 2026 | Jan 2027 | 20% | Compute SP (broad baseline) |
| Block 2 | Apr 2026 | Apr 2027 | 20% | EC2 Instance SP (stable m6i workloads) |
| Block 3 | Jul 2026 | Jul 2027 | 15% | EC2 Instance SP (stable r6g workloads) |
| Block 4 | Oct 2026 | Oct 2027 | 15% | Compute SP (new Fargate workloads) |
| On-Demand | - | - | 30% | Buffer for variable / new workloads |

With staggered expiry, no single quarter puts more than about 29% of the commitment
portfolio up for renewal (a 20-point block out of the 70 points committed), inside the
30% test in the diagnostic questions below. This means you are never forced into a
large, rushed repurchase decision.

**3-year term phasing:**
For 3-year commitments (deeper discounts), phasing is even more critical. Buy in
smaller blocks (10-15% each) and stagger across 6-month intervals. The longer the
term, the smaller each block should be - because the risk of architecture change
over 3 years is substantially higher than over 1 year.

**Portfolio management cadence:**
- **At each purchase cycle** (weekly/monthly/quarterly depending on profile): review
  SP/RI utilisation dashboard. Flag any commitment below 80%. Decide whether to buy
  the next block, adjust the instrument mix, or pause.
- **At each expiry:** do not auto-renew. Re-evaluate the workload: has it grown,
  shrunk, migrated to a different service, or been decommissioned? Renew only what
  is still justified.
- **Quarterly (regardless of purchase cadence):** strategic review of commitment
  coverage ratio, instrument mix, and upcoming expiries.
- **Annually:** review the overall commitment strategy against the organisation's
  cloud roadmap. Adjust the target coverage ratio, cadence, and instrument mix.

**Common commitment mistakes:**
- Buying commitments before right-sizing (committing to waste)
- Over-committing: purchasing for peak usage instead of steady-state floor
- Ignoring architecture changes: migrating from EC2 to Fargate mid-term while holding
  EC2 Instance SPs that no longer apply
- Treating Spot savings as guaranteed in financial forecasts (Spot availability fluctuates)
- Purchasing All Upfront without comparing the discount delta to the organisation's
  cost of capital
- Buying 3-year terms for workloads that may be re-architected within 18 months
- Not monitoring utilisation: an SP or RI below 80% utilisation means you are paying
  for unused commitment and should adjust the next purchase

The targets below are OptimNow working thresholds for a Walk-stage estate; adjust
to risk appetite.

**Key metrics:**
- **SP/RI Utilisation:** Target >80%. Below this, the commitment is oversized.
- **SP/RI Coverage:** Target 70% (Walk maturity), 80%+ (Run maturity).
- **Effective Savings Rate (ESR):** savings generated / on-demand equivalent (ODE)
  spend, where ODE is what the covered usage would have cost with no discount
  applied. This is the FinOps Foundation definition. It decomposes as utilisation
  x coverage x discount (90% utilisation x 100% coverage x 50% discount is an ESR
  of 45%), and it can be netted of the cost of achieving the savings (tooling,
  management time). On FOCUS data the Foundation's use case computes it per
  service as (sum of `ContractedCost` minus sum of `EffectiveCost`) / sum of
  `ContractedCost`. The two denominators, ODE from native billing data and
  `ContractedCost` from FOCUS, give different numbers, so a reported ESR names
  the one in use. An earlier version of this line defined ESR as actual savings
  over the theoretical maximum, which is a realisation ratio, not ESR.
  Sources: <https://www.finops.org/?p=16534> (FinOps Foundation playbook
  "How to Calculate Effective Savings Rate", updated 17 March 2026) and
  <https://focus.finops.org/docs/use-cases/v1-4/determine-effective-savings-rate-by-service/>
  (both read 15 October 2026).
- **Break-even period:** should be <9 months for 1-year terms, <15 months for 3-year.
- **Break-even utilisation:** read off the rate card, a commitment at discount d pays
  once the committed resource runs more than (1 - d) of the term's hours. On
  m5.2xlarge, measured on the 2026-10-25 OptimToken catalogue (no upfront), that is
  73% for the 1-year Compute SP, 63% for the 1-year Standard RI, 51% and 43% at 3
  years, so a 60-hour development week (36% of 168 hours) is below every instrument.
  Current values: <https://optimtoken.optimnow.io/guides/savings-plans-vs-reserved-instances> (page) and
  <https://optimtoken.optimnow.io/guides/savings-plans-vs-reserved-instances/figures.json> (data);
  with the cloud-finops MCP, `get_live_figures("savings-plans-vs-reserved-instances")`.
- **Coverage on cyclical usage:** the break-even rule above, applied block by block.
  "Each hour's commitment can only be used within that hour and cannot be carried
  over", and "Any remaining usage is charged at the On-Demand rates" (AWS Savings
  Plans); RIs are "billed for every clock-hour". Derived arithmetic: a marginal block
  pays when usage reaches it in more than (1 - d) of the term's hours, so the
  cost-optimal line is the d-th percentile of hourly usage. Illustrative: usage at its
  weekday level for all 120 weekday hours of 168 (71.4%) makes covering that level pay
  at any d above 28.6% (on the m5.2xlarge figures above, every instrument but the
  1-year Compute SP). The keel is the lowest-risk line, not the cheapest: choose on
  lock-in appetite (see "Phased purchasing"), and size on hourly data, never daily
  averages. Sources: <https://docs.aws.amazon.com/savingsplans/latest/userguide/sp-applying.html>,
  <https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/concepts-reserved-instances-application.html>,
  read 2 November 2026.
- **Commitment waste:** hours where committed capacity had no matching usage.

**Pre-purchase checklist:**
- [ ] Workload has run stably for 90+ days
- [ ] Workload has been right-sized (do not commit to waste)
- [ ] No planned architecture changes during the commitment term
- [ ] All resources are tagged and attributable to an owner
- [ ] Utilisation will sustain through the full term
- [ ] Finance has approved the capital outlay (for Upfront payments)
- [ ] Break-even period is acceptable given the workload risk profile
- [ ] Existing SP/RI utilisation is >80% before purchasing more

**Diagnostic questions:**
- What is your current SP/RI utilisation rate? If below 80%, do not buy more - fix
  the mismatch first.
- What percentage of EC2 spend is On-Demand vs committed vs Spot? The goal is to
  minimise On-Demand for steady-state workloads.
- Are any Compute Savings Plans covering workloads that could be on cheaper EC2
  Instance Savings Plans instead? (leaving ~6% on the table)
- Do you have Convertible RIs? If so, are you actively exchanging them as workloads
  shift, or should they be allowed to expire and replaced with EC2 Instance SPs?
- Are engineering teams launching new instance families (Graviton, AMD) that might
  invalidate existing EC2 Instance SP commitments?
- Is Karpenter or Cluster Autoscaler shifting EKS node types dynamically? If yes,
  Compute SPs are safer than Instance SPs for the underlying EC2.
- Are there workloads on Fargate or Lambda that appear small individually but add
  up to significant monthly spend when aggregated?
- Are you buying commitments in phased blocks (10-25%) with staggered expiry dates,
  or purchasing the full amount in a single transaction? Single-purchase strategies
  concentrate renewal risk and reduce flexibility.
- What percentage of your commitment portfolio expires in any single quarter? If
  more than 30%, the portfolio is insufficiently diversified.

### Private Pricing (EDP) and the commitment instruments

Negotiating an AWS Private Pricing agreement (EDP, PPA) is covered in
`finops-cloud-contracts.md`. Three interactions matter for the instruments in this file:

- On current paper Private Pricing applies after Savings Plans and Reserved Instances,
  to the already-discounted amount (practitioner consensus: AWS does not publish the
  order); older paper differed, and the addendum's scope clause decides.
- Reserved Instances bought under a discount programme cannot be resold on the RI
  Marketplace without AWS's prior approval (Service Terms 5.6.1), so staggered expiry
  is the liquidity route for private pricing customers (see
  "Commitment portfolio liquidity").
- The commitment is measured net of discounts by default, so every discount, the
  private discount included, lowers the spend that retires it.

---

> *Cloud FinOps Skill by [OptimNow](https://optimnow.io) - licensed under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).*
