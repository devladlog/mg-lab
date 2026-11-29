# ASP.NET Core Performance: Fix N+1, HybridCache, Output Cache

We measure a slow .NET 10 API, remove an N+1 query, add output caching and HybridCache, and measure again: 41 SQL commands become 2, then 0 on a cache hit.

- **Article with the walkthrough and the commands to run it:** https://www.devladlog.com/articles/dotnet/2026-05-19-performance-optimization-complete-guide-2026/
- **Video episode:** https://www.youtube.com/watch?v=tuuUGpjgbWA
- **More episodes:** https://www.devladlog.com/videos/

## What is here

- `deploy/`
- `src/`
- `tests/`

The lab data is fictional (Contoso). Code is provided as shown in the episode, under the licence at the root of this repository.
