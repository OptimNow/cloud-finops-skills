---
name: finops-aws-patterns-other
fcp_domain: "Optimize Usage & Cost"
fcp_capability: "Usage Optimization"
fcp_capabilities_secondary: ["Architecting & Workload Placement", "Anomaly Management"]
fcp_phases: ["Optimize", "Operate"]
fcp_personas_primary: ["FinOps Practitioner", "Engineering"]
fcp_personas_collaborating: ["SRE", "Platform Engineering"]
fcp_maturity_entry: "Crawl"
business_coverage: ["aws:waste:deep", "aws:saas:partial"]
questions:
  - "Which AWS costs outside compute, storage and networking tend to be wasted?"
  - "Our CloudTrail and Config bills are surprisingly high. What is the usual cause?"
  - "Can AWS Marketplace purchases count towards our enterprise commitment?"
  - "What logging and monitoring settings quietly inflate an AWS bill?"
  - "A script re-tags our resources every hour and the AWS Config bill went up. Are the two linked?"
  - "Is it free to query AWS service metrics in CloudWatch with PromQL, and what does adding resource tags to them cost?"
  - "What does it cost to protect an LLM or MCP endpoint with AWS WAF?"
  - "Quels coûts AWS hors calcul, stockage et réseau sont souvent gaspillés : logs, Config, CloudTrail, Marketplace ?"
---

# AWS Optimization Patterns: Other services

> The AWS pattern catalogue for CloudWatch Logs, AWS Config, CloudTrail,
> EventBridge, OpenSearch, EDP and Marketplace: the signal to look for and the
> remediation for each. Two closing sections cover the free and metered levels of
> CloudWatch OpenTelemetry enrichment and the billing mechanics of the
> security services (WAF, GuardDuty, Inspector, IAM Access Analyzer). A lookup surface, retrieved when hunting a specific
> pattern. For named patterns with runnable detection queries, prefer
> `playbooks/`. The other families are listed in `finops-aws-patterns.md`; billing
> mechanics are in `finops-aws-billing.md`, commitments in `finops-aws-commitments.md`.

> Source: the [Cloud Efficiency Hub](https://www.pointfive.co/efficiency-hub),
> an open, practitioner-governed library powered by PointFive, credited here as
> the Hub asks of anyone who reuses its content.

---

## Other Optimization Patterns (13)

**Double Counting On Edp Commitments**
Service: AWS Marketplace | Type: Commitment Misalignment

Many organisations mistakenly believe that all AWS Marketplace spend automatically contributes to their EDP commitment. In reality, only certain Marketplace transactions, those involving EDP-eligible vendors and transactable SKUs, will count towards a portion of their EDP commitment.

- Request explicit confirmation of EDP eligibility for key Marketplace vendors and SKUs before purchase
- Negotiate drawdown terms into enterprise contracts when possible
- Maintain a list of verified EDP-eligible SKUs used in cost modelling

**Hidden Marketplace Spend Preventing Commitment Optimization**
Service: AWS Marketplace | Type: Commitment Misalignment

In many organisations, AWS Marketplace purchases are lumped into a single consolidated billing line without visibility into individual vendors. This lack of transparency makes it difficult to identify which Marketplace spend is eligible to count toward the EDP cap.

- Enable detailed cost allocation and tagging to isolate Marketplace spend by vendor
- Cross-reference vendor eligibility with AWS to determine which purchases count toward the 25% Marketplace cap
- Update forecasting and commitment planning to include both direct AWS and eligible Marketplace purchases

**Continuous Aws Config Recording In Non Production Environments**
Service: AWS Config | Type: Excessive Recording Frequency

When AWS Config is turned on, it records continuously by default. While this may be justified for production workloads where detailed auditability is critical, it is rarely necessary in non-production environments.

- Update AWS Config settings in non-production accounts to daily recording frequency instead of continuous
- Apply environment-specific configuration baselines to enforce lower granularity tracking outside of production
- Validate that compliance and auditing needs remain satisfied after reducing recording frequency

**Overly Permissive Vpc Flow Log Filters Sent To Cloudwatch Logs**
Service: AWS CloudWatch | Type: Inefficient Configuration

VPC Flow Logs configured with the ALL filter and delivered to CloudWatch Logs often result in unnecessarily high log ingestion volumes - especially in high-traffic environments. This setup is rarely required for day-to-day monitoring or security use cases but is commonly enabled by default or for temporary debugging and then left in place.

- Update the VPC Flow Log filter to ACCEPT or REJECT where appropriate
- Consider redirecting logs to S3 for lower-cost storage if detailed analysis is not required in CloudWatch
- Implement periodic audits of logging configurations to catch overly verbose setups

**Unfiltered Recording Of High Churn Resource Types In Aws Config**
Service: AWS Config | Type: Inefficient Configuration

By default, AWS Config can be set to record changes across all supported resource types, including those that change frequently, such as security group rules, IAM role policies, route tables, or network interfaces - frequent ephemeral resources in containerised or auto-scaling setups. These high-churn resources can generate an outsized number of configuration items and inflate costs - especially in dynamic or large-scale environments. This inefficiency arises when recording is enabled indiscriminately across all resources without evaluating whether the data is necessary.

- Limit AWS Config recording to only essential resource types using resource recording groups
- Exclude high-churn resource types that provide minimal compliance or operational value
- Disable Config entirely in sandbox, test, or dev accounts if configuration history is not needed

Automation is a frequent source of that churn. Config bills each configuration item it records, and it records one whenever it detects a change to a recorded resource. A job that rewrites resources on a schedule (a tagging function, a pipeline that re-applies settings, a script that rotates security group rules, an autoscaler) is therefore billed on every run that changes something; rule and conformance pack evaluations are a separate charge. A change to a resource that has relationships records several items: in AWS's example, swapping the security group of one EC2 instance records an item for the instance and for the security groups.

- Whether a write that leaves the resource identical, such as re-applying the same tag value, records an item is not stated by AWS, whose wording is "whenever it detects a change". Measure it instead of assuming either way
- Find the source with the `Configuration Items Recorded` usage metric (AWS Config dashboard, or the `AWS/Config` namespace in CloudWatch), filtered by resource type, and match the spikes to the schedule of the automation
- Fix the job first (write only when the value differs, batch the changes), then exclude the resource type or move it to daily recording
- Daily recording (periodic recording on the pricing page) is not cheaper by default: it records at most one item per resource per day, and only when the resource differs from its last item, but that item is priced at four times a continuous one. It pays for a resource that changes more than four times a day, costs the same at four, and costs more at one to three. Apply that test before following the advice in the other Config patterns of this catalogue to move non-production or Spot-heavy accounts to daily recording

Sources: [AWS Config pricing](https://aws.amazon.com/config/pricing/) (the fourfold ratio is the US East rate), [configuration items](https://docs.aws.amazon.com/config/latest/developerguide/config-concepts.html), [items for resources with relationships](https://docs.aws.amazon.com/config/latest/developerguide/example-sns-notification.html), [recording frequency](https://docs.aws.amazon.com/config/latest/developerguide/select-resources.html), [usage metrics](https://docs.aws.amazon.com/config/latest/developerguide/viewing-the-aws-config-dashboard.html) (read 26 November 2026)

**Excessive Cloudwatch Log Volume From Persistently Enabled Debugging**
Service: AWS CloudWatch | Type: Inefficient Configuration

Engineers often enable verbose logging (e.g., debug or trace-level) during development or troubleshooting, then forget to disable it after deployment. This results in elevated log ingestion rates - and therefore costs - even when the detailed logs are no longer needed.

- Reduce log verbosity from debug/trace to info or warn levels where appropriate
- Implement logging configuration standards across environments, with production defaults
- Use dynamic log level toggling (e.g., via environment variables or feature flags) to avoid persistent debug logging

**Disabled Retry Policies In Eventbridge**
Service: AWS EventBridge | Type: Misconfiguration

By default, EventBridge includes retry mechanisms for delivery failures, particularly when targets like Lambda functions or Step Functions fail to process an event. However, if these retry policies are disabled or misconfigured, EventBridge may treat failed deliveries as successful, prompting upstream services to republish the same event multiple times in response to undelivered outcomes.

- Enable built-in retry policies on EventBridge rules to reduce reliance on external retry logic
- Confirm downstream targets are configured with error handling (e.g., DLQs, retry settings)
- Audit event patterns for high duplication rates and correlate with retry settings

**Suboptimal Log Class Configuration In Cloudwatch**
Service: AWS CloudWatch | Type: Misconfiguration

By default, CloudWatch Log Groups use the Standard log class. The Essentials class (called Infrequent Access until AWS renamed it) has a lower **ingestion** rate and suits logs that are rarely queried, such as debugging output. Storage and Logs Insights charges are the same in both classes, so it does nothing for the storage line: for that, set retention and see "Inactive Cloudwatch Log Group" below ([log classes](https://docs.aws.amazon.com/AmazonCloudWatch/latest/logs/CloudWatch_Logs_Log_Classes.html), read 2 January 2027).

- The class is fixed when a log group is created: create a new Essentials group and point the application or service at it
- Check what reads the logs first: Essentials has no metric filters, subscription filters, Live Tail, anomaly detection, embedded metric format, or Container Insights and Lambda Insights ingestion, and `GetLogEvents` and `FilterLogEvents` do not work on it
- Update inventory scripts: from December 2026 the read APIs return `ESSENTIALS` in `logGroupClass`, so a script that compares the returned field with `INFREQUENT_ACCESS` finds nothing. Both values are still accepted as input, and the `DescribeLogGroups` request filter returns the same groups for either

**Excessive Aws Config Costs From Spot Instances**
Service: AWS Config | Type: Over-Recording of Ephemeral Resources

Spot Instances are designed to be short-lived, with frequent interruptions and replacements. When AWS Config continuously records every lifecycle change for these instances, it produces a large number of CIRs.

- Use tag-based exclusions to prevent AWS Config from recording ephemeral Spot Instances and other transient resources
- Apply standardised tagging (e.g., `finops:config-exclude:true`) and configure AWS Config to filter them out
- If some visibility is required, switch Config from continuous to periodic recording to reduce event volume

**Duplicate Or Overlapping Aws Cloudtrail Trails**
Service: AWS CloudTrail | Type: Redundant Configuration

AWS CloudTrail enables event logging across AWS services, but when multiple trails are configured to log overlapping events - especially data events - it can result in redundant charges and unnecessary storage or ingestion costs. This commonly occurs in decentralised environments where teams create trails independently, unaware of existing coverage or shared logging destinations. Each trail that records data events contributes to billing on a per-event basis, even if the same activity is logged by multiple trails.

Only the first copy is free: AWS delivers one copy of ongoing management events to S3 at no charge, and a second trail that logs the same management events is billed per 100,000 events. Data events are billed on every trail that records them. Team trails that duplicate an organisation trail therefore pay for management events the organisation trail already captures ([CloudTrail pricing](https://aws.amazon.com/cloudtrail/pricing/), read 25 November 2026).

- Delete or disable redundant trails that provide no unique audit or compliance value
- Consolidate overlapping trails into a single unified configuration where feasible
- Centralising trails on one S3 bucket helps governance but saves nothing by itself: the saving comes from removing the duplicate trail

**Suboptimal Use Of Intel Based Instances In Opensearch**
Service: AWS OpenSearch | Type: Suboptimal Instance Selection

AWS Graviton processors are designed to deliver better price-performance than comparable Intel-based instances, often reducing cost by 20-30% at equivalent workload performance. OpenSearch domains running on older Intel-based families consume more spend without providing additional capability.

- Migrate OpenSearch domains from Intel-based instances (e.g., `m5`, `r5`, `i4i`) to equivalent Graviton families (`m6g`, `c6g`, `r6g`, `i4g`)
- Use in-place instance type updates for clusters where supported to minimise downtime
- Benchmark performance after migration to validate expected cost-performance improvements

**Unnecessarily High Recording Granularity In Aws Config**
Service: AWS Config | Type: Suboptimal Recording Configuration

Organisations frequently inherit continuous recording by default (e.g., through landing zones) without validating the business need for per-change granularity across all resource types and environments. In change-heavy accounts (ephemeral resources, CI/CD churn, autoscaling), continuous mode drives very high CIR volumes with limited additional operational value.

- Shift suitable resource types and/or non-production environments from continuous to periodic recording where real-time change tracking isn't required.
- Scope recording frequency by environment: continuous for production or high-risk resources; periodic for development/test or low-risk resources.
- Document the rationale and ownership (e.g., security vs. platform) to ensure shared expectations on visibility vs. cost.

**Inactive Cloudwatch Log Group**
Service: AWS CloudWatch | Type: Unused Resource

CloudWatch log groups often persist long after their usefulness has expired. In some cases, they are associated with applications or resources that are no longer active.

- Identify log groups with significant stored log volume but no recent ingestion activity
- Review historical usage to determine if log data is still being used for operational, security, or compliance purposes
- Evaluate whether the log group is associated with an active application or AWS resource
- Set a retention period: by default a log group keeps data indefinitely ("Never Expire") until one is set. Events past retention are marked for deletion and stop adding to storage cost at that point, although deletion can take up to 72 hours ([CloudWatch Logs, log groups and retention](https://docs.aws.amazon.com/AmazonCloudWatch/latest/logs/Working-with-log-groups-and-streams.html), read 22 October 2026)
- Since 9 November 2026 an account-level retention policy can set retention for every log group in an account and Region, or for those whose name starts with a prefix, at no charge (up to 20 policies per Region, 30 days minimum, `RETROACTIVE` for existing log groups too, `NEW_ONLY` for groups created afterwards). Where policies overlap the longest wins, but a policy **replaces the log group's own setting even when that setting is longer**: a 90-day account baseline deletes data from a group a compliance team set to 10 years. Run the policy with `--dry-run` first, which counts the groups whose retention would shorten, and give long-retention groups their own longer prefix policy. A policy takes effect 24 hours after it is created or changed ([account-level retention policies](https://docs.aws.amazon.com/AmazonCloudWatch/latest/logs/Working-with-log-groups-and-streams.html#account-level-retention-policies), read 10 November 2026)
- For logs that must be kept, turn on CloudWatch Logs Intelligent Tiering, one setting per account and Region that covers every log group in it: `aws logs get-storage-tier-policy` to check, `aws logs put-storage-tier-policy --storage-tier INTELLIGENT_TIERING` to enable. Data not accessed for 30 days, then for 90, moves to the Infrequent Access and then the Archive Instant Access storage tier (unrelated to the log class once called Infrequent Access), with no charge for enabling it or for transitions. A query, scheduled query, filter or export moves the log events it reads back to the Standard tier for 30 days, so a query that reads the same old logs at least every 30 days cancels the saving on them. Measure it in CUR with the usage types `TimedStorage-IA-ByteHrs` and `TimedStorage-AIA-ByteHrs`. Not offered in the Bahrain and UAE Regions. Set retention first: tiering cheapens data, it does not delete any ([Intelligent Tiering](https://docs.aws.amazon.com/AmazonCloudWatch/latest/logs/cwl_intelligent_tier.html), read 2 January 2027)

---

## CloudWatch metrics in OpenTelemetry format: one enrichment level is free

OptimNow text, not from the Cloud Efficiency Hub.

CloudWatch can convert the metrics AWS services publish (EC2, RDS, ELB and others) into
OpenTelemetry data points that PromQL can query. Two levels exist, and only one is
metered:

- **Basic enrichment**, at no additional cost since 27 November 2026. Each data point
  gets the resource ARN, cloud provider, Region and account ID, and the original
  CloudWatch dimensions become attributes. It is on by default when CloudWatch Omni is
  set up, and any account can enable it.
- **Resource tag enrichment**, charged as OTel Vended Metric Enrichment. It adds the
  resource's AWS tags as PromQL labels and bills per GB ingested, at the rate of
  published OTel metrics, on the uncompressed size of each data point. The bill
  therefore grows with three things: the number of metrics, their resolution, and the
  number and size of the tags on each resource. AWS's own example: 8,000 metrics at
  one-minute resolution, at 450 bytes per enriched observation, is about 155 GB a month.

Tag enrichment is worth its cost where tags are the allocation key in a dashboard or an
alert (cost per team, per environment). Elsewhere basic enrichment answers the same
PromQL query by account and resource for nothing. The level can be switched at any
time, so start on basic and turn tag enrichment on per account when a query needs a
tag. The metrics stay available through the existing CloudWatch APIs in both cases
([AWS What's New, 27 November 2026](https://aws.amazon.com/about-aws/whats-new/2026/11/amazon-cloudwatch-opentelemetry-enrichment/),
[CloudWatch pricing](https://aws.amazon.com/cloudwatch/pricing/), Metrics section and
example 25, read 28 November 2026).

---

## Security services: billing mechanics that list prices hide

OptimNow text, not from the Cloud Efficiency Hub. All pages read 10 November 2026,
except where a paragraph gives its own date.

**AWS WAF.** Usage from 1 February 2027 is billed on a different model, described in
the next paragraph. Through 31 January 2027: beyond the per web ACL, per rule and per
request charges, every request evaluated counts, whatever the rule action. The paid intelligent threat mitigation
groups (Bot Control, Account Takeover Prevention, Account Creation Fraud Prevention)
add a monthly fee per web ACL and a fee per request they inspect. AWS's own advice:
exclude traffic with a scope-down statement, run cheaper blocking rules (IP
reputation, geo) before them, and when using several, order them Bot Control, ATP,
ACFP. A web ACL above the default 1,500 WCUs pays an extra per-request charge for each
further 500 WCUs, and body inspection beyond the default limit is charged per extra
16 KB. Logging: WAF includes a CloudWatch Logs allowance per million requests, with
vended-log rates beyond it; a logging filter can keep only BLOCK and COUNT requests.
API Gateway HTTP APIs cannot be protected, only REST APIs ([WAF pricing](https://aws.amazon.com/waf/pricing/),
[intelligent threat mitigation best practices](https://docs.aws.amazon.com/waf/latest/developerguide/waf-managed-protections-best-practices.html),
[supported resources](https://docs.aws.amazon.com/waf/latest/developerguide/waf-chapter.html)).

**AWS WAF from 1 February 2027.** Three meters replace the charges above (a CloudWatch
Logs allowance per million requests still applies): an hourly charge
per protected resource, a charge per request a web ACL inspects (whatever the action),
and a premium request fee on requests that a premium rule group inspects (Bot Control
targeted protection, ATP, ACFP, the API Security and AI Security groups), charged once
per request however many premium groups inspect it. The charges for web ACLs, rules,
rule groups, WCU capacity, body inspection, CAPTCHA and Challenge are removed, and each
web ACL includes up to 2,500 WCUs. Every association counts: a web ACL attached to 10
resources is 10 protected resources. So cost follows what is protected and how much
traffic is inspected, not how the rules are written. A rule-heavy web ACL costs less; a
web ACL shared by many CloudFront distributions or load balancers, which paid one web
ACL fee, pays per attached resource, and low-traffic resources carry the hourly charge
whatever their volume (AWS points to the CloudFront flat-rate plans for many
distributions with modest traffic). Re-model before February from the number of
associations and the monthly request count, not from the rule inventory. Rule order
still matters: a request that an earlier rule allows or blocks, or that a scope-down
statement excludes, pays no premium fee. No action is needed to move, and Shield
Advanced pricing does not change: the subscription keeps including WAF on protected
resources up to 1,500 WCUs per web ACL
([WAF pricing](https://aws.amazon.com/waf/pricing/),
[AWS What's New, 23 November 2026](https://aws.amazon.com/about-aws/whats-new/2026/11/aws-waf-introduces-simplified-pricing/),
read 28 November 2026).

**AWS WAF AI Security: one control, two bills.** The AI Security managed rule group
(GA 23 November 2026, seven Regions) protects LLM, MCP and A2A endpoints behind API
Gateway, Application Load Balancers and CloudFront. A request it inspects pays a
per-request fee on top of the WAF request fee, once per request even when the API
Security group inspects it too; from 1 February 2027 that fee is the premium request
fee above. With content inspection enabled, the rule group also calls Amazon Bedrock
Guardrails, on requests for prompt injection, jailbreaks and harmful content and on
responses for sensitive information, and Bedrock bills those calls separately, per text
unit and per safeguard ("Guardrails bill per text unit" in `finops-bedrock.md`). The
WAF line item therefore understates the cost of the control, and the Bedrock part
scales with prompt and response length, not with the request count. Scope the rule
group to the AI paths (AWS's example is `/v1/chat/*`), place it after cheaper rules,
and enable content inspection only where the protocol checks are not enough
([AWS What's New, 23 November 2026](https://aws.amazon.com/about-aws/whats-new/2026/11/waf-ai-endpoint-discovery-protection/),
[WAF pricing](https://aws.amazon.com/waf/pricing/), read 28 November 2026).

**GuardDuty.** The default threat detection cannot be disabled once GuardDuty is on;
protection plans are turned on or off per plan, for all or selected accounts.
Malware Protection for S3 scans newly uploaded objects in selected buckets only, does
not require GuardDuty to be enabled, and bills by GB scanned and objects evaluated
after a monthly free tier: route uploads to one bucket and protect that bucket. The
30-day trial applies per new account per Region ([GuardDuty pricing](https://aws.amazon.com/guardduty/pricing/)).

**Amazon Inspector.** EC2 scanning bills on the average number of instances assessed
in the month; agentless scanning creates EBS snapshots billed separately under EBS.
Lambda code scanning is charged on top of standard scanning. ECR repositories set to
scan on push incur no rescan charges, unlike continuous scanning. The 15-day trial
excludes CIS benchmark assessments and on-demand AMI scans, so a trial bill
understates them ([Inspector pricing](https://aws.amazon.com/inspector/pricing/)).

**IAM Access Analyzer.** External access analysis is free. Unused access is billed
per IAM role or user per month; internal access per monitored resource per Region per
month, so it scales with the buckets and tables in scope, not with identities. Both
charge at setup and then on the first day of each month: switching an analyzer off
between reviews saves whole months only, and recreating it mid-month triggers a new
setup charge ([Access Analyzer pricing](https://aws.amazon.com/iam/access-analyzer/pricing/)).
One unused access analyzer can be free for a while: since 11 December 2026 an account
that disables role manager gets a no-cost one for 120 days (90 before), once per
account. AWS then removes it with its findings, and continuing means creating an
analyzer at the standard price, so the charge starts with that decision, not on its own
([AWS What's New, 11 December 2026](https://aws.amazon.com/about-aws/whats-new/2026/12/iam-extends-no-cost-analyzer/),
read 12 December 2026).

---

> *Cloud FinOps Skill by [OptimNow](https://optimnow.io) - licensed under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).*
