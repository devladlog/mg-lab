#!/usr/bin/env bash
# Deletes everything: registry, environment, app, and (if created) the AKS cluster, whose node resource group
# MC_... is deleted with it. Usage: infra/teardown.sh <resource-group> [--aks-only]
set -euo pipefail
RG=${1:?usage: teardown.sh <resource-group> [--aks-only]}
STATE="$HOME/.contoso-orders-containers"
if [ "${2:-}" = "--aks-only" ]; then
  # stop the hourly node charge as soon as the AKS part of the demo is done; Container Apps stays
  # the kubelet's AcrPull assignment has a fixed name (guid of registry + cluster ids): remove it first, or the next
  # deploy-aks.sh in this group fails with RoleAssignmentUpdateNotPermitted (new cluster, new kubelet identity)
  KUBELET=$(az aks show -g "$RG" -n aks-orders-lab --query identityProfile.kubeletidentity.objectId -o tsv 2>/dev/null | tr -d '\r') || true
  if [ -n "$KUBELET" ]; then
    for id in $(az role assignment list --assignee "$KUBELET" --all --query "[?roleDefinitionName=='AcrPull'].id" -o tsv | tr -d '\r'); do
      MSYS_NO_PATHCONV=1 az role assignment delete --ids "$id" -o none   # Git Bash: keep /subscriptions/... as is
    done
  fi
  az aks delete -g "$RG" -n aks-orders-lab --yes --no-wait
  rm -f "$STATE/aks.json" "$STATE/kubeconfig"
  echo "AKS deletion started. Check: az aks list -g $RG -o table"
  exit 0
fi
az group delete --name "$RG" --yes --no-wait
rm -rf "$STATE"
echo "Deletion of $RG started. Check: az group exists --name $RG (the MC_* node group goes with the cluster)"
