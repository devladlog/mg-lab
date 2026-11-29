#!/usr/bin/env bash
# The same 1.0.0 image on AKS (Free tier, one node). Run AFTER deploy-aca.sh (it reuses the registry).
# Needs: az, kubectl (az aks install-cli). Usage: infra/deploy-aks.sh <resource-group>
# NODE_VM_SIZE=<size> picks another 4-vCPU node size when the subscription has no quota for Standard_D4as_v6.
set -euo pipefail
RG=${1:?usage: deploy-aks.sh <resource-group>}
HERE=$(cd "$(dirname "$0")" && pwd)
STATE="$HOME/.contoso-orders-containers"
out() { python3 -c 'import json,sys;print(json.load(open(sys.argv[1]))[sys.argv[2]]["value"])' "$STATE/$1.json" "$2"; }
export ACR_NAME; ACR_NAME=$(out aca acrName)
LOGIN=$(out aca acrLoginServer)
export NODE_VM_SIZE=${NODE_VM_SIZE:-Standard_D4as_v6}   # aks.bicepparam reads it

# AKS builds the node's VM scale set, load balancer and public IPs itself: a fresh subscription needs those providers too
for ns in Microsoft.ContainerService Microsoft.Compute Microsoft.Network; do
  az provider register --namespace "$ns" --wait --only-show-errors
done
# the node needs 4 vCPUs of its size's quota family in the group's region: stop early instead of failing mid-deployment
REGION=$(az group show -n "$RG" --query location -o tsv) || true
FAMILY=$(az vm list-skus -l "$REGION" --size "$NODE_VM_SIZE" --resource-type virtualMachines --query "[?name=='$NODE_VM_SIZE'] | [0].family" -o tsv) || true
# tr -d: the Azure CLI ends lines with CRLF on Windows
read -r USED LIMIT < <(az vm list-usage -l "$REGION" --query "[?name.value=='$FAMILY'].[currentValue,limit]" -o tsv | tr -d '\r') || true
echo "$FAMILY vCPU quota in $REGION: $USED of $LIMIT used"
[ $(( ${LIMIT:-0} - ${USED:-0} )) -ge 4 ] || { echo "Not enough $FAMILY vCPU quota for $NODE_VM_SIZE (needs 4)" >&2; exit 1; }

echo "== AKS cluster (about 5-10 minutes); the clock for the node starts now"
az deployment group create -g "$RG" -n aks --parameters "$HERE/aks.bicepparam" --query properties.outputs -o json > "$STATE/aks.json"
CLUSTER=$(out aks clusterName)
# --only-show-errors: the "Merged ... in <path>" line would print the home folder
az aks get-credentials -g "$RG" -n "$CLUSTER" --overwrite-existing --file "$STATE/kubeconfig" --only-show-errors
export KUBECONFIG="$STATE/kubeconfig"

echo "== manifests (server-side dry run first)"
RENDERED=$(mktemp -d); trap 'rm -rf "$RENDERED"' EXIT
for f in "$HERE"/../k8s/*.yaml; do
  sed -e "s|ACR_LOGIN_SERVER|$LOGIN|" -e "s|IMAGE_TAG|1.0.0|" "$f" > "$RENDERED/$(basename "$f")"
done
kubectl apply --dry-run=server -f "$RENDERED"
kubectl apply -f "$RENDERED"
kubectl rollout status deployment/orders-api --timeout=180s

for i in $(seq 1 30); do
  IP=$(kubectl get service orders-api -o jsonpath='{.status.loadBalancer.ingress[0].ip}')
  [ -n "$IP" ] && break; sleep 10
done
# no -o wide: its extra columns (OS image, kernel, runtime) are wider than a recorded terminal
kubectl get nodes,pods,svc,hpa
curl -fsS "http://$IP/" | python3 -m json.tool
