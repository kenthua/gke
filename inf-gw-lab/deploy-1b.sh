#!/bin/bash
set -euo pipefail

DEPLOY_TYPE=$(echo "${1:-}" | tr '[:upper:]' '[:lower:]')

if [ "$DEPLOY_TYPE" != "tpu" ] && [ "$DEPLOY_TYPE" != "gpu" ]; then
  DEPLOY_TYPE="gpu"
fi

echo "### Set env"
PROJECT_ID="$(gcloud config get-value project)"
CLUSTER_NAME=vllm-inference
REGION="$(gcloud compute project-info describe \
--format="value(commonInstanceMetadata.items[google-compute-default-region])")"
export PROJECT_ID CLUSTER_NAME REGION

echo "### Get cluster"
gcloud container clusters get-credentials "$CLUSTER_NAME" \
--region "$REGION" \
--project "$PROJECT_ID"

echo "### Create HF secret"
kubectl create secret generic hf-secret \
      --from-literal=hf_api_token="${HF_TOKEN:?HF_TOKEN must be set}" \
      --dry-run=client -o yaml | kubectl apply -f -

echo "### Deploy gemma 3 1b"
if [ "$DEPLOY_TYPE" = "gpu" ]; then
  kubectl apply -f gemma-3-1b.yaml
else
  kubectl apply -f tpu-gemma-3-1b.yaml
fi

echo "### Deploy Gradio"
kubectl apply -f gradio.yaml

echo "### Deploy gateway"
kubectl apply -f gateway.yaml

echo "### Deploy HTTPRoute for gemma 3 1b"
kubectl apply -f hr-gemma-3-1b.yaml

echo "### Deploy body-based routing"
helm install bbr \
  --version v1.3.1 \
  --set provider.name=gke \
  --set inferenceGateway.name=vllm-xlb \
oci://registry.k8s.io/gateway-api-inference-extension/charts/body-based-routing


echo "### Deploy Inference Pool for gemma 3 1b"
INFERENCE_POOL=vllm-gemma-3-1b
helm install ${INFERENCE_POOL} \
  --dependency-update \
  --set inferencePool.modelServers.matchLabels.app=vllm-gemma-3-1b \
  --set provider.name=gke \
  --version v1.3.1 \
  oci://registry.k8s.io/gateway-api-inference-extension/charts/inferencepool \
  -f epp-values.yaml

echo "### Deploy Inference Objective for gemma 3 1b"
kubectl apply -f io-gemma-3-1b.yaml


# vLLM
# https://console.cloud.google.com/monitoring/dashboards/integration/vllm.vllm-prometheus-2
# IGW
# https://console.cloud.google.com/monitoring/dashboards/integration/gateway-api-inference-extension.inference-extension-prometheus-2
