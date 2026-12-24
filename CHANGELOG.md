# Changelog

All notable changes to the Microsoft security logging guide are documented in this file, including automated nightly refreshes when Microsoft Learn pages, `Azure/Azure-Sentinel` Content Hub solutions or links change.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## Unreleased

### Added

- [Microsoft Entra Agent ID](identity/entra-agent-id/README.md) guide (draft): which logs show AI agents, how to tell the sign-in flows apart, and where the audit log can mislabel an agent.
- [Local AI agents](ai/local-ai-agents/README.md) guide (draft): what Defender runtime protection and the Global Secure Access MCP firewall each see.
- [Agent controls lab](labs/agent-controls/README.md): a harmless MCP server, a test runner and blank results tables for both controls.

### Changed

- **24 Dec 2026 nightly refresh.** Partial check of the five files in the drift report. One guide was corrected:
  - [Microsoft Purview Data Loss Prevention](data-security/purview-dlp/README.md): `DataSecurityEvents` is now marked as Preview, per the [advanced hunting schema tables](https://learn.microsoft.com/en-us/defender-xdr/advanced-hunting-schema-tables) page (updated 24 Dec 2026).
  - Checked and matching, no change: the [Defender for Cloud Apps release notes](https://learn.microsoft.com/en-us/defender-cloud-apps/release-notes) (updated 21 Dec 2026) for SSPM default enablement (December 2026), unified RBAC default (August 2026) and file policy retirement (6 January 2027). The [DLP investigation page](https://learn.microsoft.com/en-us/defender-xdr/dlp-investigate-alerts-defender) (updated 8 Dec 2026) confirms the early October 2026 built-in DLP alert tuning rule and the E5 licence requirement.
  - Not confirmed: the Defender XDR solution version in the Defender for Endpoint guide (3.2.4). The GitHub folder listing does not show the version, and the drift report cites a 3.2.5 packaging commit that was not checked.
  - "Last verified" dates are unchanged for all five files. The full link and table checks were not run, and the other drift-report pages were not checked this run.
  - The markdown lint and style checks were not run in this session because the shell sandbox would not start.

- **21 Dec 2026 nightly refresh.** Partial check of the Defender best-practice handbook, the first file in the drift report, against the pages it cites for ASR rules, controlled folder access and attack disruption exclusions:
  - [Defender best-practice configurations](docs/defender-best-practices.md): the ASR rules row now follows the [ASR rules overview](https://learn.microsoft.com/en-us/defender-endpoint/attack-surface-reduction) (updated 14 Dec 2026). Microsoft recommends Block mode for the standard protection rules without extensive testing, with WMI event subscription persistence the exception when Configuration Manager is used. Other rules still start in Audit. The row previously said to start every rule in Audit.
  - Checked and matching, no change: the [controlled folder access](https://learn.microsoft.com/en-us/defender-endpoint/controlled-folders) page (updated 14 Dec 2026) still recommends Audit mode before Block, and the [attack disruption exclusions](https://learn.microsoft.com/en-us/defender-xdr/automatic-attack-disruption-exclusions) page (updated 5 Dec 2026) still lists user, device group and IP exclusions.
  - Not checked this run: the other links in the handbook and the other drift report pages for it. "Last verified" is unchanged because the full handbook has not been re-verified. The other four files in the drift report were not processed this run.
  - The markdown lint and style checks were not run in this session because the sandbox would not start for shell commands.

- **19 Dec 2026 nightly refresh.** Partial check of the Defender for Cloud Apps guide, the first file in the drift report. Two lines were tightened against the [Integrate Microsoft Sentinel with Microsoft Defender for Cloud Apps](https://learn.microsoft.com/en-us/defender-cloud-apps/siem-sentinel) page (updated 14 Dec 2026):
  - [Microsoft Defender for Cloud Apps](cloud-apps/defender-for-cloud-apps/README.md): the SIEM agent deprecation now states that no new SIEM agents can be added since 19 June 2025, and that the Sentinel integration (Preview) is still supported.
  - Checked against the [billing page](https://learn.microsoft.com/en-us/azure/sentinel/billing) (updated 5 Dec 2026), with no change: `SecurityAlert` and `SecurityIncident` from Defender XDR are free, and `McasShadowItReporting` is paid.
  - Open item: the guide lists `AlertInfo` and `AlertEvidence` as free to ingest. The billing page does not list these tables as free, so this is unconfirmed and was left as is.
  - "Last verified" is unchanged. The rest of the file, the Azure-Sentinel commit (`31a4016`), and the other Learn pages in the drift report were not checked.
  - The other four files in the drift report were not processed this run.

- **18 Dec 2026 nightly refresh.** Partial check of the five guides flagged by drift detection. Two guides were corrected where a Learn page confirmed the change:
  - [Microsoft Purview Data Loss Prevention](data-security/purview-dlp/README.md): `BehaviorInfo` and `BehaviorEntities` are now marked as in preview and not available for GCC, per the BehaviorInfo table page (updated 14 Dec 2026).
  - [Microsoft Defender for Endpoint](endpoint/defender-for-endpoint/README.md): the Defender XDR connector setup step now uses the Learn wording (enabled automatically when Sentinel is onboarded to the Defender portal). The unverified 1 July 2025 onboarding condition was removed.
  - Checked and matching, no change: advanced hunting retention (30 days, 90 with an eligible ISOC licence), MDCA SSPM default (December 2026), unified RBAC default (August 2026), file policy retirement (6 January 2027), MDCA SIEM agent deprecation and the Sentinel agent Preview status, anomaly policy renames, the Sentinel Azure portal retirement (31 March 2027), the free and paid data sources on the billing page, the App Service basic auth steps, and the Defender for Containers introduction page (which fetched successfully this run).
  - "Last verified" dates are unchanged for all five guides. This run did not check every link or table in the guides. The Defender XDR solution version (3.2.4) could not be read from the GitHub folder, so it is still taken from the drift report.
  - No table names, default tiers or connectors changed, so `docs/` and `queries/validation/` are unchanged.
- **17 Dec 2026 nightly refresh.** Partial re-check of the five guides flagged by drift detection. Only facts confirmed on the source pages were changed:
  - [Microsoft Defender for Endpoint](endpoint/defender-for-endpoint/README.md): the Defender XDR Content Hub solution version is now 3.2.4 (Dec 2026), confirmed from the solution's `SolutionMetadata.json` in `Azure/Azure-Sentinel`. The advanced hunting schema page (updated 16 Dec 2026) lists every device table the guide names.
  - [Defender best-practice configurations](docs/defender-best-practices.md): the Automatic attack disruption row now lists the products it acts through (Defender for Endpoint, Defender for Identity and Defender for Cloud Apps), not Office 365. Exclusions are described as users, devices and IP addresses, and the row notes that the SOC can undo automatic actions. Source: the [automatic attack disruption page](https://learn.microsoft.com/en-us/defender-xdr/automatic-attack-disruption) (updated 17 Dec 2026).
  - "Last verified" dates are unchanged for all five guides. This run did not fetch every Learn page or check every link listed in the drift report, so those dates stay until a full check is done.
  - No table names, default tiers or connectors changed, so `docs/prioritisation.md`, `docs/data-lake-tiering.md` and `queries/validation/` are unchanged.
- **16 Dec 2026 nightly refresh.** Partial re-check of five guides flagged by drift detection. Text was corrected only where a Learn page confirmed the change:
  - [Microsoft Defender for Cloud Apps](cloud-apps/defender-for-cloud-apps/README.md): the Sentinel agent integration is marked as Preview, and a gotcha now notes that SSPM is enabled by default for supported connectors from December 2026. The anomaly policy renames, SIEM agent dates, CloudAppEvents prerequisites and the 6 January 2027 file policy retirement were re-checked and match.
  - [Microsoft Purview Data Loss Prevention](data-security/purview-dlp/README.md): the licence list now matches the alert investigation page (no G5 or Purview Suite wording), and the role row now uses the Defender portal alert roles from that page. The Office 365 free-data wording now lists Exchange, SharePoint and Teams, as the billing page does. The built-in alert tuning rule (early October 2026) was re-checked and matches.
  - [Microsoft Defender for Endpoint](endpoint/defender-for-endpoint/README.md), [Azure App Service and Azure Functions](azure/app-service-functions/README.md) and [Azure Kubernetes Service](azure/aks/README.md): no content change. Only the App Service basic-auth page was fetched in this run, and its steps and Azure Policy built-ins match. The Defender for Endpoint pages were not fetched. The Defender for Containers introduction page returned HTTP 404 on one fetch, so the AKS link needs a follow-up check.
  - "Last verified" dates are unchanged for these five guides. The check covered only the pages above, not every link or table in each guide.
  - No table names, default tiers or connectors changed, so `docs/` and `queries/validation/` are unchanged.
- **14 Dec 2026 nightly refresh.** One guide flagged by drift detection was re-checked against upstream changes:
  - [Microsoft Defender for Office 365](email-collab/defender-for-office-365/README.md): checked against the Microsoft Learn pages in the drift report, the Defender XDR and Threat Intelligence analytic rule folders, and the Defender XDR workbook folder. The data lake section now notes that Microsoft rates XDR source logs as not recommended for lake-only ingestion. Licensing, Safe Links, ZAP, Safe Attachments, anti-phishing and EmailEvents wording now follows the Learn pages, including that the impersonation intelligence toggle is off by default. Details that could not be confirmed were removed: the Exchange rule names, the connector alert-type list, the named hunting queries and the 60-minute audit wait. The C2 and C3 queries now test `IsClickedThrough == true`. "Last verified" is set to 14 Dec 2026.
  - No table names, default tiers or connectors changed, so `docs/` and `queries/validation/` are unchanged. The upstream commit messages in the drift report name no table, connector or rule that the guide cites.
- **28 Nov 2026 nightly refresh.** Five guides flagged by drift detection were re-checked against upstream changes:
  - [Defender best-practice configurations](docs/defender-best-practices.md): the Unified RBAC row now notes that Sentinel workspaces onboarded to the Defender portal can be managed in unified RBAC, and that role assignments to service principals aren't supported. Source: the [unified RBAC page](https://learn.microsoft.com/en-us/defender-xdr/manage-rbac) (updated 26 Nov 2026).
  - [Dataverse and Dynamics 365](business-apps/dataverse-dynamics-365/README.md): the "Audit logging disabled" rule now notes that organisation-level audit-disable events are detected from solution 3.2.6 (`Solutions/Microsoft Business Applications`, commit `890eeeb`, and merge `6b08944`). The rule's table and MITRE mapping are unchanged. The workbook variable rename is not in the guide.
  - [Power Platform](business-apps/power-platform/README.md): no content change. The same 3.2.6 solution update does not affect its tables or rules. The minimum solution version (3.2.5) is unchanged.
  - [Microsoft Entra ID](identity/entra-id/README.md): no content change. The Entra ID solution commits (`a5a2a58` adds package 3.3.22 with evidence updates, and `e3ef506` lowercases guest UPNs before the `#ext#` split in `UnusualGuestActivity`) do not change the tables, connectors or rule names the guide documents.
  - [AD FS](identity/adfs/README.md): no content change. The Entra ID solution commits above do not touch the AD FS content.
  - "Last verified" dates are set to 28 Nov 2026 for these five guides. The check covered the upstream pages and commits in the drift report, not every link in each guide.
- **27 Nov 2026 nightly refresh.** Five guides flagged by drift detection were re-checked:
  - [Azure networking](azure/network-nsg-flow-firewall/README.md): the NSG flow log creation date (30 June 2025) is replaced with the wording Microsoft Learn now uses, that new NSG flow logs can no longer be created. The 30 September 2027 retirement date is confirmed against the NSG flow logs overview (updated 26 Nov 2026). The VNet flow logs and Traffic Analytics pages were re-read, and no other changes were needed.
  - [Exchange Online](email-collab/exchange-online/README.md), [Microsoft Purview unified audit log](email-collab/purview-unified-audit/README.md), [SharePoint Online and OneDrive](email-collab/sharepoint-onedrive/README.md) and [Microsoft Teams](email-collab/teams/README.md): the audit log activities page (updated 24 Nov 2026) was re-read. Its Teams operation names, admin audit log behaviour and SharePoint file throttling notes match the guides. "Last verified" dates are unchanged because the full guide text was not re-checked in this run.
- **26 Nov 2026 nightly refresh.** Five guides re-checked against upstream Microsoft Learn changes:
  - [Azure App Service and Azure Functions](azure/app-service-functions/README.md): `AppServiceFileAuditLogs` and `AppServiceAntivirusScanAuditLogs` now note the Premium tier requirement, and the Linux and Windows gaps for `AppServiceFileAuditLogs` and `AppServicePlatformLogs` are documented. Disabling FTP or SCM basic auth now needs owner-level access to the app. Gotchas cover SCM basic auth for FTP and the app restart when a diagnostic setting is added.
  - [Azure Storage](azure/storage/README.md): added Azure Files diagnostic setting guidance. Logs are set on the `file` resource, aren't sent to Log Analytics by default, and cover both `Microsoft.Storage` and `Microsoft.FileShares` shares.
  - [Data lake tiering](docs/data-lake-tiering.md), [Defender XDR vs Sentinel](docs/defender-xdr-vs-sentinel.md) and [Prioritisation](docs/prioritisation.md): re-checked the ISOC retention page (updated 23 Nov 2026). The 90-day included retention covers Microsoft Defender and Microsoft Entra tables, not Azure Activity or Office 365 Activity, so the Defender XDR vs Sentinel text is corrected. No table names or tiers changed, so `queries/validation` is unchanged.
- **25 Nov 2026 nightly refresh.** Five guides re-checked against upstream changes:
  - [Microsoft Purview Information Protection](data-security/information-protection/README.md): added the missing `FileSensitivityLabelRemoved`, `SiteSensitivityLabelApplied`, `SiteSensitivityLabelRemoved` and `FileSensitivityLabelRemoveFailed` operations from the Purview audit log activities page. The mass removal rule now covers Office for the web and SharePoint removals.
  - [Azure networking](azure/network-nsg-flow-firewall/README.md): noted the Front Door WAF category for Standard/Premium (`FrontDoorWebApplicationFirewallLog`) and the classic variant (`FrontdoorWebApplicationFirewallLog`), per the updated WAF monitoring page.
  - [Microsoft Defender for Cloud Apps](cloud-apps/defender-for-cloud-apps/README.md): GitHub connection guidance now states that an Enterprise-level connection disables existing Organization-level connectors, and lists the licence and owner prerequisites, per the updated GitHub protection page.
  - [Dataverse and Dynamics 365](business-apps/dataverse-dynamics-365/README.md) and [Power Platform](business-apps/power-platform/README.md): no content change. The upstream `Azure/Azure-Sentinel` commit `16de03e` only removed a 3.2.6 release-note line. The minimum solution version (3.2.5) is unchanged.

## 1.0.0 - 2026-11-21

### Added

- **38 verified product guides** across 11 product groups following a common [template](TEMPLATE.md) with high-value log sources, Sentinel table mappings, Analytics vs Data lake tiering, step-by-step setup, validation KQL, out-of-box analytic rules, custom detections, Mermaid architecture diagrams, recommended security configurations and official Microsoft Learn links:
  - **Identity:** Microsoft Entra ID, Microsoft Entra ID Protection, Microsoft Defender for Identity, Active Directory Domain Services (on-premises), Active Directory Federation Services (AD FS) and Microsoft Entra Global Secure Access.
  - **Endpoint:** Microsoft Defender for Endpoint, Windows security event logs (clients) and Microsoft Intune.
  - **Email and collaboration:** Exchange Online, Microsoft Defender for Office 365, SharePoint Online and OneDrive, Microsoft Teams and Microsoft Purview unified audit log.
  - **Cloud apps:** Microsoft Defender for Cloud Apps.
  - **Azure:** Azure Activity, Microsoft Defender for Cloud, Azure Key Vault, Azure Storage, Azure SQL Database and Managed Instance, Azure Kubernetes Service (AKS), Azure networking (VNet flow logs, Azure Firewall, WAF, DNS) and Azure App Service and Azure Functions.
  - **Data security:** Microsoft Purview Data Loss Prevention, Microsoft Purview Insider Risk Management and Microsoft Purview Information Protection.
  - **Business applications:** Power Platform, Microsoft Dataverse and Dynamics 365, and Microsoft Copilot Studio.
  - **AI:** Microsoft 365 Copilot, and Microsoft Foundry (formerly Azure AI Foundry) and Azure OpenAI.
  - **DevOps:** GitHub (Enterprise Cloud) and Azure DevOps.
  - **Servers:** Windows Server, Linux (Syslog, CEF and auditd) and SQL Server (on-premises and IaaS).
  - **Multi-cloud (optional):** Amazon Web Services and Google Cloud.
- **Cross-cutting architecture and operations guides** in `docs/`:
  - [Start here](docs/start-here.md) outcome-driven decision guide and 30-day onboarding sequence.
  - [Architecture overview](docs/architecture.md), [Defender XDR vs Sentinel](docs/defender-xdr-vs-sentinel.md) and [Data lake tiering](docs/data-lake-tiering.md).
  - [Prioritisation](docs/prioritisation.md) mapped against the May 2025 ASD ACSC Priority Logs PDF with exact page references.
  - [Cost estimation](docs/cost-estimation.md), [Sentinel health and audit](docs/sentinel-health.md) and [Watchlists and enrichment](docs/watchlists.md).
  - [Defender best-practice security configurations](docs/defender-best-practices.md) and the all-38-products [Microsoft recommended security configurations](docs/security-configurations.md) reference.
- **KQL query packs** in `queries/`:
  - [Validation query pack](queries/validation/README.md) covering all 11 product groups plus `health-all-tables.kql`.
  - [Cost estimation query pack](queries/cost/README.md) with 7 queries for per-table, per-solution and per-DCR volume, daily anomalies, top noisy events and hosts, commitment tier sizing and Defender XDR streaming cost preview.
- **Outcome-driven navigation and GitHub Pages site:** MkDocs Material site (`mkdocs.yml`, `scripts/build_pages.py`, `.github/workflows/pages.yml`) grouped into five top-level tabs, plus "I'm trying to..." navigation across [README.md](README.md) and all 11 product group index pages.
- **CI quality gates and nightly drift refresh:** GitHub Actions workflows for Markdown lint, writing-style checks (`scripts/check-style.mjs`), Mermaid diagram rendering (`scripts/check-mermaid.mjs`), external link verification via `lychee` (`.github/workflows/ci.yml`), and automated nightly upstream drift detection and refresh (`scripts/check-drift.mjs`, `.github/workflows/nightly-refresh.yml`).
- **Microsoft security logging stack cross-links** in [README.md](README.md) connecting `microsoft-security-logging-guide`, `soc-ready-logging`, `Bower`, `blueboard` and `crosswire`.
