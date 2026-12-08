# Sample bill (synthetic)

Synthetic data for trying the `bill-review` skill. Fernhill Logistics Ltd does not exist,
and every amount is invented: the figures illustrate typical patterns and do not reflect
any provider's current prices. Do not quote them as prices.

- Format: FOCUS 1.2 column names, a subset of the columns
- Provider: AWS, one region (eu-west-1) plus CloudFront
- Billing period: 1 to 30 November 2026, currency USD
- Accounts: masked to names (`SubAccountName`); no account number or resource ID

| SubAccountName | ServiceName | ChargeCategory | PricingCategory | CommitmentDiscountStatus | ChargeDescription | ConsumedQuantity | ConsumedUnit | BilledCost | EffectiveCost | Tags |
|---|---|---|---|---|---|---|---|---|---|---|
| fernhill-prod | Amazon Elastic Compute Cloud | Usage | Committed | Used | m6i.2xlarge Linux, eu-west-1, covered by Compute Savings Plan | 8,760 | Hours | 0.00 | 3,203.00 | env=prod; team=platform |
| fernhill-prod | Amazon Elastic Compute Cloud | Purchase | Committed |  | Compute Savings Plan, 1 year, No Upfront, 4.39 USD per hour, term ends 2027-01-14 | 730 | Hours | 3,204.70 | 0.00 |  |
| fernhill-prod | Amazon Elastic Compute Cloud | Usage | Standard |  | m6i.2xlarge Linux on demand, eu-west-1 | 10,950 | Hours | 4,686.60 | 4,686.60 | env=prod; team=platform |
| fernhill-prod | Amazon Elastic Compute Cloud | Usage | Standard |  | c6i.4xlarge Linux on demand, eu-west-1 | 5,840 | Hours | 4,800.48 | 4,800.48 | env=prod; team=checkout |
| fernhill-prod | Amazon Elastic Compute Cloud | Usage | Standard |  | EBS gp3 storage, eu-west-1 | 38,000 | GB-Mo | 3,344.00 | 3,344.00 | env=prod; team=platform |
| fernhill-prod | Amazon Elastic Compute Cloud | Usage | Standard |  | EBS snapshot storage, eu-west-1 | 21,000 | GB-Mo | 1,050.00 | 1,050.00 |  |
| fernhill-prod | Amazon Elastic Compute Cloud | Usage | Standard |  | NAT gateway data processed, eu-west-1 | 54,000 | GB | 2,430.00 | 2,430.00 | env=prod; team=platform |
| fernhill-prod | Amazon Elastic Compute Cloud | Usage | Standard |  | NAT gateway hours, 3 gateways, eu-west-1 | 2,190 | Hours | 105.12 | 105.12 | env=prod; team=platform |
| fernhill-prod | Amazon Simple Storage Service | Usage | Standard |  | S3 Standard storage, eu-west-1 | 120,000 | GB-Mo | 2,760.00 | 2,760.00 | env=prod; team=platform |
| fernhill-prod | Amazon Simple Storage Service | Usage | Standard |  | S3 GET requests, eu-west-1 | 410,000,000 | Requests | 164.00 | 164.00 | env=prod; team=platform |
| fernhill-prod | Amazon Simple Storage Service | Usage | Standard |  | S3 PUT, COPY and POST requests, eu-west-1 | 38,000,000 | Requests | 190.00 | 190.00 | env=prod; team=platform |
| fernhill-prod | AWS Data Transfer | Usage | Standard |  | Data transfer out to the internet, eu-west-1 | 18,000 | GB | 1,530.00 | 1,530.00 | env=prod; team=checkout |
| fernhill-prod | AWS Data Transfer | Usage | Standard |  | Data transfer between Availability Zones, eu-west-1 | 32,000 | GB | 640.00 | 640.00 |  |
| fernhill-prod | Amazon Relational Database Service | Usage | Standard |  | db.r6g.2xlarge PostgreSQL Multi-AZ on demand, 2 instances | 1,460 | Hours | 3,679.20 | 3,679.20 | env=prod; team=checkout |
| fernhill-prod | Amazon Relational Database Service | Usage | Standard |  | RDS gp3 storage, Multi-AZ | 4,000 | GB-Mo | 920.00 | 920.00 | env=prod; team=checkout |
| fernhill-prod | Amazon ElastiCache | Usage | Standard |  | cache.r6g.large on demand, 2 nodes | 1,460 | Hours | 365.00 | 365.00 | env=prod; team=checkout |
| fernhill-prod | Elastic Load Balancing | Usage | Standard |  | Application Load Balancer hours, 6 load balancers | 4,380 | Hours | 98.55 | 98.55 | env=prod; team=platform |
| fernhill-prod | Amazon CloudFront | Usage | Standard |  | Data transfer out to the internet, Europe | 22,000 | GB | 1,870.00 | 1,870.00 | env=prod; team=checkout |
| fernhill-staging | Amazon Elastic Compute Cloud | Usage | Standard |  | m6i.xlarge Linux on demand, eu-west-1 | 2,920 | Hours | 624.88 | 624.88 | env=staging; team=platform |
| fernhill-staging | Amazon Relational Database Service | Usage | Standard |  | db.r6g.large PostgreSQL single-AZ on demand | 730 | Hours | 192.72 | 192.72 | env=staging; team=checkout |
| fernhill-dev | Amazon Elastic Compute Cloud | Usage | Standard |  | t3.large Linux on demand, eu-west-1 | 4,380 | Hours | 364.42 | 364.42 | env=dev |
| fernhill-dev | Amazon Elastic Compute Cloud | Usage | Standard |  | EBS gp2 storage, eu-west-1 | 3,000 | GB-Mo | 330.00 | 330.00 | env=dev |
| fernhill-datasci | Amazon SageMaker | Usage | Standard |  | Notebook instance ml.g5.2xlarge, 4 instances | 2,920 | Hours | 4,438.40 | 4,438.40 | env=dev; team=data-science |
| fernhill-datasci | Amazon SageMaker | Usage | Standard |  | Notebook instance ml.t3.medium, 6 instances | 4,380 | Hours | 219.00 | 219.00 | env=dev; team=data-science |
| fernhill-datasci | Amazon SageMaker | Usage | Standard |  | Training jobs ml.g5.12xlarge | 46 | Hours | 325.00 | 325.00 | env=dev; team=data-science |
| fernhill-datasci | Amazon Simple Storage Service | Usage | Standard |  | S3 Standard storage, eu-west-1 | 30,000 | GB-Mo | 690.00 | 690.00 | team=data-science |
| fernhill-shared | Amazon CloudWatch | Usage | Standard |  | Log data ingested, eu-west-1 | 2,600 | GB | 1,300.00 | 1,300.00 |  |
| fernhill-shared | AWS Key Management Service | Usage | Standard |  | Customer managed keys and requests | 1 | Month | 110.00 | 110.00 |  |
| fernhill-shared | AWS Support (Business) | Usage | Standard |  | Business support plan | 1 | Month | 2,214.00 | 2,214.00 |  |
| fernhill-shared | AWS Config | Usage | Standard |  | Configuration items recorded | 95,000 | Items | 285.00 | 285.00 |  |

---

> *Part of the Cloud FinOps Skill by OptimNow - licensed under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).*
