#!/usr/bin/env bash
set -euo pipefail

#
# Auto Chief AI - Vast.ai GPU Node Provisioning Script
#
# This script is a reference implementation for:
#   - Renting a GPU node from Vast.ai via API.
#   - Installing K3s (lightweight Kubernetes) on the node.
#   - Installing the NVIDIA GPU Operator.
#   - Joining the node to the Auto Chief cluster.
#
# NOTE:
# - This script is intentionally conservative and should be reviewed
#   before use in production.
# - It assumes you have ssh key-based access to the Vast.ai instance.
#

VAST_API_KEY="${VAST_API_KEY:-}"
SSH_KEY_PATH="${SSH_KEY_PATH:-$HOME/.ssh/id_rsa}"
CLUSTER_NAME="${CLUSTER_NAME:-autochief}"

if [[ -z "${VAST_API_KEY}" ]]; then
  echo "ERROR: VAST_API_KEY is not set."
  echo "Export VAST_API_KEY and re-run this script."
  exit 1
fi

if [[ ! -f "${SSH_KEY_PATH}" ]]; then
  echo "ERROR: SSH key not found at ${SSH_KEY_PATH}."
  exit 1
fi

echo "[1/4] Requesting Vast.ai offer (placeholder)"
echo "      In a real implementation, this step would:"
echo "      - Query 'https://vast.ai/api/v0/bundles/'"
echo "      - Filter for an RTX 4090 (or similar)"
echo "      - Create a rental and retrieve the SSH endpoint."

VAST_SSH_HOST="${VAST_SSH_HOST:-gpu-node.example.com}"

echo "[2/4] Installing K3s on GPU node ${VAST_SSH_HOST}"
ssh -o StrictHostKeyChecking=no -i "${SSH_KEY_PATH}" "root@${VAST_SSH_HOST}" <<'REMOTE_EOF'
set -euo pipefail

if ! command -v k3s >/dev/null 2>&1; then
  curl -sfL https://get.k3s.io | INSTALL_K3S_EXEC="server --cluster-init" sh -
fi

echo "K3s installed. Kubeconfig at /etc/rancher/k3s/k3s.yaml"
REMOTE_EOF

echo "[3/4] Installing NVIDIA GPU Operator (placeholder)"
echo "      On the GPU node, you would typically run:"
echo "        kubectl apply -f https://github.com/NVIDIA/gpu-operator/raw/main/deployments/gpu-operator.yaml"

echo "[4/4] Join node to Auto Chief cluster"
echo "      For multi-node clusters, additional workers would be joined"
echo "      using the K3s token from the first node."

echo "Provisioning script completed. Please refine this script with your"
echo "exact Vast.ai API calls and security requirements."

