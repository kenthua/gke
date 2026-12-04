#!/usr/bin/env bash
set -euo pipefail

export PROJECT_ID="${PROJECT_ID:?PROJECT_ID must be set}"
export CC_SA=cc-cnrm-system
export CLUSTER_NAME=release-k8s
export CLUSTER_LOCATION=us-central1-c
export NAMESPACE="${PROJECT_ID}"

## cc tool
# https://cloud.google.com/config-connector/docs/how-to/import-export/overview#installing-config-connector
gsutil cp gs://cnrm/latest/cli.tar.gz .
tar zxf cli.tar.gz
chmod 755 linux/amd64/config-connector
mv linux/amd64/config-connector ~/.local/bin
gcloud services enable cloudasset.googleapis.com


gcloud container clusters create "${CLUSTER_NAME}" \
    --release-channel regular \
    --addons ConfigConnector \
    --workload-pool="${PROJECT_ID}.svc.id.goog" \
    --enable-stackdriver-kubernetes \
    --zone "${CLUSTER_LOCATION}"

gcloud container node-pools update default-pool --workload-metadata=GKE_METADATA \
  --cluster "${CLUSTER_NAME}" \
  --zone "${CLUSTER_LOCATION}"

gcloud container clusters update "${CLUSTER_NAME}" \
  --update-addons ConfigConnector=ENABLED \
  --zone "${CLUSTER_LOCATION}"

# iam
gcloud iam service-accounts create cc-cnrm-system

gcloud projects add-iam-policy-binding "${PROJECT_ID}" \
    --member="serviceAccount:${CC_SA}@${PROJECT_ID}.iam.gserviceaccount.com" \
    --role="roles/owner"

gcloud iam service-accounts add-iam-policy-binding \
  "${CC_SA}@${PROJECT_ID}.iam.gserviceaccount.com" \
    --member="serviceAccount:${PROJECT_ID}.svc.id.goog[cnrm-system/cnrm-controller-manager]" \
    --role="roles/iam.workloadIdentityUser"

# install CC resource
cat <<EOF > configconnector.yaml
apiVersion: core.cnrm.cloud.google.com/v1beta1
kind: ConfigConnector
metadata:
  # the name is restricted to ensure that there is only one
  # ConfigConnector resource installed in your cluster
  name: configconnector.core.cnrm.cloud.google.com
spec:
  mode: cluster
  googleServiceAccount: "${CC_SA}@${PROJECT_ID}.iam.gserviceaccount.com"
EOF
kubectl apply -f configconnector.yaml

# prepare resource namespace
kubectl create namespace "${NAMESPACE}"
kubectl annotate namespace \
  "${NAMESPACE}" \
  "cnrm.cloud.google.com/project-id=${PROJECT_ID}"

# Resources
# https://github.com/GoogleCloudPlatform/k8s-config-connector
# https://cloud.google.com/config-connector/docs/reference/resource-docs/container/containercluster
kubectl apply -f resources/p1/vpc.yaml -n "${NAMESPACE}"
kubectl apply -f resources/p1/gke-cluster.yaml -n "${NAMESPACE}"
kubectl apply -f resources/p1/gke-nodepool.yaml -n "${NAMESPACE}"


export PROJECT_ID_2="${PROJECT_ID_2:?PROJECT_ID_2 must be set}"
export NAMESPACE_2="${PROJECT_ID_2}"
kubectl create namespace "${NAMESPACE_2}"
kubectl annotate namespace \
  "${NAMESPACE_2}" \
  "cnrm.cloud.google.com/project-id=${PROJECT_ID_2}"

# Resources
# https://github.com/GoogleCloudPlatform/k8s-config-connector
# https://cloud.google.com/config-connector/docs/reference/resource-docs/container/containercluster
kubectl apply -f resources/p2/vpc.yaml -n "${NAMESPACE_2}"
kubectl apply -f resources/p2/gke-cluster.yaml -n "${NAMESPACE_2}"
kubectl apply -f resources/p2/gke-nodepool.yaml -n "${NAMESPACE_2}"


export PROJECT_ID_3="${PROJECT_ID_3:?PROJECT_ID_3 must be set}"
export NAMESPACE_3="${PROJECT_ID_3}"
kubectl create namespace "${NAMESPACE_3}"
kubectl annotate namespace \
  "${NAMESPACE_3}" \
  "cnrm.cloud.google.com/project-id=${PROJECT_ID_3}"


# cleanup
kustomize build | kubectl delete -n "${NAMESPACE_3}" -f -

kubectl delete -f resources/p1/gke-nodepool.yaml -n "${NAMESPACE}"
kubectl delete -f resources/p1/gke-cluster.yaml -n "${NAMESPACE}"
kubectl delete -f resources/p2/gke-nodepool.yaml -n "${NAMESPACE_2}"
kubectl delete -f resources/p2/gke-cluster.yaml -n "${NAMESPACE_2}"
kubectl delete -f resources/p1/vpc.yaml -n "${NAMESPACE}"
kubectl delete -f resources/p2/vpc.yaml -n "${NAMESPACE_2}"

