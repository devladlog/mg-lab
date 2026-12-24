# Zero Trust, Authentication and Microsoft Defender XDR

AB-900 Exam Prep, episode 3. It covers the whole sub-group *Understand the Microsoft 365 security principles* (group 1, 30–35%):

- the core Zero Trust principles;
- authorization;
- authentication methods;
- threat protection and intelligence;
- Microsoft Defender XDR.

The gotcha: **MFA isn't automatically phishing-resistant.** SMS, voice, push and OATH codes are second factors that a fake sign-in page can relay in real time.

- **Series plan and episode list:** [AB-900 Exam Prep](../../)
- **Previous episode:** [Core objects, licences, Exchange, SharePoint and Teams](../02-core-objects-licenses-exchange-sharepoint-teams/)

## Goal

Explain the three Zero Trust principles and apply them to Copilot. Tell authentication from authorization, rank the authentication methods, climb the email protection ladder, and say what Defender XDR correlates and what Secure Score measures. Everything in your own tenant is read-only.

## Prerequisites

- A Microsoft 365 tenant where you can read the Microsoft Entra admin center, the Microsoft Defender portal and the Exchange admin center. **Global Reader** is the least-privileged role that reads almost every admin page without changing anything.
- The public Microsoft Learn pages linked below. A tenant without Defender products shows the built-in email protection only, which is an honest result.

## Decision tables

### The three principles

| Principle | What it means | In Microsoft 365 |
|---|---|---|
| Verify explicitly | Decide with identity, device, resource, behaviour and risk signals | MFA, Conditional Access |
| Use least privilege | Only the access needed, only as long as needed | Admin roles, PIM, site groups |
| Assume compromise (was: assume breach) | Expect attackers inside; limit and detect | Segmentation, logs, Defender XDR |

Applied to Copilot: strong sign-in before any prompt; permissions limit what Copilot can find; and a stolen account brings its Copilot with it.

### A role for each task (least privilege)

| Task | Least privileged role (examples) |
|---|---|
| Reset passwords for non-admin users | Helpdesk Administrator |
| Create users and groups, assign licences | User Administrator / License Administrator |
| Manage Exchange, SharePoint or Teams | Exchange / SharePoint / Teams Administrator |
| Manage Copilot and AI settings | AI Administrator |
| Read security settings and reports | Security Reader |
| Manage Purview compliance solutions | Compliance Administrator |
| Read almost every admin page, change nothing | Global Reader |

### Authentication methods

| Method | Sign-in | MFA | Phishing-resistant |
|---|---|---|---|
| Password | Yes | No | No |
| Microsoft Authenticator push | No | Yes | No |
| SMS / voice call (Microsoft-provided) | SMS | Yes | No (retiring from 1 February 2027) |
| Software / hardware OATH tokens | No | Yes | No |
| Temporary Access Pass | Yes | Yes | No (time-limited) |
| Passkeys (FIDO2, synced, in Authenticator) | Yes | Yes | **Yes** |
| Windows Hello for Business | Yes | Yes | **Yes** |
| Certificate-based authentication | Yes | Yes | **Yes** |

### The email protection ladder

| Step | Adds |
|---|---|
| Built-in (every subscription with cloud mailboxes) | Anti-malware, anti-spam, anti-spoofing, outbound spam, quarantine, message trace, zero-hour auto purge |
| Defender for Office 365 Plan 1 | Zero-day malware, phishing and BEC protection: Safe Links, Safe Attachments, real-time detections |
| Defender for Office 365 Plan 2 | Simulations, investigation, hunting, response and automation: Threat Explorer, automated investigations |

On every step, set up SPF, DKIM and DMARC for all your domains, used or not.

### Two scores, two portals

| Score | Where | Covers |
|---|---|---|
| Microsoft Secure Score | Defender portal | Identity, devices, apps and data across the products you have |
| Identity Secure Score | Entra admin center | Identity actions only (episode 4) |

Both are recommendations, not a compliance score.

## Tasks

1. Read the [Zero Trust overview](https://learn.microsoft.com/security/zero-trust/zero-trust-overview) and [Zero Trust with Defender XDR](https://learn.microsoft.com/defender-xdr/zero-trust-with-microsoft-365-defender). Map each principle to one Microsoft 365 control you could show a manager.
2. Read [authentication versus authorization](https://learn.microsoft.com/entra/identity-platform/authentication-vs-authorization). Authentication is *who*, authorization is *what*. MFA only strengthens the first.
3. **Entra roles.** In the Microsoft Entra admin center, open **Roles & admins**. Filter for *AI* to find the AI Administrator, open a role and read its description and assignments, then find Global Reader.
4. **Methods.** Go to **Entra ID > Authentication methods > Policies**. Open *Passkey (FIDO2)* and *Microsoft Authenticator* and read *enable and target* and *configure*. Discard without saving. Learn's page is [authentication methods](https://learn.microsoft.com/entra/identity/authentication/concept-authentication-methods).
5. **One user.** Open **Users >** a user **> Authentication methods** to see what that user registered, and which method is the default.
6. **Security defaults.** Open **Overview > Properties > Manage security defaults** and read what they enforce: MFA registration for everyone, MFA for admins, legacy authentication and device code flow blocked. Cancel. With P1 or P2 licences, Conditional Access replaces security defaults. Learn's page is [security defaults](https://learn.microsoft.com/entra/fundamentals/security-defaults).
7. **Threat policies.** In the Defender portal, go to **Email & collaboration > Policies & rules > Threat policies** and find the default anti-phishing, anti-spam and anti-malware policies. Safe Links and Safe Attachments appear only with Plan 1. Learn's page is the [Defender for Office 365 overview](https://learn.microsoft.com/defender-office-365/mdo-about).
8. **Incidents.** Open **Incidents** and **Alerts**. In a tenant without Defender products the queue is likely empty, because there's no endpoint, identity or cloud app sensor feeding it. Learn's pages are [Defender XDR](https://learn.microsoft.com/defender-xdr/microsoft-365-defender) and [threat analytics](https://learn.microsoft.com/defender-xdr/threat-analytics); threat analytics needs a licence for a Defender product.
9. **Quarantine and message trace.**
   - **Quarantine**: *Real-time detections* in the menu means Plan 1, *Explorer* means Plan 2, and neither means the built-in step only.
   - **Message trace** in the Exchange admin center: run the default trace for the last day.
10. **Secure Score.** Open **Microsoft Secure Score > Recommended actions**, filter to identity, and open *Ensure all users can complete multifactor authentication*. Security defaults earn full points for three actions. Learn's page is [Secure Score](https://learn.microsoft.com/defender-xdr/microsoft-secure-score).

## Checks

- You can name the three principles. *Assume compromise* and *assume breach* are the same principle.
- You can answer the episode's three questions:
  - Helpdesk Administrator for a project's duration is **least privilege**, also in time.
  - A **passkey** resists a fake sign-in page relaying codes.
  - An incident shows only the email when there's no Defender for Endpoint: Defender XDR correlates only licensed products.
- You can say which methods are phishing-resistant, and where methods are enabled and targeted.

## Microsoft Learn pages used

All the pages linked in the tasks, plus the [AB-900 study guide](https://learn.microsoft.com/credentials/certifications/resources/study-guides/ab-900). Facts checked on 24 December 2026.

Not affiliated with or endorsed by Microsoft. The practice questions in this series are our own, not exam content. All lab data is fictional (Contoso).
