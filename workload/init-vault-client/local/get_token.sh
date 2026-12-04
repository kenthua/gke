# shellcheck shell=bash
# Sourced script: do not enable set -e
# shellcheck source=vault.env
source vault.env
VAULT_TOKEN=$(gsutil cat "gs://${GCS_BUCKET_NAME}/root-token.enc" | \
  base64 -d | \
  gcloud kms decrypt \
    --project "${PROJECT_ID}" \
    --location global \
    --keyring vault \
    --key vault-init \
    --ciphertext-file - \
    --plaintext-file -
)
export VAULT_TOKEN
