# ALM checklist (AB-410 episode 2)

## The strategy in five lines

- [ ] One meaningful publisher and prefix, created before the first component (names can't change afterwards).
- [ ] Unmanaged solutions in development only; managed everywhere else (test, acceptance, production).
- [ ] Environment variables for values and connection references for connections, so nothing is edited after import.
- [ ] A version on every export, and the unmanaged export in source control: it is your source.
- [ ] Pipelines once the target environments are managed environments.

## Never in the default solution

- [ ] Build inside your solution, or set a preferred solution so components created elsewhere land in it.
- [ ] The default solution gives components the default publisher's prefix and can't be exported.
- [ ] Never import an unmanaged solution into test or production.
- [ ] A managed solution can't be imported into the environment that holds its unmanaged source: testing a managed solution needs a second environment.

## Before each export

- [ ] Publish all changes.
- [ ] Run the solution checker (optional).
- [ ] Raise the version (episode 2: 1.0.0.1).
- [ ] Export as **managed** for test and production; keep the unmanaged export too.

## At each import (no pipeline yet)

- [ ] Choose a connection in the target for every connection reference.
- [ ] Enter a value in the target for every environment variable (episode 2: Approval threshold 75000 in TEST, default 50000).
- [ ] After import, the solution shows as managed, with the version you exported, and its components can't be edited there.
