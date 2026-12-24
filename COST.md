# Azure Deployment Cost Comparison

## Option 1: Azure Kubernetes Service (AKS)

Region: West US  
Nodes: 2 Linux D2 v3 virtual machines  
Usage: 730 hours per month  
Load Balancer: Standard  
Monitoring: 1 GB of analytics logs per day  

| Component | Monthly Cost |
|---|---:|
| AKS Nodes | $170.82 |
| Load Balancer | $23.25 |
| Azure Monitor | $74.75 |
| **Total** | **$268.82** |

## Option 2: Azure Container Apps

Region: West US  
Plan: Consumption  
Monthly requests: 1 million  
Minimum replicas: 0 (scale to zero)  

| Component | Monthly Cost |
|---|---:|
| Requests and compute within free allowance | $0.00 |
| **Estimated Total** | **$0.00** |

## Comparison and Recommendation

AKS provides greater control over Kubernetes deployments but has higher monthly costs because its nodes run continuously.

Azure Container Apps is more cost-effective for small workloads because it can scale to zero when there is no traffic.

For our churn prediction API, Azure Container Apps is the more economical option under the estimated workload.

## Source

Microsoft Azure Pricing Calculator:  
https://azure.microsoft.com/en-us/pricing/calculator/

Estimates calculated on December 15, 2026. Actual costs depend on resource usage and additional services.

## Lab 6 - LLM Serving and Cost

Model: qwen2.5:3b
Backend: Ollama (CPU)
Environment: GitHub Codespaces

### Benchmark Results

| Environment | Concurrency | Median TTFT (s) | Worst TTFT (s) | Tokens/s |
|---|---:|---:|---:|---:|
| Local Docker Compose | 1 | 0.21 | 0.24 | 4.8 |
| Local Docker Compose | 4 | 36.71 | 37.06 | 5.4 |
| Local GHCR Container | 1 | 0.22 | 0.25 | 4.6 |
| Local GHCR Container | 4 | 39.04 | 39.43 | 5.1 |

### Monitoring

Prometheus and Grafana collect real LLM gateway metrics.

Observed sample request:
- Input tokens: 39
- Output tokens: 31
- Total tokens: 70
- Request latency: 148.97 seconds

### Cost Considerations

Local inference does not incur a separate per-token API fee.
However, compute, storage and electricity may incur costs.

Azure Container Apps supports scale-to-zero, which can reduce
idle compute costs.

Cost per million generated tokens can be estimated as:

Cost = hourly compute cost * 1000000 / (tokens_per_second * 3600)

Azure deployment and cloud benchmarking were not performed.
Actual Azure cost per million tokens was therefore not measured.

Concurrency increases waiting time on resource-constrained CPUs.
Monitoring token usage and latency helps evaluate the trade-off
between inference performance and infrastructure cost.

### Azure Container Apps Cost Estimate

Source: Microsoft Azure Pricing Calculator
Date: December 24, 2026
Region: West US
Plan: Consumption (Pay as you go)

Configuration:
- CPU: 2 vCPUs
- Memory: 4 GiB
- Minimum replicas: 0
- Monthly requests: 10,000
- Concurrent requests: 1
- Execution time per request: 149 seconds

Estimated monthly cost: $84.00

Active compute pricing:
- CPU: $0.000024 per vCPU-second
- Memory: $0.000003 per GiB-second

Active compute cost per second:
(2 * 0.000024) + (4 * 0.000003) = $0.000060

Active compute cost per hour: $0.216

| Concurrency | Local tokens/s | Estimated cost per 1M generated tokens |
|---|---:|---:|
| 1 | 4.6 | $13.04 |
| 4 | 5.1 | $11.76 |

These per-token estimates exclude free allowances and additional
service charges. They use Azure pricing and locally measured
throughput, not measured Azure inference performance.

Pricing source:
https://azure.microsoft.com/en-us/pricing/calculator/
