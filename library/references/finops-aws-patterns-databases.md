---
name: finops-aws-patterns-databases
fcp_domain: "Optimize Usage & Cost"
fcp_capability: "Usage Optimization"
fcp_capabilities_secondary: ["Rate Optimization", "Architecting & Workload Placement", "Anomaly Management"]
fcp_phases: ["Optimize", "Operate"]
fcp_personas_primary: ["FinOps Practitioner", "Engineering"]
fcp_personas_collaborating: ["SRE", "Platform Engineering"]
fcp_maturity_entry: "Crawl"
business_coverage: ["aws:waste:deep", "aws:data:partial"]
questions:
  - q: "How do we bring our RDS bill down without touching the schema?"
    section: "RDS cost management strategy"
  - q: "Which database inefficiencies are the most common on AWS, and what do we check?"
    section: "Databases Optimization Patterns"
  - q: "What does a DynamoDB bulk load from S3 cost, and does it use the table's write capacity?"
    section: "DynamoDB bulk put items"
  - q: "Why did our DynamoDB write cost double when the items grew by a few bytes?"
    section: "DynamoDB bills item size in steps"
  - "Comment réduire la facture RDS et Aurora sans toucher au schéma, et que vérifier sur DynamoDB ?"
---

# AWS Optimization Patterns: Databases

> The AWS pattern catalogue for RDS, Aurora, DynamoDB, ElastiCache, MemoryDB,
> OpenSearch and DMS, with the RDS cost management strategy and two DynamoDB billing
> rules: the signal to look for and the remediation for each. A lookup surface,
> retrieved when hunting a specific pattern. For named patterns with runnable detection
> queries, prefer `playbooks/`. The other families are listed in `finops-aws-patterns.md`;
> billing mechanics are in `finops-aws-billing.md`, commitments in
> `finops-aws-commitments.md`, database commitments in `finops-aws-commitments-databases.md`.

> Source: the [Cloud Efficiency Hub](https://www.pointfive.co/efficiency-hub),
> an open, practitioner-governed library powered by PointFive, credited here as
> the Hub asks of anyone who reuses its content.

---

## RDS cost management strategy

Amazon RDS is a fully managed database service but its pricing model is complex enough
to generate unexpected cost surges. RDS instances are a subset of EC2 instance types
but carry a premium over equivalent EC2 instances, in the 40-70% range (indicative,
not a benchmark; verify against current pricing for the engine and size).
Understanding the cost structure and applying a structured optimisation approach
prevents RDS from becoming an outsized line item.

**Why RDS costs surge:**
- On-Demand instances combined with auto-scaling can rapidly inflate costs when
  demand spikes are not scaled back down
- Instance family mismatches mean you pay for resources you do not use
- Provisioned IOPS (io1/io2) storage is expensive and often deployed when gp3 would
  suffice
- Non-production environments (dev, test, QA) inherit production-grade configurations
  (Multi-AZ, oversized instances) without justification

**RDS optimisation framework (OptimNow engagement template, not an AWS document):**

The optimisation sequence matters. Follow this order:

1. **Visibility first** - tag all RDS instances, databases, snapshots, and parameter
   groups. Start with engineering tags (service, environment, owner) for immediate
   waste detection, then add finance tags (cost centre, business unit) for allocation.
   Set up a Cost and Usage Report filtered for RDS to enable Athena-based analysis

2. **Eliminate waste** - identify and remove idle databases (no connections for 7+
   days), orphaned snapshots, and stopped instances or Aurora clusters approaching the
   7-day auto-restart limit. Use Trusted Advisor or third-party tools to surface idle
   resources. Require application owner approval before deletion. Take a final snapshot
   before deleting any instance

3. **Implement scheduling** - stop non-production RDS instances outside business
   hours using AWS Instance Scheduler or Systems Manager. This alone can save 60-70%
   on dev/test database costs. Note: an RDS instance that has a read replica, or is
   one, cannot be stopped, nor can an RDS for SQL Server instance in a Multi-AZ
   deployment; other Multi-AZ instances can
   ([stopping an RDS DB instance](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_StopInstance.html),
   read 4 December 2026). Aurora stops by cluster, readers included (see "No Lifecycle
   Management For Temporarily Stopped Rds Instances" below)

4. **Right-size instances** - monitor CPUUtilization, FreeableMemory, and ReadIOPS
   in CloudWatch over a 4-week window. If memory consumption is high but CPU stays
   below 40%, transition from general-purpose (m-family) to memory-optimised
   (r-family) instances. Also evaluate Graviton-based instances (e.g. db.r6g, db.r7g)
   which offer up to 35% better performance and up to 52% better cost-effectiveness
   for open-source database engines. Graviton5 `db.r9g` instances are available since
   12 November 2026 for Aurora (PostgreSQL, MySQL) and RDS for PostgreSQL, MySQL and
   MariaDB, in four Regions at launch (N. Virginia, Ohio, Oregon, Frankfurt); AWS
   states up to 22% better price-performance than Graviton4 at On-Demand rates, a
   claim to benchmark on the workload. A Reserved Instance is size-flexible inside
   its family only, so an `r8g` RI does not follow the instance to `r9g`: plan the
   move at RI expiry, and check that the Database Savings Plan lists `r9g` before
   counting on it (`finops-aws-commitments-databases.md`)
   ([AWS What's New](https://aws.amazon.com/about-aws/whats-new/2026/11/amazon-aurora-rds-postgresql-mysql-mariadb-r9g-instances/),
   read 14 November 2026)

5. **Right-size storage** - before committing to Provisioned IOPS (io1/io2), test
   General Purpose gp3. For the majority of workloads, gp3 delivers satisfactory
   latency and throughput at a significantly lower cost. Only workloads with strict
   low-latency, high-throughput SLA requirements justify the io1/io2 premium. Review
   provisioned storage volumes - instances with 2TB provisioned but only 150GB used
   represent direct waste

6. **Review Multi-AZ deployments** - Multi-AZ doubles the cost of database instances
   and storage. Challenge the need by asking: what are the actual RTO and RPO
   requirements? Multi-AZ is essential for production; it is rarely justified for dev,
   test, or QA environments

7. **Improve database performance** - better performance can reduce the required
   instance size:
   - Implement caching with ElastiCache (Redis) to reduce direct database reads
   - Use read replicas to offload heavy read workloads and reduce primary instance
     strain
   - Review indexing and query patterns for I/O efficiency
   - For Aurora, evaluate Aurora Auto Scaling for read replicas to handle unpredictable
     workloads

8. **Review backup and snapshot costs** - manual snapshots persist indefinitely and
   continue incurring charges even after the source database is deleted. Review and
   remove outdated snapshots periodically. Consider relying more on automated backups,
   which self-manage retention. Also review backup retention settings - excessive
   retention on automated backups accumulates cost quickly

9. **Apply Reserved Instances** - commit only after completing steps 1-8 (do not
   commit to waste). Avoid "RDS Paralysis" - waiting for perfect right-sizing before
   purchasing RIs. Open-source database engines (MySQL, MariaDB, PostgreSQL) and
   Aurora support RI size flexibility within an instance family, so the initial RI
   investment remains valid as you continue right-sizing. Start with current
   recommendations and expand coverage as right-sizing progresses

**RDS RI payback guidelines (indicative, verify current pricing):**
- 1-year No Upfront: ~34% discount, no capital outlay
- 1-year Partial Upfront: ~37% discount, payback ~6.5 months
- 3-year Partial Upfront: ~57% discount, payback ~10 months
- For most organisations, 1-year No Upfront is the lowest-risk starting point

**Aurora-specific considerations:**
- Aurora clusters default to Standard I/O configuration, which charges separately for
  I/O operations. For read/write-intensive workloads, evaluate Aurora I/O-Optimized
  which eliminates I/O charges at a higher storage rate
- Aurora clusters running MySQL 5.7 or PostgreSQL 11 that have not been upgraded
  will incur Extended Support surcharges automatically; the opt-out at creation
  (`EngineLifecycleSupport`) is in `finops-aws-billing.md`, "Extended Support version
  audits"
- Aurora Auto Scaling manages read replica count dynamically - use it to avoid
  over-provisioning read capacity

**Stakeholder alignment for RDS optimisation:**
Effective implementation requires collaboration across roles:
- FinOps practitioners bridge business, IT, and finance; drive evidence-based decisions
- Engineering executes right-sizing, scheduling, and architecture changes
- Finance provides budget constraints and forecasting; helps build the cost-per-unit
  model
- Product/business teams confirm which databases support which products and approve
  changes
- Procurement manages Reserved Instance purchasing strategy

Which commitment covers which database (Reserved Instances, reserved capacity, the
Database Savings Plan), the decision tree and the layering order are in
`finops-aws-commitments-databases.md`.

---

## DynamoDB bulk put items - a load billed outside table capacity

Since 5 November 2026 DynamoDB can load files already in S3 into an **existing** table
as a managed, asynchronous operation (bulk put items). It has its own meter, so it
changes how a backfill, a daily refresh or a migration should be costed:

- **It does not consume the table's read or write capacity.** The load is billed per GB
  written to the table and to each secondary index, at a rate that depends on the
  performance tier and the table class. A provisioned table no longer needs its write
  capacity raised for the load, and an on-demand table no longer pays write request
  units for it: compare the bulk put cost with the write units the same load would
  have consumed before choosing.
- **Two tiers.** Standard is the default and is priced for background loads with
  flexible timing; Accelerated finishes the same operation faster at a higher rate.
  Accelerated is a choice per operation, so a pipeline that sets it by default pays the
  premium on loads nobody is waiting for.
- **Small items and indexes multiply the bill.** Each item is billed with a 1 KB
  minimum (larger items at their exact size), and each secondary index write is billed
  separately with its own 1 KB minimum. A table of 200-byte items with three indexes
  is billed on about 4 KB per item, not 200 bytes.
- **Rejected writes can still bill.** Items that fail a condition check are billed;
  items that fail validation before a write is attempted are not. An insert-only
  refresh that re-sends the whole dataset pays for every item it declines to overwrite.
- **A bucket in another Region adds cross-Region data transfer**, and the S3 storage
  and requests are charged separately.

It is not the older import from S3, which creates a new table and is priced on the
uncompressed size of the source files. Sources:
[AWS What's New, 5 November 2026](https://aws.amazon.com/about-aws/whats-new/2026/11/amazon-dynamodb-now-supports-bulk-put-items/)
and the [DynamoDB on-demand pricing page](https://aws.amazon.com/dynamodb/pricing/on-demand/)
(both read 15 November 2026); rates are on the pricing page.

## DynamoDB bills item size in steps, not bytes

A write is rounded up to the next 1 KB and a read to the next 4 KB (half for an
eventually consistent read); transactional reads and writes cost twice the units. Item
size counts attribute names as well as values. UpdateItem is charged on the larger of
the item before and after the update, whatever attributes it changed, and each global
secondary index the write affects is charged its own write units on the size of its
entry, two when an index key changes. An item that grows from 1,020 to 1,030 bytes
therefore doubles its write cost, and a put on a table with three affected indexes
consumes up to four times the table's own write units. Before buying capacity or
reserved capacity, compare the average item size with the 1 KB boundary: short
attribute names, compact formats, and KEYS_ONLY or INCLUDE projections are design
changes that lower every future write. Sources: DynamoDB developer guide,
[read and write operations](https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/read-write-operations.html),
[item sizes and formats](https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/CapacityUnitCalculations.html)
and [global secondary indexes](https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/GSI.html)
(read 8 December 2026).

---

## Databases Optimization Patterns (33)

**Inefficient Use Of On Demand Capacity In Dynamodb**
Service: AWS DynamoDB | Type: Inefficient Configuration

While On-Demand mode is well-suited for unpredictable or bursty workloads, it is often cost-inefficient for applications with consistent throughput. In these cases, shifting to Provisioned mode with Auto Scaling allows teams to set a baseline level of capacity and scale incrementally as needed - often yielding substantial cost savings without compromising performance.

- Identify DynamoDB tables configured to use On-Demand capacity mode
- Review historical read/write activity for patterns of consistent or gradually increasing traffic
- Evaluate whether the workload exhibits steady throughput, such as regular API usage, background jobs, or scheduled data processing
- Apply the break-even test before switching. A fully used provisioned unit costs about 0.29 of the same throughput on demand (ratio of the published per-unit rates, US East (N. Virginia), Standard table class, read 10 December 2026; check the Region). Provisioned is cheaper only while average consumed capacity stays above about 29% of provisioned capacity; at the 70% auto-scaling target AWS recommends, a steady table pays about 41% of its on-demand bill, while a table busy for a short time each day stays cheaper on demand. A Database Savings Plan discounts on-demand throughput more (up to 18%) than provisioned (up to 12%), which raises the threshold to about 31%. A table can move from provisioned to on-demand up to four times in a rolling 24 hours, and back at any time. AWS now recommends on-demand in most scenarios: provisioned is the exception this test justifies. Sources: [provisioned pricing](https://aws.amazon.com/dynamodb/pricing/provisioned/), [on-demand pricing](https://aws.amazon.com/dynamodb/pricing/on-demand/), [provisioned capacity mode](https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/provisioned-capacity-mode.html)

**Outdated Elasticsearch Version Triggering Extended Support Charges**
Service: AWS ElasticSearch | Type: Inefficient Configuration

Many legacy workloads still run on older Elasticsearch versions - particularly 5.x, 6.x, or 7.x - due to inertia, compatibility constraints, or lack of ownership. Once these versions exceed their standard support window, AWS begins charging an hourly Extended Support fee for each domain.

- Upgrade to a supported version of OpenSearch
- Be aware that upgrading from Elasticsearch 7.x may require reindexing or application compatibility changes
- Where possible, consolidate or delete unused domains to eliminate unnecessary charges

**Outdated OpenSearch Or Elasticsearch Domain Incurring Extended Support Charges**
Service: AWS OpenSearch | Type: Outdated Resource

When an OpenSearch or Elasticsearch domain remains on a version past its standard support window, AWS applies an Extended Support surcharge to continue supplying security patches. This is a direct, quantifiable cost-forecasting item analogous to the EKS Extended Support pattern, and the surcharge rate is scheduled to increase materially. As of August 2026, AWS is extending Extended Support patch coverage for legacy Elasticsearch (1.5-7.8) and OpenSearch (1.0-1.2, 2.3-2.9) versions by 12 months to November 2027 - but from November 2026 the Extended Support surcharge rises to equal 100% of instance pricing (an effective 2x compute cost) for domains still on those old versions. AWS has also published Standard/Extended Support timelines for additional versions (ES 6.8/7.9/7.10, OpenSearch 1.3, 2.11-2.19), with support windows ranging 1-3 years. AWS revises these windows periodically, so verify current support dates before budgeting.

- Identify OpenSearch/Elasticsearch domains running versions past their standard support window (legacy ES 1.5-7.8, OpenSearch 1.0-1.2 and 2.3-2.9)
- Prioritise upgrades ahead of the November 2026 surcharge doubling to 100% of instance price, and note the November 2027 cutoff for continued Extended Support coverage
- Test upgrade compatibility in lower environments before applying in production, and decommission unused domains to eliminate unnecessary charges

**Outdated Opensearch Version Triggering Extended Support Charges**
Service: AWS OpenSearch | Type: Inefficient Configuration

Domains running outdated OpenSearch versions - particularly OpenSearch 1.x - begin to incur AWS Extended Support charges once they fall outside of the standard support period. These charges are persistent and apply even if the domain is inactive or lightly used.

- Upgrade OpenSearch domains to a supported version
- Test upgrade compatibility in lower environments before applying in production
- Decommission inactive domains to eliminate unnecessary support and compute charges

**Outdated ElastiCache Redis OSS Version Incurring Extended Support Charges**
Service: Amazon ElastiCache | Type: Inefficient Configuration

ElastiCache for Redis OSS 4 and 5 left standard support on 31 January 2026. Caches still on them were enrolled in paid Extended Support automatically, with charges from 1 February 2026; Redis OSS 6 follows on 1 February 2027. The charge is a percentage of the on-demand node price (80% in year 1 in AWS's own example), and reserved nodes do not discount it, so a fully reserved cache fleet still pays it at on-demand terms. There is no opt-out at creation as RDS has: the charge stops only when the cache is upgraded to a version in standard support or deleted, and a cache created or restored on an old version after the cut-off is enrolled too. Extended Support ends on 31 January 2029 for versions 4 and 5, when remaining caches are upgraded to Valkey automatically.

- Inventory caches by engine version and upgrade to Valkey or a supported Redis OSS version before the next cut-off
- Check snapshot-restore paths and templates that pin an old engine version
- Read the current schedule and the later-year premiums on the ElastiCache pricing page before budgeting

Sources: https://docs.aws.amazon.com/AmazonElastiCache/latest/dg/extended-support.html, https://docs.aws.amazon.com/AmazonElastiCache/latest/dg/extended-support-charges.html

**Suboptimal Engine Selection In Memorydb**
Service: AWS MemoryDB | Type: Inefficient Configuration

MemoryDB now supports Valkey, a drop-in replacement for Redis OSS offering significant cost and performance advantages. However, many deployments still default to Redis OSS, incurring higher hourly costs and unnecessary data write charges.

- Migrate eligible MemoryDB clusters to use the Valkey engine
- Validate API compatibility and performance requirements prior to migration
- Use zero-downtime upgrade capabilities where possible for a transition without downtime

**Suboptimal Rds Instance Storage Type**
Service: AWS RDS | Type: Inefficient Configuration

This inefficiency occurs when an RDS instance uses a high-cost storage type such as io1 or io2 but does not require the performance benefits it provides. In many cases, provisioned IOPS are set at or below the free baseline included with gp3 (3,000 IOPS and 125 MB/s).

- Identify RDS instances using high-cost storage types (e.g., io1, io2)
- Review IOPS and throughput metrics to assess whether provisioned performance is being fully utilised
- Evaluate whether current workloads would meet SLAs with a general-purpose alternative like gp3

**Suboptimal Storage Type For Dynamodb Table**
Service: AWS DynamoDB | Type: Inefficient Configuration

This inefficiency occurs when a table remains in the default Standard storage class despite having minimal or infrequent access. In these cases, switching to Standard-IA can significantly reduce monthly storage costs, especially for archival tables, compliance data, or legacy systems that are still retained but rarely queried.

- Identify tables currently set to the Standard storage class
- Review read access patterns over the past 30+ days to confirm low usage
- Determine whether the table is used for active workloads or primarily exists for reference, compliance, or long-term retention
- Standard-IA lowers storage cost and raises read and write cost; AWS states it reduces total table cost when storage exceeds 50% of the table's throughput cost under Standard. The class applies to the table and all its secondary indexes, and a table accepts no more than two class updates in a trailing 30-day period, so automation that moves tables both ways needs a holding period, not a daily toggle. Source: <https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/WorkingWithTables.tableclasses.html>

**Suboptimal Storage Configuration For Aurora Cluster**
Service: AWS Aurora | Type: Misconfiguration

Many Aurora clusters default to using the Standard configuration, which charges separately for I/O operations. For workloads with frequent read and write activity, this can lead to unnecessarily high costs.

- Identify Aurora clusters currently using the Standard storage configuration
- Review historical cost breakdowns to evaluate the portion of spend attributed to I/O charges
- Determine whether the workload exhibits high read/write activity or transactional behaviour

**Unnecessary Multi Az Configuration For Non Production Rds Instances**
Service: AWS RDS | Type: Misconfigured Redundancy

RDS Multi-AZ deployments are designed for production-grade fault tolerance. In non-production environments, this configuration doubles the cost of database instances and storage with little added value.

**Unnecessary Multi Az Deployment For Elasticache In Non Production Environments**
Service: AWS ElastiCache | Type: Misconfigured Redundancy

In non-production environments, enabling Multi-AZ Redis clusters introduces redundant replicas that may not deliver meaningful business value. These replicas are often kept in sync across Availability Zones, incurring both compute and inter-AZ data transfer costs.

- Reconfigure ElastiCache Redis clusters in non-production environments to use single-node, single-AZ deployments
- If persistence is not needed, consider using Memcached instead of Redis to further reduce costs
- Tag clusters appropriately to distinguish between environments and enforce automated guardrails

**Unnecessary Multi Az Deployment For Opensearch In Non Production Environments**
Service: AWS OpenSearch | Type: Misconfigured Redundancy

Non-production OpenSearch domains often inherit Multi-AZ configurations from production setups without clear justification. This leads to redundant replica shards across AZs, inflating both compute and storage costs.

- Reconfigure OpenSearch domains in non-production environments to use single-AZ deployments
- Reduce the number of replica shards where appropriate
- Implement automated tagging or policy enforcement to prevent accidental Multi-AZ usage in non-prod

**Outdated Rds Cluster Incurring Extended Support Charges**
Service: AWS RDS | Type: Modernization

When an RDS cluster is not upgraded in time, it can fall out of standard support and incur Extended Support charges. This often happens when upgrade cycles are delayed, blocked by compatibility issues, or deprioritised due to competing initiatives.

- Identify RDS clusters running database engine versions past their standard support window
- Confirm whether the cluster is currently accruing Extended Support charges
- Check whether a newer, recommended version is available and compatible with the application

**Inactive Dms Replication Instance**
Service: AWS DMS | Type: Orphaned Resource

Replication instances are commonly left running after migration tasks are completed, especially when DMS is used for one-time or project-based migrations. Without active replication tasks, these instances no longer serve any purpose but continue to incur hourly compute costs.

- Stop and delete DMS replication instances that are no longer associated with active or planned tasks
- Tag replication instances by project or migration wave to enable future clean-up
- Incorporate DMS instance lifecycle checks into post-migration workflows

**Outdated Aurora Versions Triggering Extended Support Charges**
Service: AWS Aurora | Type: Outdated Engine Version

Customers often delay upgrading Aurora clusters due to compatibility concerns or operational overhead. However, when older versions such as MySQL 5.7 or PostgreSQL 11 move into Extended Support, AWS applies automatic surcharges to ensure continued patching.

- Upgrade Aurora clusters to currently supported major versions to avoid Extended Support charges
- Test upgrades in lower environments to validate application compatibility before production cutovers
- Decommission unused or non-critical Aurora clusters rather than paying ongoing surcharges

**Outdated Rds Versions Triggering Extended Support Charges**
Service: AWS RDS | Type: Outdated Engine Version

Many organisations continue to run outdated database engines, such as MySQL 5.7 or PostgreSQL 11, beyond their support windows. Beginning in 2024, AWS automatically enrolls these into Extended Support to maintain security updates, adding incremental charges that scale with vCPU count.

- Upgrade RDS instances to currently supported major versions to avoid Extended Support fees
- Plan upgrades in non-production first to validate compatibility before applying in production
- Decommission unused or development databases that no longer provide value

**Underutilized Rds Commitment Due To Workload Drift**
Service: AWS RDS | Type: Overcommitted Reservation

RDS workloads often evolve - changing engine types, rightsizing instances, or shifting to Aurora or serverless models. When these changes occur after Reserved Instances have been purchased, the existing commitments may no longer match active usage.

- Evaluate whether current or new workloads can run on the reserved instance types
- Prioritise launching new RDS instances that align with the unused commitment
- Where feasible, upgrade or shift workloads to covered instance classes while monitoring performance and future fit

**Outdated Elasticache Node Type**
Service: AWS ElastiCache | Type: Overprovisioned Resource

Some ElastiCache clusters continue to run on older-generation node types that have since been replaced by newer, more cost-effective options. This can happen due to legacy templates, lack of version validation, or infrastructure that has not been reviewed in years.

- Identify ElastiCache nodes running on older-generation instance types (e.g., T2, M3, R3)
- Compare current node types to newer generation equivalents that offer the same size and better price/performance (e.g., M6g, R6g, T4g)
- Evaluate whether there are operational or application constraints that prevent an upgrade

**Oversized Rds Instance Storage**
Service: AWS RDS | Type: Overprovisioned Resource

This inefficiency occurs when an RDS instance is allocated significantly more storage than it consumes. For example, a 2TB volume might contain only 150GB of actual data.

- Identify RDS instances where provisioned storage significantly exceeds actual usage
- Review storage metrics to validate consistent underutilisation (e.g., <25% usage over time)
- Evaluate whether storage needs have declined due to archival, data aging, or workload changes

**Underutilized Elasticache Node**
Service: AWS ElastiCache | Type: Overprovisioned Resource

ElastiCache clusters are often sized for peak performance or reliability assumptions that no longer reflect current workload needs. When memory and CPU usage remain consistently low, the node is likely overprovisioned.

- Rightsize nodes to smaller instance types that align with observed usage
- Modernise to newer instance families when possible to improve price-performance
- Remove idle or redundant nodes in dev, staging, or non-HA environments

**Underutilized Rds Instance**
Service: AWS RDS | Type: Overprovisioned Resource

This inefficiency occurs when an RDS instance is consistently operating below its provisioned capacity - for example, showing low CPU, or memory utilisation over an extended period. This often results from conservative initial sizing, decreased workload demand, or failure to review and adjust after deployment.

- Identify RDS instances with consistently low CPU and memory usage over a representative time window
- Compare observed performance to the instance class's capabilities to assess overprovisioning
- Evaluate whether Auto Scaling is disabled or not configured for compute resizing

**Suboptimal Elasticache Engine Selection**
Service: AWS ElastiCache | Type: Suboptimal Configuration

Many workloads default to using Redis or Memcached without evaluating whether a lighter or more efficient engine would provide equivalent functionality at lower cost. Valkey is a Redis-compatible, open-source engine supported by ElastiCache that may offer improved price-performance and licensing benefits.

- For Redis-compatible but non-persistent workloads, consider migrating to Valkey
- If using Memcached, reevaluate whether Redis or Valkey offers better price-performance
- Note that engine migration typically requires cluster recreation and data migration - plan accordingly

**Non Graviton Elasticache Node On Eligible Workload**
Service: AWS ElastiCache | Type: Suboptimal Instance Family Selection

Many Redis and Memcached clusters still use legacy x86-based node types (e.g., cache.r5, cache.m5) even though Graviton-based alternatives are available. In-memory workloads are usually compatible with Graviton because they rely on standard CPU and memory operations. Unless constrained by architecture-specific extensions or strict compliance requirements, most ElastiCache clusters can be transitioned with no application-level changes.

- Switch node types to cache.r6g, cache.m6g, or cache.t4g equivalents
- Update provisioning logic to default to Graviton families for new clusters
- Pilot in non-prod or lower-tier environments to validate behaviour and latency

**Non Graviton Rds Instance On Eligible Workload**
Service: AWS RDS | Type: Suboptimal Instance Family Selection

Many RDS workloads continue to run on older x86 instance types (e.g., db.m5, db.r5) even though compatible Graviton-based options (e.g., db.m6g, db.r6g) are widely available. These newer families deliver improved performance per vCPU and lower hourly costs, yet are often not adopted due to legacy defaults, inertia, or lack of awareness. When workloads are not tightly bound to architecture-specific extensions (e.g., x86-specific binaries or drivers), switching to Graviton typically requires no application changes and results in immediate savings.

- Evaluate performance requirements and test Graviton-backed RDS instances in staging
- Modify instance class to a db.*g Graviton-based equivalent (e.g., db.r6g.large)
- Update infrastructure templates (e.g., Terraform, CloudFormation) to default to Graviton where applicable

**Inefficient Use Of Rds Reader Nodes**
Service: AWS RDS | Type: Suboptimal Workload Distribution

RDS reader nodes are intended to handle read-only workloads, allowing for traffic offloading from the primary (writer) node. However, in many environments, services are misconfigured or hardcoded to send all traffic - including reads - to the writer node.

- Refactor application logic or database client configurations to route read traffic to reader endpoints
- Introduce or enhance query routing layers (e.g., using database drivers with read/write splitting support)
- Remove reader nodes if there is no realistic path to utilising them efficiently

**Underutilized Read Capacity On A Dynamodb Table**
Service: AWS DynamoDB | Type: Underutilization

Provisioned capacity mode is appropriate for workloads with consistent or predictable throughput. However, when read capacity is significantly over-provisioned relative to actual usage, it results in wasted spend.

- Identify DynamoDB tables using Provisioned capacity mode
- Review utilisation history to assess average read throughput
- Determine whether actual read usage is consistently below the provisioned capacity

**Underutilized Write Capacity On A Dynamodb Table**
Service: AWS DynamoDB | Type: Underutilization

Provisioned capacity mode is appropriate for workloads with consistent or predictable throughput. However, when write capacity is significantly over-provisioned relative to actual usage, it results in wasted spend.

- Identify DynamoDB tables using Provisioned capacity mode
- Review utilisation history over a 14-day or longer period to assess average write throughput
- Determine whether actual write usage is consistently below the provisioned capacity

**Inactive Dynamodb Table**
Service: AWS DynamoDB | Type: Unused Resource

This inefficiency occurs when a DynamoDB table is no longer accessed by any active workload but continues to accumulate storage charges. These tables often remain after a project ends, a feature is retired, or data is migrated elsewhere.

- Identify tables with zero read or write activity over a defined lookback period (e.g. 7, 14, 30+ days)
- Confirm no dependencies exist from applications, analytics jobs, backup processes, or event streams
- Check metadata (tags, naming, creation date) to determine purpose and ownership

**Inactive Rds Cluster**
Service: AWS RDS | Type: Unused Resource

This inefficiency occurs when an RDS cluster remains provisioned but is no longer serving any workloads and has no active database connections. Unlike underutilised resources, these clusters are completely idle - showing no query activity, background processing, or usage over time.

- Identify RDS clusters with no active connections or query activity during the lookback period
- Confirm whether the cluster is receiving any traffic from applications or internal services
- Check for sustained low or zero CPU utilisation, network throughput, and read/write IOPS

**Inactive Rds Instance**
Service: AWS RDS | Type: Unused Resource

This inefficiency occurs when an RDS instance remains in the running state but is no longer actively serving application traffic. These instances may be remnants of retired applications, paused development environments, or workloads that were migrated elsewhere.

- Identify RDS instances that have been running continuously during the lookback period
- Review performance metrics to confirm low or zero CPU and memory usage
- Check connection logs and query metrics to validate the absence of active database traffic

**Inactive Rds Read Replica**
Service: AWS RDS | Type: Unused Resource

Read replicas are intended to improve performance for read-heavy workloads or support cross-region redundancy. However, it's common for replicas to remain in place even after their intended purpose has passed.

- Identify all existing RDS read replicas and their associated primary instances
- Assess whether read traffic is being actively routed to each replica
- Review recent query activity to determine if the replica is used for reporting, analytics, or scaling

**Long Retained Rds Manual Snapshot**
Service: AWS RDS | Type: Unused Resource

Manual snapshots are often created for operational tasks like upgrades, migrations, or point-in-time backups. Unlike automated backups, which are automatically deleted after a set retention period, manual snapshots remain in place until explicitly deleted.

- List all manual RDS snapshots across regions and accounts
- Identify snapshots that exceed a predefined age threshold (e.g., 30, 60, or 90 days)
- Check whether snapshots are tied to deleted or decommissioned database instances

Manual snapshots are not subject to the backup retention period and do not
expire (source: https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_CreateSnapshot.html);
the detection query for untagged manual snapshots is in
[aws-snapshot-sprawl](../playbooks/aws-snapshot-sprawl.md).

Since 2 November 2026 RDS bills backup storage **per snapshot**: each DB snapshot and
cluster snapshot is its own line in Cost Explorer and the CUR, with the snapshot ARN in
`ResourceId`, including snapshots whose source instance is deleted. Prices and totals do
not change, and snapshots can now carry cost allocation tags, so the oldest and largest
can be ranked by cost. Two things break quietly. Any Cost Category, Budgets filter or
chargeback job that matched a DB instance ARN no longer catches snapshot charges: point
it at snapshot ARNs or tag the snapshots. And the free allowance (100% of provisioned
storage per Region) is spread as one percentage discount across all snapshots, so
per-instance totals differ from those of earlier months while the account total is the same
([AWS What's New](https://aws.amazon.com/about-aws/whats-new/2026/11/amazon-rds-per-snapshot-billing/);
[backup storage](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_WorkingWithAutomatedBackups.html),
read 14 November 2026).

**No Lifecycle Management For Temporarily Stopped Rds Instances**
Service: AWS RDS | Type: Unused Resource

While stopping an RDS instance reduces runtime cost, AWS enforces a 7-day limit on stopped state. After this period, the instance is automatically restarted and resumes incurring compute charges - even if the database is still not needed.

Aurora has the same seven-day limit, applied to the cluster: all its instances stop
together, and a single Aurora instance cannot be stopped. A stopped cluster is charged
for cluster storage, manual snapshots and automated backup storage within the retention
window, not for instance hours. Three kinds of cluster cannot be stopped: one with a
cross-Region read replica, one in a blue/green deployment, and one in a global database
that holds other clusters. A cluster parked for more than a week therefore comes back on
by itself, and has to be stopped again after each automatic start or removed as below
([stopping and starting an Aurora DB cluster](https://docs.aws.amazon.com/AmazonRDS/latest/AuroraUserGuide/aurora-cluster-stop-start.html),
read 3 December 2026).

- Take a snapshot and delete the RDS instance to avoid all runtime charges
- Restore from snapshot only when the environment is needed again

---

> *Cloud FinOps Skill by [OptimNow](https://optimnow.io) - licensed under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).*
