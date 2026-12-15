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