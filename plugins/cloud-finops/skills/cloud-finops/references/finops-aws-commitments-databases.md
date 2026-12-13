---
name: finops-aws-commitments-databases
fcp_domain: "Optimize Usage & Cost"
fcp_capability: "Rate Optimization"
fcp_capabilities_secondary: ["Usage Optimization", "Architecting & Workload Placement"]
fcp_phases: ["Optimize", "Operate"]
fcp_personas_primary: ["FinOps Practitioner", "Engineering"]
fcp_personas_collaborating: ["Finance", "Procurement"]
fcp_maturity_entry: "Walk"
business_coverage: ["aws:commitments:deep"]
questions:
  - q: "Reserved Instances for RDS, Aurora or DynamoDB: which commitment fits which database?"
    section: "Database commitment discount decision tree"
  - q: "Should we commit to our databases the way we commit to EC2?"
    section: "Database commitment discount decision tree"
  - "Does a Compute Savings Plan cover RDS, Aurora or DynamoDB?"
  - "Is a database cheaper on EC2 than on RDS once the discounts are counted?"
  - "Quel engagement prendre sur nos bases de données AWS : instances réservées ou Database Savings Plan ?"
---

# AWS Commitment Discounts: databases

> AWS commitments for managed databases: which instrument each service takes (Reserved
> Instances, reserved capacity, the Database Savings Plan), the decision tree from a
> stable workload to the instrument and term, self-managed on EC2 against RDS and
> Aurora, the layering order, and capacity reservations for Aurora and RDS, which hold
> capacity without discounting it. Compute instruments, portfolio liquidity and phased
> purchasing are in `finops-aws-commitments.md`; the RDS cost management strategy and the
> database inefficiency patterns are in `finops-aws-patterns-databases.md`.

---

## Database commitment discount decision tree

AWS now offers a **Database Savings Plan** alongside service-specific Reserved
Instances for managed databases: a 1-year, no-upfront commitment of up to 35% off
across Aurora, RDS, DynamoDB, ElastiCache, DocumentDB, Timestream, Neptune, Keyspaces,
DMS and OpenSearch. It covers Generation 7 and newer instances only, Valkey only on
ElastiCache and InfluxDB only on Timestream, plus the serverless offerings (Aurora
Serverless, Aurora PostgreSQL Limitless, ElastiCache Serverless for Valkey, DocumentDB
Serverless, Neptune Serverless, OpenSearch Serverless) and DynamoDB and Keyspaces
throughput. MemoryDB is not on the list. The 35% is a ceiling, and the depth varies by
usage type: DynamoDB gets up to 18% on on-demand throughput and up to 12% on provisioned
throughput (DynamoDB pricing page), ElastiCache for Valkey 20% on nodes and 30% on
Serverless (AWS ElastiCache re:Invent 2025 recap). For the same workload the plan does
not combine with RDS Reserved Instances or DynamoDB reserved capacity: one workload takes
one instrument. Compute Savings Plans still do not cover managed databases. Choosing the
wrong instrument - or committing too early - is a common database FinOps mistake.

Sources (read 9 November 2026):
https://docs.aws.amazon.com/savingsplans/latest/userguide/plan-types.html,
https://aws.amazon.com/savingsplans/faqs/ (eligible instances and usage types),
https://aws.amazon.com/savingsplans/database-pricing/ (per-usage rates; no combination
with RIs or reserved capacity on one workload), https://aws.amazon.com/dynamodb/pricing/
and https://aws.amazon.com/blogs/database/amazon-elasticache-reinvent-2025-recap/

**Instrument availability by service:**

| Service | Reserved Instances | Database Savings Plan | Compute Savings Plans | Notes |
|---|---|---|---|---|
| RDS (MySQL, PostgreSQL, MariaDB) | Yes - size-flexible within family | Yes - Generation 7 and newer instances | No | RI size flexibility means right-sizing does not invalidate the commitment. Database SP adds spend-based flexibility across engines. |
| RDS (Oracle, SQL Server) | Yes - locked to instance type | Yes - Generation 7 and newer; on SQL Server the plan discounts the instance price only, licence charges stay On-Demand | No | No size flexibility for commercial engines; must match instance exactly |
| Aurora (MySQL, PostgreSQL) | Yes - size-flexible within family | Yes - Generation 7 and newer provisioned, Serverless, PostgreSQL Limitless | No | Same RI pool as RDS open-source engines |
| DynamoDB | Yes - Reserved Capacity | Yes - up to 18% on on-demand throughput, up to 12% on provisioned throughput | No | Reserved capacity (provisioned, single-Region, Standard table class) goes deeper; a table takes one instrument or the other |
| ElastiCache (Redis, Memcached) | Yes - node-type specific | Valkey only - 20% on nodes, 30% on Serverless; Redis OSS and Memcached not covered | No | Locked to node type, no size flexibility |
| MemoryDB | Yes - node-type specific | No - not on the eligible list | No | Same mechanics as ElastiCache RIs |
| Neptune | Yes - instance-type specific | Yes - Generation 7 and newer instances, Serverless, Analytics | No | Low discount depth compared to RDS RIs |
| OpenSearch | Yes - instance-type specific | Yes - Generation 7 and newer instances, OpenSearch Serverless | No | Also covers legacy Elasticsearch domains |
| Redshift | Yes - node-type specific (All Upfront / Partial Upfront / No Upfront for 1yr) | No | No | Redshift Serverless has its own Serverless Reservations: a committed RPU level for 1 or 3 years (up to 24% and 45% off), managed at payer-account level and shareable across accounts, with usage above the committed level at on-demand rates ([Redshift pricing](https://aws.amazon.com/redshift/pricing/), read 22 October 2026). As of July 2026, 1-year Redshift RIs support All Upfront and Partial Upfront payment options alongside No Upfront. |
| DocumentDB | Yes - instance-type specific | Yes - Generation 7 and newer instances, DocumentDB Serverless | No | Same RI mechanics as RDS commercial engines |

The plan also covers Keyspaces (on-demand and provisioned throughput), Timestream
(InfluxDB instances) and DMS (instances and Serverless), which the table does not list.

**Verify Database Savings Plan eligibility per engine and instance class** at the
sources above before sizing - the Database SP scope is narrower than "all managed
databases" (older instance generations, Redis OSS and MemoryDB fall outside it) and
the eligible list evolves.

**Key insight:** Compute Savings Plans do NOT cover any managed database service.
Compute SPs apply to EC2, Fargate, and Lambda. SageMaker AI uses its own Savings Plan.
Managed databases use either RIs (per service) or the Database Savings Plan (where
eligible). If a database runs on EC2 (self-managed), Compute Savings Plans apply to
the EC2 instance - but the database layer itself has no Compute SP coverage.

**Decision tree:**

```
Is the database workload stable and predictable (90+ days of consistent usage)?
├── NO → Stay on On-Demand. Re-evaluate quarterly.
│         For DynamoDB: use On-Demand capacity mode.
│         For Redshift: evaluate Serverless for variable workloads.
│
└── YES → Has the workload been right-sized? (steps 1-8 of the RDS framework in finops-aws-patterns-databases.md)
    ├── NO → Right-size first, commit second. Do not lock in waste.
    │         (A keel sized to the post-rightsizing floor can be bought now:
    │         see finops-aws-commitments.md, keel commitment.)
    │
    └── YES → What database service?
        │
        ├── RDS or Aurora (open-source engine: MySQL, PostgreSQL, MariaDB)
        │   → RDS Reserved Instances with size flexibility
        │     - Start with 1-year No Upfront (~34% discount, lowest commitment risk)
        │     - Upgrade to 1-year Partial Upfront (~37%) once confident
        │     - Consider 3-year Partial Upfront (~57%) only for workloads
        │       with 3+ year horizon AND no planned migration
        │     - Size flexibility means you can right-size within the
        │       instance family without losing the RI benefit
        │
        ├── RDS (commercial engine: Oracle, SQL Server)
        │   → RDS Reserved Instances (instance-type locked)
        │     - No size flexibility - must match exact instance type
        │     - Higher risk: right-size thoroughly before committing
        │     - Evaluate BYOL vs License Included cost difference
        │     - Consider migration to open-source engine to gain
        │       size flexibility and reduce licensing costs
        │
        ├── DynamoDB
        │   → First: switch from On-Demand to Provisioned + Auto Scaling
        │     if usage is predictable (indicative saving of 50-80%)
        │   → Then: Reserved Capacity for baseline read/write units
        │     - 1-year or 3-year terms available
        │     - Only commit the steady-state baseline; let Auto Scaling
        │       handle peaks above the reserved floor
        │
        ├── ElastiCache / MemoryDB
        │   → Reserved Nodes (node-type specific)
        │     - No size flexibility - must match exact node type
        │     - For MemoryDB: migrate to Valkey engine first (lower
        │       base cost), then evaluate RI on the new node type
        │
        ├── Redshift
        │   → Reserved Nodes for stable provisioned clusters
        │     - All three payment options (No Upfront, Partial Upfront,
        │       All Upfront) have long been available on RA3 and earlier
        │       node types. The June 2026 change added Partial and All
        │       Upfront to **RG instance** reservations specifically - it
        │       is not a general expansion of 1-year Redshift RI terms.
        │       All Upfront yields the deepest discount (~42% on 1-year),
        │       Partial ~41%, No Upfront ~20%.
        │       Source: https://aws.amazon.com/about-aws/whats-new/2026/06/amazon-redshift-ri-upfront-pricing-rg-instances/
        │   → For variable workloads: Redshift Serverless (pay per
        │     RPU-hour) may be cheaper than committed idle capacity. Once
        │     its base RPU usage is steady, a Serverless Reservation
        │     (1 or 3 years, payer level) covers that floor; usage above
        │     it stays on-demand
        │
        └── Neptune / OpenSearch / DocumentDB
            → Reserved Instances (instance-type specific)
              - Evaluate usage carefully; these services often have
                bursty patterns that make commitment risky
              - Start with 1-year No Upfront if committing
```

**Self-managed databases on EC2 vs managed (RDS/Aurora):**

Running databases on EC2 instead of RDS trades management overhead for pricing
flexibility. The decision is rarely purely financial.

| Factor | Self-managed on EC2 | RDS / Aurora |
|---|---|---|
| Instance cost | EC2 On-Demand (cheaper base) | 40-70% premium over equivalent EC2 |
| Commitment options | Compute Savings Plans + EC2 RIs | RDS RIs + Database Savings Plan (eligible engines) |
| Maximum discount | Up to 72% (Standard RI) + EDP | Up to 57% (3yr Partial Upfront RI) + EDP |
| Operational cost | DBA time, patching, backups, HA setup | Managed by AWS |
| BYOL | Full control over licensing | Limited BYOL options (Oracle, SQL Server) |
| Flexibility | Any database engine, any version | AWS-supported engines and versions only |

**When self-managed makes financial sense:**
- Large-scale deployments where the 40-70% RDS premium exceeds the cost of a DBA team
- Commercial engines (Oracle, SQL Server) where BYOL on EC2 is significantly cheaper
  than RDS License Included pricing
- Workloads requiring database versions or configurations not supported by RDS
- Organisations with existing DBA capacity and mature operational practices

**When managed (RDS/Aurora) wins:**
- Teams without dedicated DBA capacity
- Workloads where high availability, automated backups, and patching are critical
- Aurora Serverless v2 for highly variable workloads (no EC2 equivalent)
- When the total cost of ownership (including operational burden) favours managed

**Layering strategy for database commitments:**

1. **EDP as base** - if eligible, the portfolio-wide EDP discount applies to both
   EC2 and RDS. On current paper it is computed after RIs and Savings Plans, on the
   already-discounted amount, so it lowers committed and On-Demand spend alike; AWS
   does not publish the order, and the addendum's scope clause decides (see
   `finops-cloud-contracts.md`)
2. **Right-size and optimise** - complete the 9-step RDS framework (`finops-aws-patterns-databases.md`) before committing
3. **Database Savings Plan for serverless** - if using Aurora Serverless v2, DynamoDB
   On-Demand, or Neptune Serverless, Database SP provides up to 35% discount (up to
   18% on DynamoDB on-demand throughput) with spend-based flexibility
4. **Reserve the steady-state floor** - commit RIs for provisioned baseline that will
   not change during the term. Leave headroom for scaling
5. **On-Demand for the variable layer** - peaks, new workloads, and workloads under
   evaluation stay on On-Demand until they stabilise
6. **Review quarterly** - commitment coverage should increase as workloads mature,
   not as a one-time purchasing event

**Diagnostic questions:**
- What percentage of your database spend is covered by Reserved Instances today?
- Are any RDS RIs sitting below 80% utilisation? (indicates over-commitment or
  workload changes)
- Do you have commercial-engine RDS instances that could migrate to open-source
  (which gives size flexibility and reduces licence costs)?
- Are DynamoDB tables on On-Demand mode despite having predictable, steady throughput?
- Is anyone running self-managed databases on EC2 without Compute Savings Plans
  covering those instances?
- Have you evaluated Aurora Serverless v2 for workloads with unpredictable traffic
  before committing to provisioned Aurora RIs?

**Capacity Reservations hold capacity; they do not discount it (since 21 October
2026).** Aurora and RDS DB instances can reserve capacity per Availability Zone, as EC2
can. A reservation bills at the On-Demand rate while active, whether or not a DB
instance runs in it, and capacity with no instance shows as unused reservation on the
bill. Reserved DB Instances and Database Savings Plans discount a DB instance that runs
in the reservation; the documentation does not extend them to unused reserved capacity,
so do not assume the EC2 behaviour, where a regional RI also covers an unused ODCR.
Three mechanics shape the review:

- Immediate reservations carry no commitment and can be cancelled at any time.
  Reservations scheduled 5 to 120 days ahead carry a 14-day minimum (12 weeks for the X
  family) and cannot be cancelled once scheduled.
- Reservations are targeted and stay in one account: a DB instance draws from one only
  when it names it, and capacity is not shared across accounts. An instance launched
  without the reservation's identifier runs beside it, and both bill.
- Multi-AZ RDS needs capacity in at least two Availability Zones; on Aurora the
  reservation is per DB instance, not per cluster. Aurora Serverless v2 and RDS Custom
  are out of scope.

List active reservations in the commitment review next to RIs and Savings Plans, and
give unused reserved capacity an owner. Sources:
https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/capacity-reservations.getting-started.html,
https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/capacity-reservations.pricing-billing.html

---

> *Cloud FinOps Skill by [OptimNow](https://optimnow.io) - licensed under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).*
