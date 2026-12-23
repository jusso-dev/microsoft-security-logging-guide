# Local AI agents (Defender runtime protection and MCP firewall)

> Status: draft. Priority: P2. Last verified: not yet verified in a live tenant.

## What it is

Coding agents such as Claude Code and GitHub Copilot CLI run on people's devices with those people's access. Microsoft has two controls that watch them, and they see different things:

| Control | Sees | Can't see | Status |
|---|---|---|---|
| [Defender AI agent runtime protection](https://learn.microsoft.com/en-us/defender-endpoint/ai-agent-runtime-protection-overview) | Prompts, tool calls and tool output on a Windows device | Agents outside the [support matrix](https://learn.microsoft.com/en-us/defender-endpoint/ai-agent-support-matrix) | Learn says preview. The [Ignite post](https://techcommunity.microsoft.com/blog/microsoftthreatprotectionblog/ignite-2026-whats-new-in-microsoft-defender--sentinel/4569975) says generally available |
| [Global Secure Access MCP firewall](https://learn.microsoft.com/en-us/entra/global-secure-access/how-to-configure-mcp-firewall) | Calls to remote MCP servers over HTTP | Local and stdio MCP servers, and JSON-RPC batches | Preview |

You need both to cover an agent that uses local and remote tools.

## High-value log sources

| Source | Table name | Connector | Tier | Cost / volume | Value |
|---|---|---|---|---|---|
| Prompt injection alerts | `AlertInfo`, `AlertEvidence` | Native to Defender XDR | Already in Defender XDR | Included | What was detected, on which device |
| Agent and MCP server inventory | `AgentsInfo` | Native to Defender XDR | Already in Defender XDR | Included with the right licence | Which agents and MCP servers exist |
| MCP requests and responses | `NetworkAccessGenerativeAIInsights` | Microsoft Entra ID diagnostic setting | Data lake, or Analytics if alerting | Medium | Server, tool name, action and error for each call |
| Network record of the same traffic | `NetworkAccessTraffic` | Microsoft Entra ID diagnostic setting | Data lake | High | Device and process. Join on `TransactionId` |

`Content` in `NetworkAccessGenerativeAIInsights` holds tool arguments, which can include sensitive data. Decide who can read this table before you turn it on.

## Prerequisites and licensing

| Control | Needs |
|---|---|
| Runtime protection | Defender for Endpoint Plan 2, Microsoft 365 E5 or E7, or Agent 365. Windows 11 with KB5132061 or later. Defender Antivirus platform 4.18.26090.9 or later, in active mode ([requirements](https://learn.microsoft.com/en-us/defender-endpoint/configure-ai-agent-runtime-protection)) |
| MCP firewall | Entra Internet Access licence, the Global Secure Access client on a joined device, and TLS inspection ([requirements](https://learn.microsoft.com/en-us/entra/global-secure-access/how-to-configure-mcp-firewall)) |

## Step-by-step setup

1. On a test device, turn on runtime protection in Audit from an elevated PowerShell: `Set-MpPreference -AiAgentProtection Audit`.
2. Close every agent and terminal, then open new ones.
3. Run [Microsoft's demonstration](https://learn.microsoft.com/en-us/defender-endpoint/defender-endpoint-demonstration-ai-agent-runtime-protection), which uses a harmless test string.
4. Send the MCP firewall's logs to your Sentinel workspace. In the Entra admin centre, go to **Entra ID > Monitoring & health > Diagnostic settings** and add a setting with the `NetworkAccessGenerativeAIInsights` and `NetworkAccessTrafficLogs` categories ([steps](https://learn.microsoft.com/en-us/entra/global-secure-access/how-to-sentinel-integration#configure-microsoft-entra-diagnostic-settings)). Without it, the queries on this page have no data. Skip this if you've already set up [Global Secure Access](../../identity/entra-global-secure-access/README.md) logging with both categories.
5. Turn on TLS inspection. Then, before any MCP policy applies to the test device, record the baseline in part 1 of the [agent controls lab](../../labs/agent-controls/README.md).
6. Create an MCP policy, link it to a security profile and assign that with Conditional Access.
7. Run part 1 of the lab again and compare it with the baseline. Then run part 2 to test runtime protection.

## Best-practice security configuration

- Start in Audit, review for one to two weeks, then move to Block ([recommended deployment](https://learn.microsoft.com/en-us/defender-endpoint/configure-ai-agent-runtime-protection)).
- Review `PromptEvidenceCollection`. When it's on, prompts and tool arguments go to Microsoft's cloud without redaction, and Microsoft plans to turn it on by default.
- For MCP, block by default and allow approved servers. Blocking known-bad servers always misses new ones.

## Architecture diagram

```mermaid
flowchart LR
    A[Agent on a device] --> D[Defender runtime protection]
    A --> L[Local MCP server]
    A --> F[MCP firewall]
    F --> R[Remote MCP server]
    D --> T1[AlertInfo]
    F --> T2[NetworkAccessGenerativeAIInsights]
```

## Validation KQL

```kql
NetworkAccessGenerativeAIInsights
| where TimeGenerated > ago(1d)
| where Activity =~ "MCP"
| summarize Events = count(), Latest = max(TimeGenerated) by SubActivity, Action
| order by Events desc
```

## Out-of-box analytic rules

Runtime protection raises its own **Suspicious AI prompt injection** alerts. For Global Secure Access rules, see [Global Secure Access](../../identity/entra-global-secure-access/README.md).

## Custom detections

To do, once the lab has produced real events to test against.

## Playbooks

To do.

## Workbooks and hunting

### Hunt: MCP servers seen for the first time

```kql
// Hunt: MCP servers seen for the first time in the last day
let Known = NetworkAccessGenerativeAIInsights
    | where TimeGenerated between (ago(14d) .. ago(1d))
    | where Activity =~ "MCP"
    | distinct DestinationUrl;
NetworkAccessGenerativeAIInsights
| where TimeGenerated > ago(1d)
| where Activity =~ "MCP" and DestinationUrl !in (Known)
| summarize FirstSeen = min(TimeGenerated), Users = make_set(UserPrincipalName, 25), Tools = make_set(McpPrimitiveNames, 25) by DestinationUrl, McpServerName
| order by FirstSeen desc
```

### Hunt: Agents that keep trying a blocked MCP tool

```kql
// Hunt: repeated attempts at a blocked MCP tool
NetworkAccessGenerativeAIInsights
| where TimeGenerated > ago(7d)
| where Activity =~ "MCP" and SubActivity =~ "tools/call" and Action =~ "block"
| summarize Attempts = count(), Sessions = dcount(SessionId), LastSeen = max(TimeGenerated) by UserPrincipalName, McpClientName, DestinationUrl, McpPrimitiveNames
| where Attempts >= 5
| order by Attempts desc
```

## Gotchas and deprecations

- **An alert that says "blocked" may not mean blocked.** Microsoft lists two preview issues: Audit mode can raise alerts titled as blocked, and Claude Code can carry on with a tool response that Defender reported as blocked ([known issues](https://learn.microsoft.com/en-us/defender-endpoint/ai-agent-runtime-protection-overview#known-issues-preview)).
- **Claude Enterprise can stop the hooks loading.** Server-managed settings can override the ones Defender installs unless `managedSourcesBehavior` is `merge`.
- **Codex CLI support is unclear.** The overview page names it, but the support matrix doesn't list it for runtime protection. Test it before you rely on it.
- **The firewall can only read what it can decrypt.** Without TLS inspection, MCP policies do nothing.
- **Identify servers by URL.** MCP client and server names are self-reported and can be anything.

## Official links

- [AI agent runtime protection overview](https://learn.microsoft.com/en-us/defender-endpoint/ai-agent-runtime-protection-overview)
- [AI agent support matrix](https://learn.microsoft.com/en-us/defender-endpoint/ai-agent-support-matrix)
- [Configure the MCP firewall](https://learn.microsoft.com/en-us/entra/global-secure-access/how-to-configure-mcp-firewall)
- [View MCP traffic logs](https://learn.microsoft.com/en-us/entra/global-secure-access/how-to-view-model-context-protocol-logging)
- [NetworkAccessGenerativeAIInsights table reference](https://learn.microsoft.com/en-us/azure/azure-monitor/reference/tables/networkaccessgenerativeaiinsights)
- [AgentsInfo table reference](https://learn.microsoft.com/en-us/defender-xdr/advanced-hunting-agentsinfo-table)

## Last verified

Drafted 23 Dec 2026 from the links above. Not yet verified in a live tenant.
