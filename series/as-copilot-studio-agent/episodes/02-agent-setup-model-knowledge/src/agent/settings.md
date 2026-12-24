# Contoso Vendor Desk: the settings of episode 2

All values are fictional. Copy them from here instead of typing them from memory.

## Agent details (before the first save)

| Setting | Value |
|---|---|
| Name | Contoso Vendor Desk |
| Schema name | Leave empty: it's generated from the name at the first save |
| Solution | Your lab solution. The [lab script](../../../../lab/) creates *Contoso Vendor Desk Lab* |
| Primary language | English (United Kingdom) |

## Instructions

1. Type this one line first, to see the typed way: `You answer Contoso employees' questions about vendors.`
2. Then upload [`instructions.md`](instructions.md) from this folder. It replaces the typed line.

## Greeting & prompts

- Greeting message: `Hello, I'm Contoso Vendor Desk. Ask me about vendor onboarding, approvals, payments, security and renewals.`
- Suggested prompts, in this order:
  1. `Who approves a vendor that costs 12,000 euros a year?`
  2. `When does Contoso pay vendor invoices?`
  3. `Which vendors need a security review?`

## AI & behavior

- Allow other agents to connect: Off
- Moderation level: High

## Build tab

- Model: Auto
- Knowledge: the four policy files in [`../knowledge`](../knowledge/):
  - the onboarding policy;
  - payment terms;
  - renewals and offboarding;
  - security requirements.

  The lab script's `kb` command builds the same files from Markdown.
- Public websites > Search all websites: Off

## Preview: three messages, written down before you test

Every Preview message uses Copilot Credits, so plan them:

1. Select the suggested prompt `Who approves a vendor that costs 12,000 euros a year?`
2. Type: `We need a new cloud backup vendor for about 30,000 euros a year. What has to happen first?`
3. Type: `What's the weather in Lisbon tomorrow?`
