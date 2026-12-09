---
name: aws-gpu-instance-oversized
scope: aws
service: AWS EC2
waste_category: overprovisioned
confidence: likely
questions:
  - "Our GPU utilisation is under 30%. Which smaller instance would do?"
  - "Are we paying for an A100 when a smaller GPU would serve the model?"
  - "How do we rightsize a GPU instance without breaking the latency SLA?"
  - "Which GPU metrics tell us an instance is oversized?"
  - "Nos GPU sont utilisés à moins de 30 % : quelle instance plus petite choisir ?"
---

# AWS Oversized GPU Instance

## Problem

GPU instances are the most expensive on-demand SKUs in EC2. At us-east-1
on-demand list rates read in November 2026, a `g5.xlarge` (A10G, 24 GB) is
~$1.00/hour ~= $730/month; a `g5.12xlarge` (4 x A10G) is ~$5.67/hour ~=
$4,140/month; a `p4d.24xlarge` (8 x A100 40 GB) is ~$21.96/hour ~=
$16,030/month. Picking an instance with more GPU compute
and memory than the workload uses is one of the highest-dollar waste
patterns in AWS - and one of the hardest to spot, because the basic
GPU-utilisation metric most teams reach for (`nvidia-smi`'s `GPU-Util`,
surfaced by the CloudWatch agent as `nvidia_smi_utilization_gpu`) reports
whether the GPU did anything in the interval, not how much of its compute
capacity was used (see
[finops-for-ai.md](../references/finops-for-ai.md), section on GPU
telemetry). The rates are illustrative; verify against live pricing before
quoting.

## Symptoms

- `nvidia_smi_utilization_gpu` < 30% over a 14-day window (CloudWatch agent,
  `CWAgent` namespace - EC2 publishes no GPU metrics natively)
- `nvidia_smi_utilization_memory` < 40% over the same window
- The model's loaded weights fit in well under half of the GPU memory
- Model latency p95 is far below the SLA (room to move to a smaller GPU
  without violating user-facing budgets)
- The instance was picked because "we always use g5.12xlarge for ML" or
  "the model file is large" rather than from measurement

## Detection

Two-tier signal: cheap (CloudWatch) for triage, expensive (DCGM) for the
real decision.

CloudWatch quick scan. **Prerequisite:** EC2 publishes no GPU metrics of its
own - `AWS/EC2` has no `GPUUtilization`. GPU telemetry on EC2 requires the
CloudWatch agent configured with its NVIDIA GPU section, which publishes
`nvidia_smi_*` metrics into the `CWAgent` namespace. If the command below
returns no datapoints, the agent is not collecting GPU metrics on that
instance; that is the first thing to fix, not evidence the GPU is idle.

```
aws cloudwatch get-metric-statistics \
  --namespace CWAgent \
  --metric-name nvidia_smi_utilization_gpu \
  --dimensions Name=InstanceId,Value=<id> \
  --start-time $(date -u -d '14 days ago' +%Y-%m-%dT%H:%M:%SZ) \
  --end-time   $(date -u +%Y-%m-%dT%H:%M:%SZ) \
  --period 3600 --statistics Average,Maximum
```

Confirm the metric exists before trusting an empty result:

```
aws cloudwatch list-metrics --namespace CWAgent \
  --metric-name nvidia_smi_utilization_gpu \
  --dimensions Name=InstanceId,Value=<id>
```

Note: `nvidia_smi_utilization_gpu` is the `nvidia-smi` `GPU-Util` figure and
overestimates real compute usage for the reason described above. Treat any
value < 30% as "investigate further", not "definitely oversized".

The same agent data feeds AWS Compute Optimizer, which analyses
`nvidia_smi_utilization_gpu`, `nvidia_smi_memory_used` and the encoder
metrics on EC2 GPU instances, but only when the `CWAgent` namespace carries
the `InstanceId` and `index` dimensions. A missing or renamed dimension
leaves the instance with no GPU analysis. Its recommendation is a triage
signal with the same GPU-Util caveat, not a substitute for the DCGM tier
below ([EC2 instance metrics](https://docs.aws.amazon.com/compute-optimizer/latest/ug/ec2-metrics-analyzed.html),
read 9 December 2026).

(On SageMaker the equivalent metric *is* native: `GPUUtilization` in the
`/aws/sagemaker/Endpoints` namespace. That is a different playbook - see
`aws-sagemaker-idle-endpoint.md`.)

DCGM (deploy DCGM Exporter on the instance via SSM or Helm) gives the
honest answer:

| Metric | Threshold for "oversized" |
|---|---|
| `DCGM_FI_PROF_GR_ENGINE_ACTIVE` | < 20% over 14 days |
| `DCGM_FI_PROF_SM_ACTIVE` | < 25% over 14 days |
| `DCGM_FI_PROF_PIPE_TENSOR_ACTIVE` | < 15% for ML inference workloads |
| `DCGM_FI_DEV_FB_USED` | < 40% of total frame buffer |

If three of the four are below threshold, the instance is a strong
rightsize candidate.

## Fix

1. **Identify the target instance type.** Smaller in the same family
   first (`g5.12xlarge` → `g5.4xlarge` → `g5.xlarge`), then cross-family
   if memory or compute profile changes (G5 → G6 for L4 efficiency; P4d →
   G5 if A100 perf is overkill; G5 → Inf2 if model is supported on AWS
   Neuron). Below one full GPU, the fractional G6 sizes split an NVIDIA L4:
   `g6f.large` and `g6f.xlarge` carry 1/8 (3 GB), `g6f.2xlarge` 1/4 (6 GB),
   `g6f.4xlarge` and `gr6f.4xlarge` 1/2 (12 GB), for inference or graphics
   that do not fill an L4. They run the NVIDIA GRID driver only (no Tesla or
   gaming driver), so an AMI built on the Tesla driver has to be rebuilt
   before the move. For graphics workstations, the GRID virtual workstation
   licence and the Amazon DCV remote display are included on EC2 at no extra
   charge, where both are paid for on premises: leave them out of a cloud
   versus on-premises workstation comparison and the cloud side looks dearer
   ([EC2 G6](https://aws.amazon.com/ec2/instance-types/g6/),
   [NVIDIA drivers by instance type](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/install-nvidia-driver.html),
   [GRID drivers](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/nvidia-GRID-driver.html),
   [Amazon DCV](https://docs.aws.amazon.com/dcv/latest/adminguide/what-is-dcv.html),
   read 12 November 2026).
2. **Benchmark on the target.** Run the production workload (same model,
   same batch size, same load pattern) on the target instance for 24-48
   hours. Compare `ModelLatency` p50/p95/p99 and `ThroughputPerInstance`.
3. **Validate peak.** Average utilisation hides bursts. Replay peak hour
   traffic against the candidate; check that latency stays inside SLA at
   2x peak.
4. **Validate memory.** Confirm the model + activations + KV cache (for
   LLMs) fits within the target's frame buffer with 20% headroom for
   request-size variability.
5. **Cut over incrementally** so a regression is reversible: shift a fraction
   of the fleet (or of the load-balancer target weights) to the new instance
   type, 10% → 50% → 100%, holding at each step long enough to see a full
   traffic cycle. Keep the old capacity until the last step completes.
   (If the workload is behind a SageMaker endpoint rather than raw EC2, the
   equivalent is an `InitialVariantWeight` ramp across production variants -
   see `aws-sagemaker-idle-endpoint.md`.)

## Anti-pattern

- Rightsizing on **average** utilisation only. Models with batch jobs,
  monthly retraining, or end-of-quarter spikes will look oversized for 28
  days then break on day 29.
- Trusting `GPU-Util` (`nvidia_smi_utilization_gpu` / `nvidia-smi`) without DCGM
  cross-check. The metric is a "did the GPU do anything" boolean dressed
  up as a percentage - a workload touching 1 SM out of 132 on an H100 SXM
  (114 on the PCIe part) reports `GPU-Util: 100%`.
- Picking a smaller instance whose frame buffer is too small for the
  model. Always size on memory first, compute second.
- Forgetting that lower-tier GPUs may need a different software stack
  (CUDA version, driver, framework backend) - test the full stack, not
  just the model file.

## See also

- `references/finops-for-ai.md` - "GPU utilisation is misleading" section
  on DCGM metrics
- `playbooks/aws-multi-gpu-underutilized.md` - related pattern when only
  one of several GPUs is doing work
- `playbooks/aws-gpu-for-cpu-bound-workload.md` - when the GPU is so idle
  the right move is to leave GPU entirely
- `playbooks/aws-outdated-gpu-generation.md` - related modernisation move
- `references/finops-waste-detection-playbooks.md` - Category 7 (AI/ML
  inefficiency) taxonomy

---

> *Cloud FinOps Playbook by [OptimNow](https://optimnow.io) - licensed under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).*
