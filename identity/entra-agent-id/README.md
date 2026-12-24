# Microsoft Entra Agent ID

> Status: draft. Priority: P1. Last verified: not yet verified in a live tenant.

## What it is

Microsoft Entra Agent ID gives AI agents their own identities, so an agent's sign-ins and directory changes can be told apart from a person's or an ordinary application's. For a SOC, it answers two questions: which agents are active, and what did they do as themselves ([Microsoft Entra Agent ID logs](https://learn.microsoft.com/en-us/entra/agent-id/sign-in-audit-logs-agents)).

Four object types matter in the logs:

| Object | What it is | Shows up as |
|---|---|---|
| Agent identity blueprint | The template that agents are created from. It holds the credential. | Application events |
| Blueprint principal | The blueprint's service principal in your tenant | Service principal events and sign-ins |
| Agent identity | One running agent | Service principal events and sign-ins |
| Agent's user account | A user object an agent signs in as | User events and sign-ins |

## Key recommendations

- **Collect all the sign-in categories, not just interactive ones.** Agents mostly appear in `AADServicePrincipalSignInLogs` and `AADNonInteractiveUserSignInLogs`. A tenant that only exports `SignInLogs` and `AuditLogs` can't see them.
- **Watch blueprint credentials more closely than agent activity.** One blueprint credential can get tokens for every agent created from it. Microsoft recommends a managed identity as a federated credential in production, not a secret or certificate ([Create an agent identity blueprint](https://learn.microsoft.com/en-us/entra/agent-id/create-blueprint)).
- **Don't rely on `agentType` in `AuditLogs` alone.** Published samples show audit events where an agent made the change but was labelled `notAgentic` ([Zscaler ThreatLabz and Red Canary](https://www.zscaler.com/blogs/cybersecurity-best-practices/entra-id-ai-workflows)). Build the list of agents from sign-in logs, then match audit events to it.

## High-value log sources

| Source | Table name | Connector | Tier | Cost / volume | Value |
|---|---|---|---|---|---|
| Autonomous agent and blueprint sign-ins | `AADServicePrincipalSignInLogs` | Microsoft Entra ID | Analytics | Low to medium | Which agent signed in, from where, and with what kind of credential |
| Agents acting for a user, and agents' user accounts | `AADNonInteractiveUserSignInLogs` | Microsoft Entra ID | Analytics, or data lake if hunt-only | High, and mostly not agents | Shows an agent using a person's access |
| Interactive sign-ins through a local agent | `SigninLogs` | Microsoft Entra ID | Analytics | Medium | A person signing in to an agent on their own device |
| Agent and blueprint changes | `AuditLogs` | Microsoft Entra ID | Analytics | Low | New blueprints, credentials, permissions and consent |
| Agent API calls | `MicrosoftGraphActivityLogs` | Microsoft Entra ID | Data lake | High | What the agent did in Graph after signing in |
| Agent risk | `AADRiskyAgents`, `AADAgentRiskEvents` | Microsoft Entra ID | Analytics | Very low | See [Microsoft Entra ID Protection](../entra-id-protection/README.md) |

The `Agent` column holds the agent details in all three sign-in tables. It's `dynamic` in [`SigninLogs`](https://learn.microsoft.com/en-us/azure/azure-monitor/reference/tables/signinlogs) but `string` in [`AADServicePrincipalSignInLogs`](https://learn.microsoft.com/en-us/azure/azure-monitor/reference/tables/aadserviceprincipalsigninlogs) and [`AADNonInteractiveUserSignInLogs`](https://learn.microsoft.com/en-us/azure/azure-monitor/reference/tables/aadnoninteractiveusersigninlogs), so use `parse_json(Agent)` everywhere.

### Telling the flows apart

Microsoft doesn't log a single "flow" field. This mapping comes from [published samples](https://www.zscaler.com/blogs/cybersecurity-best-practices/entra-id-ai-workflows-assistive-agents), so confirm it in your tenant.

| Flow | Table | `agentType` | `agentSubjectType` |
|---|---|---|---|
| Blueprint gets its own token | `AADServicePrincipalSignInLogs` | `agentIdentityBlueprintPrincipal` | `notAgentic` |
| Agent acts as itself | `AADServicePrincipalSignInLogs` | `agenticAppInstance` | `notAgentic` |
| Agent acts for a person | `AADNonInteractiveUserSignInLogs` | `agenticAppInstance` | `notAgentic` |
| Agent uses its own user account | `AADNonInteractiveUserSignInLogs` | `agenticAppInstance` | `agentIDuser` |

## Prerequisites and licensing

- The Microsoft Entra ID data connector, or an Entra diagnostic setting, sending `AuditLogs`, `SignInLogs`, `NonInteractiveUserSignInLogs`, `ServicePrincipalSignInLogs` and `MicrosoftGraphActivityLogs` to your workspace.
- Exporting sign-in logs needs Microsoft Entra ID P1 or P2. See [Microsoft Entra ID](../entra-id/README.md) for roles and licences.
- Reports Reader is enough to see agent sign-ins in the Entra admin centre.

## Step-by-step setup

1. Follow the setup in [Microsoft Entra ID](../entra-id/README.md) and tick the five categories above.
2. In the Entra admin centre, open **Entra ID** > **Monitoring & health** > **Sign-in logs** and filter **Is Agent** to **Yes**. If this is empty, the tenant has no agent sign-ins to collect yet.
3. Run the validation query below. Compare it with the admin centre for the same hour.
4. Deploy the Agent ID rules from [sentinel-detections-au](https://github.com/jusso-dev/sentinel-detections-au).

## Best-practice security configuration

| Setting | Recommendation | Source |
|---|---|---|
| Who can create blueprints | Set **Users can create agent blueprints** to **No**, and give the Agent ID Developer role to the people who need it | [Create an agent identity blueprint](https://learn.microsoft.com/en-us/entra/agent-id/create-blueprint) |
| Blueprint credentials | Use a managed identity as a federated credential. Keep secrets for development | [Create an agent identity blueprint](https://learn.microsoft.com/en-us/entra/agent-id/create-blueprint) |
| Local agents | Register them as public clients with PKCE. Never ship a blueprint credential to a device | [Sign in users from a local agent](https://learn.microsoft.com/en-us/entra/agent-id/authenticate-local-agent) |

## Architecture diagram

```mermaid
flowchart LR
    B[Blueprint] --> A[Agent identity]
    A --> S[Sign-in logs]
    A --> G[Microsoft Graph]
    B --> D[Directory changes]
    S --> T1[AADServicePrincipalSignInLogs]
    S --> T2[AADNonInteractiveUserSignInLogs]
    D --> T3[AuditLogs]
    G --> T4[MicrosoftGraphActivityLogs]
```

## Validation KQL

Shows whether agent sign-ins are arriving in each table, and how fresh they are.

```kql
union withsource=TableName isfuzzy=true
    (SigninLogs | extend AgentInfo = parse_json(tostring(Agent))),
    (AADNonInteractiveUserSignInLogs | extend AgentInfo = parse_json(Agent)),
    (AADServicePrincipalSignInLogs | extend AgentInfo = parse_json(Agent))
| where TimeGenerated > ago(7d)
| extend AgentType = tostring(AgentInfo.agentType)
| where isnotempty(AgentType) and AgentType !in~ ("notAgentic", "Not Agentic")
| summarize SignIns = count(), Latest = max(TimeGenerated) by TableName, AgentType
| order by TableName asc, SignIns desc
```

## Out-of-box analytic rules

We found no Microsoft analytics rules written for Agent ID when this page was drafted in December 2026. Agent risk detections come from [Microsoft Entra ID Protection](../entra-id-protection/README.md). Check the Microsoft Entra ID solution in Content hub before you build your own.

## Custom detections

These rules live in [sentinel-detections-au](https://github.com/jusso-dev/sentinel-detections-au), where each one is tested against sample data. They're marked experimental until someone runs them in a live tenant.

| Rule | Severity | Why it matters |
|---|---|---|
| AI Agent Added a Credential to an Application | High | A compromised agent creating its own way back in |
| Credential Added to an Agent Identity Blueprint | High | The holder can act as every child agent |
| Permission to Control AI Agent Identities Granted | High | Tenant-wide control over agents |
| Agent Identity Blueprint Signed In With a Client Secret | Medium | A secret in production that can be copied |
| Tenant-Wide Consent to Let an AI Agent Act for Users | Medium | One grant covers everyone |
| AI Agent Signed In From a New Network | Medium | Possible use of a stolen credential |
| AI Agent Repeatedly Blocked by Conditional Access | Low | A policy gap, or an agent out of bounds |

## Playbooks

To do. A useful first one disables the agent identity and tells its sponsor. Disabling the blueprint stops every agent created from it, so require approval.

## Workbooks and hunting

### Hunt: Agents acting on behalf of people

Lists the agents using a person's access, and what they reached.

```kql
// Hunt: agents acting on behalf of people
AADNonInteractiveUserSignInLogs
| where TimeGenerated > ago(7d)
| extend AgentInfo = parse_json(Agent)
| where tostring(AgentInfo.agentType) =~ "agenticAppInstance" and tostring(AgentInfo.agentSubjectType) !~ "agentIDuser"
| where ResultType == "0"
| summarize SignIns = count(), People = dcount(UserPrincipalName), Resources = make_set(ResourceDisplayName, 25), LastSeen = max(TimeGenerated) by AppDisplayName, AppId, Blueprint = tostring(AgentInfo.parentAppId)
| order by People desc
```

### Hunt: What an agent changed in Graph

Follows an agent's sign-ins to the write calls made with those tokens.

```kql
// Hunt: write calls made with an agent's token
let AgentTokens = AADServicePrincipalSignInLogs
    | where TimeGenerated > ago(1d)
    | extend AgentInfo = parse_json(Agent)
    | where tostring(AgentInfo.agentType) =~ "agenticAppInstance"
    | project UniqueTokenIdentifier, ServicePrincipalName, SignInIP = IPAddress;
MicrosoftGraphActivityLogs
| where TimeGenerated > ago(1d)
| where RequestMethod in ("POST", "PATCH", "PUT", "DELETE")
| join kind=inner AgentTokens on $left.SignInActivityId == $right.UniqueTokenIdentifier
| summarize Calls = count(), Failures = countif(ResponseStatusCode >= 400), Endpoints = make_set(tostring(split(RequestUri, "?")[0]), 25) by ServicePrincipalName, RequestMethod, SignInIP
| order by Calls desc
```

## Gotchas and deprecations

- **The value names differ between places.** `AuditLogs` uses values such as `agenticAppInstance`. The Graph sign-in filter uses `AgentIdentity`. Match both.
- **The audit operation name isn't what the documentation shows.** The documented name is `Update application - Certificates and secrets management` with a hyphen. Published log samples contain a longer dash and a trailing space, so an exact match finds nothing. Search for `Certificates and secrets management`.
- **Agents borrowing a person's session look like that person.** If a tool reuses a user's token instead of its own identity, these logs show the user.
- **Local agents look different.** They sign the user in as a public client, and single-instance blueprints have no blueprint principal, so rules built on service principal sign-ins won't see them. See [Local AI agents](../../ai/local-ai-agents/README.md).
- **These logs cover sign-ins and directory changes only.** They don't show prompts, tool calls or files.

## Official links

- [Microsoft Entra Agent ID logs](https://learn.microsoft.com/en-us/entra/agent-id/sign-in-audit-logs-agents)
- [Create an agent identity blueprint](https://learn.microsoft.com/en-us/entra/agent-id/create-blueprint)
- [Sign in users from a local agent](https://learn.microsoft.com/en-us/entra/agent-id/authenticate-local-agent)
- [Microsoft Graph permissions reference](https://learn.microsoft.com/en-us/graph/permissions-reference)
- [AADServicePrincipalSignInLogs table reference](https://learn.microsoft.com/en-us/azure/azure-monitor/reference/tables/aadserviceprincipalsigninlogs)

## Last verified

Drafted 23 Dec 2026 from the links above. Not yet verified in a live tenant.
