# AKS, Dapr and KEDA: a Service Bus worker that scales from zero

We build a .NET worker on AKS that Dapr feeds from a Service Bus topic and KEDA scales from 0 to 10 pods, with workload identity and no secrets.

- **Article with the walkthrough and the commands to run it:** https://www.devladlog.com/articles/deep-dive/2026-11-29-cloud-native-platform-aks-dapr-keda-in-practice/
- **More episodes:** https://www.devladlog.com/videos/

## What is here

- `deploy/`
- `infra/`
- `scripts/`
- `src/`
- `tests/`

The lab data is fictional (Contoso). Code is provided as shown in the episode, under the licence at the root of this repository.
