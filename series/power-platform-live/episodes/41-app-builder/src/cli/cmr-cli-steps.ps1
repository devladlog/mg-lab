# PPL-41: the developer path to Copilot Managed Runtime, from Microsoft Learn (Copilot Managed Runtime SDK
# quickstart). NOT run in the episode: app creation with the CLI is off by default (Power Platform admin center >
# Copilot > Settings > Managed apps): an admin turns it on for an environment or an environment group.
npm install -g @microsoft/cmr-cli          # the ms command
ms auth login                              # once per machine, Microsoft Entra sign-in in the browser
ms app create demo-signups --display-name "Demo Sign-ups" --environment-id <environment id>   # optional: not the personal environment
npm install
ms app dev                                 # Local Play URL; running locally needs Power Apps Premium or a runtime policy
ms connector list --search sharepoint --only-allowed
ms app add data-source --connector <connector>   # pick the connection, the site and the list
git add . ; git commit -m "first pass" ; git push   # the platform-managed repository
ms app play --mode preview                 # the platform builds the pushed commit
ms app deploy                              # live
