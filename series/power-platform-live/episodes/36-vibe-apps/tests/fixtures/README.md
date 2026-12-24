# Fixtures for migrate_check.py (PPL-36, PPL-41)

Fictional, hand-written stand-ins: no real Power Apps Vibe or App Builder export was available in the lab (Vibe was
never offered in the lab's region). They only have the parts Microsoft Learn names: an `apps/<app name>/` folder with
`power.config.json` (`environmentId`, `connectionReferences`, `databaseReferences`), a `package.json`, and source
files. The environment id is an all-zero placeholder, not a real id.

- `vibe-source-good/`: what a clean source looks like.
- `vibe-source-bad/`: a default-environment id, `node_modules/` and `dist/` left in, images on the Vibe CDN hosts.
- `prompts/bad-migration.txt`: a migration prompt that breaks every rule the checker knows.
