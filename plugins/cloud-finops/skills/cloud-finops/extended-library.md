# Extended library

> The references the Claude plugin leaves out, so that its folder stays within the
> size the Claude directory publishes, and one line for each pattern of the
> per-service catalogues. An install made by `install.sh` or from a release zip
> holds these files in `references/`. Generated from `library/references/` by
> `scripts/render-extended-library.py`: do not edit by hand.

---

## How to read one of these files

1. If the file is in `references/`, read it there.
2. With the cloud-finops MCP connector, call `get_reference` with `name` set to the
   file name less `.md`, and `section` set to a heading to get one section only.
3. Otherwise fetch
   `https://raw.githubusercontent.com/OptimNow/cloud-finops-skills/main/library/references/<file>`.
4. With none of the three, say that the guide is not in this install, and answer
   from the guides and playbooks that are.

## The files (13)

| File | Title |
|---|---|
| `finops-aws-patterns-compute.md` | AWS Optimization Patterns: Compute |
| `finops-aws-patterns-databases.md` | AWS Optimization Patterns: Databases |
| `finops-aws-patterns-networking.md` | AWS Optimization Patterns: Networking |
| `finops-aws-patterns-other.md` | AWS Optimization Patterns: Other services |
| `finops-aws-patterns-storage.md` | AWS Optimization Patterns: Storage |
| `finops-aws-patterns.md` | AWS Optimization Pattern Catalogue |
| `finops-azure-patterns.md` | Azure Optimization Pattern Catalogue |
| `finops-gcp-patterns.md` | GCP Optimization Pattern Catalogue |
| `finops-oci.md` | FinOps on OCI |
| `finops-on-prem-hybrid.md` | FinOps for On-Premises and Hybrid Estates |
| `finops-whats-new-earlier.md` | What changed - earlier months of the 90-day digest |
| `finops-whats-new.md` | What changed - verified provider changes, rolling 90 days |
| `greenops-cloud-carbon.md` | GreenOps & Cloud Carbon Optimisation |

## Pattern index (214)

One line per pattern: its name and the service it applies to. The entry itself,
in the file named above each list, gives the type of inefficiency, the signal to
look for and the remediation. For a pattern that has a runnable detection query,
prefer `playbooks/`.

> Source: the [Cloud Efficiency Hub](https://www.pointfive.co/efficiency-hub),
> an open, practitioner-governed library powered by PointFive, credited here as
> the Hub asks of anyone who reuses its content.

### AWS compute (42): `finops-aws-patterns-compute.md`, section "Compute Optimization Patterns"

- Idle Emr Cluster Without Auto Termination Policy (EMR)
- Inactive Aws Workspace (WorkSpaces)
- Suboptimal Region For Ec2 Instance (EC2)
- Suboptimal Region For Internet Only Ec2 Instance (EC2)
- Suboptimal Use Of On Demand Instances In A Non Production Eks Cluster (EKS)
- Excessive Lambda Duration From Synchronous Waiting (Lambda)
- Idle Ecs Container Instances Due To Asg Minimum Capacity (ECS)
- Missing Scheduled Shutdown For Non Production Ec2 Instances (EC2)
- Orphaned And Overprovisioned Resources In Eks Clusters (EKS)
- Outdated Eks Cluster Incurring Extended Support Charges (EKS)
- Suboptimal Appstream Fleet Auto Scaling Policies (AppStream 2.0)
- Suboptimal Memory To Cpu Ratio In Eks Cluster Node (EKS)
- Inefficient Workflow Design In Aws Step Functions (Step Functions)
- Recursive Invocation Loop Between Lambda And Sqs (Lambda)
- Inefficient Snapstart Configuration In Lambda (Lambda)
- Unnecessary Multi Az Deployment For Non Production Ec2 Instances (EC2)
- Unconverted Convertible Ec2 Reserved Instances (EC2)
- Unmanaged Growth Of Athena Query Output Buckets (Athena)
- Orphaned Kubernetes Resources E7E68 (EKS)
- Stale Dedicated Hosts For Stopped Ec2 Mac Instances (EC2)
- Underutilized Ec2 Commitment Due To Workload Drift (EC2)
- Overprovisioned Memory Allocation For Lambda Functions (Lambda)
- Underutilized Ec2 Instance (EC2)
- Underuse Of Fargate Spot For Interruptible Workloads (Fargate)
- Recursive Lambda Function Invocation (Lambda)
- Excessive Lambda Retries Retry Storms (Lambda)
- Suboptimal Architecture Selection In Aws Fargate (Fargate)
- Suboptimal Architecture Configuration For Lambda Functions (Lambda)
- Suboptimal Architecture Selection In Aws Lambda (Lambda)
- Inefficient File Format And Layout For Athena Queries (Athena)
- Inefficient Processor Selection In Ec2 Instances (EC2)
- Overreliance On Lambda At Sustained Scale (Lambda)
- Suboptimal Use Of Compute Savings Plans For Specialized Instances (EC2)
- Suboptimal Use Of On Demand Instances In Fault Tolerant Ec2 Workloads (EC2)
- Underutilized Kubernetes Workload (EKS)
- Underutilized Or Overprovisioned Appstream Instances (AppStream 2.0)
- Underutilized Instances In Ec2 Auto Scaling Group (EC2)
- Inactive Appstream Image Builder Or App Block Builder Instances (AppStream 2.0)
- Inactive Ec2 Instance (EC2)
- Inactive Eks Cluster (EKS)
- Inactive Kubernetes Workload (EKS)
- Unnecessary Costs From Unused Lambda Versions With Snapstart (Lambda)

### AWS storage (29): `finops-aws-patterns-storage.md`, section "Storage Optimization Patterns"

- Overprovisioned Throughput In Efs (EFS)
- Excessive Listbucket Api Calls To An S3 Bucket (S3)
- Delayed Transition Of Objects To Intelligent Tiering In An S3 Bucket (S3)
- Infrequently Accessed Objects Stored In S3 Standard Tier (S3)
- Missing S3 Gateway Endpoint For Intra Region Ec2 Access (S3)
- Missing S3 Lifecycle Policy For Incomplete Multipart Uploads (S3)
- Overprovisioned Ebs Volume (EBS)
- Suboptimal Lifecycle Policy For Small Files On An S3 Bucket (S3)
- Suboptimal Use Of Efs Storage Classes (EFS)
- Excessive Kms Charges From Missing S3 Bucket Key Configuration (S3)
- Missing Lifecycle Policy On Replicated Efs File System (EFS)
- Delete On Termination Disabled For Ebs Volume (EBS)
- Excessive Cloudtrail Charges From Bulk S3 Deletes (S3)
- Misaligned S3 Storage Tier Selection Based On Access Patterns (S3)
- Unexpired Non Current Object Versions In S3 (S3)
- Outdated And Expensive Ebs Volume Type (EBS)
- Outdated Provisioned Iops Volume Type For High I O Workloads (EBS)
- Large Gp3 Or Io2 Volume With Unused Provisioned Space (EBS)
- Underutilized Provisioned Iops On An Ebs Volume (EBS)
- Excessive Retention Of Automated Rds Backups (RDS)
- Missing Intelligent Tiering On Efs Lifecycle Policy (EFS)
- Unarchived Long Term Ebs Snapshots (EBS)
- Lack Of Deduplication And Change Block Tracking In Aws Backup (Backup)
- Inactive And Detached Ebs Volume (EBS)
- Inactive And Unmounted Efs File System (EFS)
- Inactive S3 Bucket (S3)
- Unaccessed Ebs Snapshot (EBS)
- Unused Ebs Volume Attached To A Stopped Ec2 Instance (EBS)
- Unused S3 Storage Lens Advanced (S3)

### AWS databases (33): `finops-aws-patterns-databases.md`, section "Databases Optimization Patterns"

- Inefficient Use Of On Demand Capacity In Dynamodb (DynamoDB)
- Outdated Elasticsearch Version Triggering Extended Support Charges (ElasticSearch)
- Outdated OpenSearch Or Elasticsearch Domain Incurring Extended Support Charges (OpenSearch)
- Outdated Opensearch Version Triggering Extended Support Charges (OpenSearch)
- Outdated ElastiCache Redis OSS Version Incurring Extended Support Charges (ElastiCache)
- Suboptimal Engine Selection In Memorydb (MemoryDB)
- Suboptimal Rds Instance Storage Type (RDS)
- Suboptimal Storage Type For Dynamodb Table (DynamoDB)
- Suboptimal Storage Configuration For Aurora Cluster (Aurora)
- Unnecessary Multi Az Configuration For Non Production Rds Instances (RDS)
- Unnecessary Multi Az Deployment For Elasticache In Non Production Environments (ElastiCache)
- Unnecessary Multi Az Deployment For Opensearch In Non Production Environments (OpenSearch)
- Outdated Rds Cluster Incurring Extended Support Charges (RDS)
- Inactive Dms Replication Instance (DMS)
- Outdated Aurora Versions Triggering Extended Support Charges (Aurora)
- Outdated Rds Versions Triggering Extended Support Charges (RDS)
- Underutilized Rds Commitment Due To Workload Drift (RDS)
- Outdated Elasticache Node Type (ElastiCache)
- Oversized Rds Instance Storage (RDS)
- Underutilized Elasticache Node (ElastiCache)
- Underutilized Rds Instance (RDS)
- Suboptimal Elasticache Engine Selection (ElastiCache)
- Non Graviton Elasticache Node On Eligible Workload (ElastiCache)
- Non Graviton Rds Instance On Eligible Workload (RDS)
- Inefficient Use Of Rds Reader Nodes (RDS)
- Underutilized Read Capacity On A Dynamodb Table (DynamoDB)
- Underutilized Write Capacity On A Dynamodb Table (DynamoDB)
- Inactive Dynamodb Table (DynamoDB)
- Inactive Rds Cluster (RDS)
- Inactive Rds Instance (RDS)
- Inactive Rds Read Replica (RDS)
- Long Retained Rds Manual Snapshot (RDS)
- No Lifecycle Management For Temporarily Stopped Rds Instances (RDS)

Also in `finops-aws-patterns-databases.md`: "RDS cost management strategy", "DynamoDB bulk put items - a load billed outside table capacity", "DynamoDB bills item size in steps, not bytes".

### AWS networking (15): `finops-aws-patterns-networking.md`, section "Networking Optimization Patterns"

- Elastic Load Balancer With Only One Ec2 Instance (ELB)
- Imbalanced Data Transfer Between Availability Zones (Data Transfer)
- Karpenter Nodes Landing In Other Availability Zones After Spot Exhaustion (EKS)
- Managed Nat Gateway With Excessive Data Transfer (NAT Gateway)
- Suboptimal Configuration Of A Cloudfront Distribution (CloudFront)
- Suboptimal Cross Az Routing To Nat Gateway (NAT Gateway)
- Suboptimal Routing Through Nat Gateway Instead Of Vpc Endpoint (NAT Gateway)
- Missing Vpc Endpoints For High Volume Aws Service Access (VPC)
- Inactive Application Load Balancer Alb (ELB)
- Inactive Classic Load Balancer Clb (ELB)
- Inactive Gateway Load Balancer Glb (ELB)
- Inactive Nat Gateway (NAT Gateway)
- Inactive Network Load Balancer Nlb (ELB)
- Inactive Vpc Interface Endpoint (VPC)
- Unassociated Elastic Ip Address (EIP)

Also in `finops-aws-patterns-networking.md`: "Direct Connect flat-rate pricing".

### AWS other (13): `finops-aws-patterns-other.md`, section "Other Optimization Patterns"

- Double Counting On Edp Commitments (Marketplace)
- Hidden Marketplace Spend Preventing Commitment Optimization (Marketplace)
- Continuous Aws Config Recording In Non Production Environments (Config)
- Overly Permissive Vpc Flow Log Filters Sent To Cloudwatch Logs (CloudWatch)
- Unfiltered Recording Of High Churn Resource Types In Aws Config (Config)
- Excessive Cloudwatch Log Volume From Persistently Enabled Debugging (CloudWatch)
- Disabled Retry Policies In Eventbridge (EventBridge)
- Suboptimal Log Class Configuration In Cloudwatch (CloudWatch)
- Excessive Aws Config Costs From Spot Instances (Config)
- Duplicate Or Overlapping Aws Cloudtrail Trails (CloudTrail)
- Suboptimal Use Of Intel Based Instances In Opensearch (OpenSearch)
- Unnecessarily High Recording Granularity In Aws Config (Config)
- Inactive Cloudwatch Log Group (CloudWatch)

Also in `finops-aws-patterns-other.md`: "CloudWatch metrics in OpenTelemetry format: one enrichment level is free", "Security services: billing mechanics that list prices hide".

### Azure compute (14): `finops-azure-patterns.md`, section "Compute Optimization Patterns"

- Underutilized Azure Reserved Instance Due To Workload Drift (Reservations)
- Oversized Hosting Plan For Azure Functions (Functions)
- Unbounded Scale-Out On The Azure Functions Premium Plan (Functions)
- Missing Scheduled Shutdown For Non Production Azure Virtual Machines (Virtual Machines)
- Orphaned And Overprovisioned Resources In AKS Clusters (AKS)
- Orphaned Kubernetes Resources (AKS)
- Outdated Azure App Service Plan (App Service)
- Outdated Virtual Machine Version In Azure (Virtual Machines)
- Underutilized Azure Virtual Machine (Virtual Machines)
- Inefficient Use Of Photon Engine In Azure Databricks (Databricks)
- Missing Shared Scope Configuration For Azure Reservations (Reservations)
- Suboptimal Architecture Selection For Azure Virtual Machines (Virtual Machines)
- Idle Azure App Service Plan Without Deployed Applications (App Service)
- Inactive And Stopped VM (Virtual Machines)

### Azure storage (16): `finops-azure-patterns.md`, section "Storage Optimization Patterns"

- Archival Blob Container Storing Objects In Non Archival Tiers (Blob Storage)
- High Transaction Cost Due To Misaligned Tier In Azure Blob Storage (Blob Storage)
- High Transaction Cost Due To Misaligned Tier In Azure Files (Files)
- Inactive Blobs In Storage Account (Blob Storage)
- SFTP Feature Enabled On Azure Storage Account Without Usage (Storage Account)
- Missing Performance Plus On Eligible Managed Disks (Managed Disks)
- Outdated And Expensive Premium SSD Disk (Managed Disks)
- Outdated And Expensive Standard SSD Disk (Managed Disks)
- Excessive Retention Of Audit Logs (Blob Storage)
- Overprovisioned Managed Disk For VM Limits (Managed Disks)
- Long Retained Azure Snapshot (Snapshots)
- Inactive And Detached Managed Disk (Managed Disks)
- Inactive Files In Storage Account (Blob Storage)
- Inactive Tables In Storage Account (Table Storage)
- Managed Disk Attached To A Deallocated VM (Managed Disks)
- Managed Disk Attached To A Stopped VM (Managed Disks)

### Azure databases (8): `finops-azure-patterns.md`, section "Databases Optimization Patterns"

- Business Critical Tier On Non Production SQL Instance (SQL)
- Unnecessary Use Of RA-GRS For Azure SQL Backup Storage (SQL)
- Infrequently Accessed Data Stored In Azure Cosmos DB (Cosmos DB)
- Overprovisioned Azure Database For PostgreSQL Flexible Server (Database for PostgreSQL Flexible Server)
- Overprovisioned Compute Tier In Azure SQL Database (SQL)
- Overprovisioned Storage In Azure SQL Elastic Pools Or Managed Instances (SQL)
- Overbilling Due To Tier Switches And Allocation Overlaps In DTU Model (SQL)
- Idle Azure SQL Elastic Pool Without Databases (SQL)

### Azure networking (5): `finops-azure-patterns.md`, section "Networking Optimization Patterns"

- Suboptimal Load Balancer Rule Configuration In Azure Standard Load Balancer (Load Balancer)
- Inactive Azure Load Balancer (Load Balancer)
- Inactive Standard Load Balancer With Unused Frontend IPs (Load Balancer)
- Inactive Web Application Firewall (WAF) (WAF)
- Unassigned Public IP Address (Networking)

### Azure other (7): `finops-azure-patterns.md`, section "Other Optimization Patterns"

- Transactable vs Non-Transactable Confusion In Azure Marketplace (Marketplace)
- Lifecycle Visibility Gaps Inflating Renewal Costs In Azure Marketplace (Marketplace)
- Inefficient Use Of Azure Pipelines (DevOps)
- Polling Triggers Billed When Nothing Runs In Azure Logic Apps (Logic Apps)
- Overly Frequent Querying In Azure Monitor Alerts (Monitor)
- Inefficient Private Link Routing To Azure Databricks (Databricks)
- Suboptimal Table Plan Selection In Log Analytics (Monitor)

### GCP compute (10): `finops-gcp-patterns.md`, section "Compute Optimization Patterns"

- Idle Gke Autopilot Clusters With Always On System Overhead (GKE)
- Excessive Cold Starts In Gcp Cloud Functions (Cloud Functions)
- Missing Scheduled Shutdown For Non Production Compute Engine Instances (Compute Engine)
- Orphaned And Overprovisioned Resources In Gke Clusters (GKE)
- Orphaned Kubernetes Resources (GKE)
- Overprovisioned Memory In Cloud Run Services (Cloud Run)
- Overprovisioned Node Pool In Gke Cluster (GKE)
- Underutilized Gcp Vm Instance (Compute Engine)
- Overprovisioned Memory Allocation In Cloud Run Services (Cloud Run)
- Underutilized Vm Commitments Due To Architectural Drift (Compute Engine)

### GCP storage (3): `finops-gcp-patterns.md`, section "Storage Optimization Patterns"

- Missing Autoclass On Gcs Bucket (GCS)
- Over Retained Exported Object Versions In Gcs Versioning Buckets (GCS)
- Inactive Gcs Bucket (GCS)

### GCP databases (8): `finops-gcp-patterns.md`, section "Databases Optimization Patterns"

- Unnecessary Reset Of Long Term Storage Pricing In Bigquery (BigQuery)
- Idle Cloud Memorystore Redis Instance (Cloud Memorystore)
- Inactive Memorystore Instance (Cloud Memorystore)
- Excessive Shard Count In Gcp Bigtable (BigTable)
- Unoptimized Billing Model For Bigquery Dataset Storage (BigQuery)
- Excessive Data Scanned Due To Unpartitioned Tables In Bigquery (BigQuery)
- Inefficient Use Of Reservations In Bigquery (BigQuery)
- Underutilized Cloud Sql Instance (Cloud SQL)

### GCP networking (2): `finops-gcp-patterns.md`, section "Networking Optimization Patterns"

- Idle Load Balancer (Load Balancers)
- Idle Cloud Nat Gateway Without Active Traffic (Cloud NAT)

### GCP other (3): `finops-gcp-patterns.md`, section "Other Optimization Patterns"

- Excessive Retention Of Logs In Cloud Logging (Cloud Logging)
- Overprovisioned Throughput In Pub Sub Lite (Pub/Sub Lite)
- Billing Account Migration Creating Emergency List Price Purchases In Google Cloud Marketplace (Marketplace)

### OCI compute (1): `finops-oci.md`, section "Compute Optimization Patterns"

- Underutilized Compute Instance (Compute Instances)

### OCI storage (4): `finops-oci.md`, section "Storage Optimization Patterns"

- Inactive Object Storage Bucket (Object Storage)
- Unattached Boot Volume (Block Volume)
- Missing Lifecycle Policy On Object Storage (Object Storage)
- Unattached Block Volume Non Boot (Block Volume)

### OCI networking (1): `finops-oci.md`, section "Networking Optimization Patterns"

- Overprovisioned Load Balancer (Load Balancer)

Also in `finops-oci.md`: "OCI cost data foundations".

---

> *Cloud FinOps Skill by [OptimNow](https://optimnow.io) - licensed under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).*
