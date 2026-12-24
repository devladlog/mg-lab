# An Offline-First .NET MAUI Client, Tested Without an Emulator

We design a .NET MAUI app with an offline outbox, keep the logic in a plain net10.0 library, and test it and the real XAML pages without an emulator.

- **Article with the walkthrough and the commands to run it:** https://www.devladlog.com/articles/dotnet/2026-04-27-net-maui-cross-platform-apps-complete-guide-2026/
- **More episodes:** https://www.devladlog.com/videos/

## What is here

- `deploy/`
- `src/`
- `tests/`

Restoring `src/Contoso.Mobile` needs the .NET MAUI workload (`dotnet workload install maui`); `src/Contoso.Mobile.Core` and the tests restore without it.

The lab data is fictional (Contoso). Code is provided as shown in the episode, under the licence at the root of this repository.
