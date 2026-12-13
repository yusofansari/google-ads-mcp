# Google Ads MCP Server

**Free hosted Google Ads MCP connector for Claude, ChatGPT, Grok Build (formerly Cursor), VS Code, Codex and any MCP client, plus the open-source Python server behind it.** Analyze campaigns, keywords and search terms in plain language, make guarded changes (pause and enable, budgets, bids, negative keywords) that you confirm first, work across manager (MCC) accounts, and run a free check of how often ChatGPT mentions your site.

[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE) [![Free hosted connector](https://img.shields.io/badge/Hosted_connector-Free-22c55e)](https://saveyourclicks.com/mcp/google-ads/) [![Free AI visibility check](https://img.shields.io/badge/AI_visibility_check-Free-8b5cf6)](#free-ai-visibility-check-hosted-connector) [![MCP: Streamable HTTP + OAuth 2.1](https://img.shields.io/badge/MCP-Streamable_HTTP_%2B_OAuth_2.1-3b82f6)](https://modelcontextprotocol.io/) [![yusofansari/google-ads-mcp MCP server](https://glama.ai/mcp/servers/yusofansari/google-ads-mcp/badges/score.svg)](https://glama.ai/mcp/servers/yusofansari/google-ads-mcp)

| Connector | One-click install |
|---|---|
| **Google Ads** (`/mcp/gads`, 62 tools) | [![Add to Claude](https://img.shields.io/badge/Claude-Add_connector-D97757?style=for-the-badge&logo=claude&logoColor=white)](https://claude.ai/customize/connectors?modal=add-custom-connector&connectorName=SaveYourClicks%20Google%20Ads&connectorUrl=https%3A%2F%2Fsaveyourclicks.com%2Fmcp%2Fgads%3Fvia%3Dgithub) [![Add to Cursor](https://cursor.com/deeplink/mcp-install-dark.svg)](https://cursor.com/install-mcp?name=saveyourclicks-gads&config=eyJ1cmwiOiJodHRwczovL3NhdmV5b3VyY2xpY2tzLmNvbS9tY3AvZ2Fkcz92aWE9Z2l0aHViIn0%3D) [![Install in VS Code](https://img.shields.io/badge/VS_Code-Install_Server-0098FF?style=for-the-badge)](https://vscode.dev/redirect?url=vscode%3Amcp%2Finstall%3F%257B%2522name%2522%253A%2522saveyourclicks-gads%2522%252C%2522type%2522%253A%2522http%2522%252C%2522url%2522%253A%2522https%253A%252F%252Fsaveyourclicks.com%252Fmcp%252Fgads%253Fvia%253Dgithub%2522%257D) [![Install in VS Code Insiders](https://img.shields.io/badge/VS_Code_Insiders-Install_Server-24bfa5?style=for-the-badge)](https://vscode.dev/redirect?url=vscode-insiders%3Amcp%2Finstall%3F%257B%2522name%2522%253A%2522saveyourclicks-gads%2522%252C%2522type%2522%253A%2522http%2522%252C%2522url%2522%253A%2522https%253A%252F%252Fsaveyourclicks.com%252Fmcp%252Fgads%253Fvia%253Dgithub%2522%257D) |

Ask *"which search terms are wasting budget?"*, *"which campaigns are limited by budget?"* or *"add 'free' as a negative keyword to my brand campaign"* and get answers, and previewed changes, straight from your own Google Ads account. No API keys, no developer token, no scripts.

## Contents

- [Why this server](#why-this-server)
- [Use it in 30 seconds (hosted, free)](#use-it-in-30-seconds-hosted-free)
- [Free AI visibility check (hosted connector)](#free-ai-visibility-check-hosted-connector)
- [What you can ask](#what-you-can-ask)
- [Tools](#tools)
- [Write tools and safety](#write-tools-and-safety)
- [Manager (MCC) accounts](#manager-mcc-accounts)
- [Privacy and security](#privacy-and-security)
- [Hosted or self-hosted?](#hosted-or-self-hosted)
- [Self-host quick start](#self-host-quick-start)
- [Run locally over stdio (Docker or Python)](#run-locally-over-stdio-docker-or-python)
- [Glama](#glama)
- [FAQ](#faq)
- [Related servers](#related-servers)

## Why this server

- **Free hosted connector, nothing to install.** Paste a URL into your AI client and sign in with Google. No API key, no Google Ads developer token, no Google Cloud project.
- **Works with any MCP client** that supports remote servers: Claude (web, Desktop, mobile, Claude Code), ChatGPT, Grok Build (formerly Cursor), VS Code with GitHub Copilot, Codex, Grok, Devin, Kilo Code, Cline, Zed and more.
- **52 read tools** for campaigns, ad groups, ads, keywords, Quality Score, search terms, negatives, locations, devices, demographics, hours and days, conversions, bidding, landing pages, audiences, change history, recommendations and Auction Insights, plus raw **GAQL** for anything else.
- **10 guarded write tools:** pause and enable campaigns, ad groups and keywords, change a daily budget, adjust a keyword bid, add or remove a negative keyword. Every change is previewed, validated by Google and made only after your yes.
- **Manager (MCC) accounts:** client accounts under a manager are reached automatically.
- **Free AI visibility check** (hosted only): how often ChatGPT mentions and cites your site when it answers real buyer questions.
- **Your own data, your own account.** Each user signs in with their own Google account (OAuth 2.1). Google Ads data is streamed to your AI client and not stored.
- **Open source (MIT).** The code in this repository is the same code that runs the hosted connector, minus a few hosted-only extras.

## Use it in 30 seconds (hosted, free)

Paste this URL into your AI client:

| Connector | URL | Google scope | Tools (hosted) |
|---|---|---|---|
| Google Ads | `https://saveyourclicks.com/mcp/gads?via=github` | `adwords` | 62 (52 read, 10 write) |

It uses Streamable HTTP and OAuth 2.1 with dynamic client registration, so every client below only needs the URL; the first connection opens Google sign-in, where you pick the Google account that has access to your Google Ads accounts. The examples use the server name `saveyourclicks-gads`.

> **Google sign-in note:** Google's review of the Google Ads scope for this connector is still pending. Until it is finished, Google shows an "unverified app" screen at sign-in: choose **Advanced**, then continue to SaveYourClicks. Google offers no read-only scope for Google Ads, so the connector asks for `adwords`; changes still happen only through the write tools, after your confirmation.

### Claude (claude.ai, Claude Desktop, Claude mobile)

One click: use the **Add to Claude** button above. It opens Claude's "Add custom connector" dialog with the name and URL filled in; you review it and click **Add**.

Or by hand:

1. Open **Customize → Connectors** ([claude.ai/customize/connectors](https://claude.ai/customize/connectors)). Claude Desktop has the same screen.
2. Click **+ Add** → **Add custom connector**.
3. Paste `https://saveyourclicks.com/mcp/gads?via=github` and click **Add**, then **Connect** and sign in with Google.
4. In a chat, turn it on under **+** → **Connectors**.

Connectors are saved to your Claude account, so they also show up in Claude Desktop, the mobile apps and Claude Code. The Free plan allows one custom connector. On Team and Enterprise plans, an Owner adds the connector under **Organization settings → Connectors**, then members click **Connect**.

### Grok Build (formerly Cursor)

One click: use the **Add to Cursor** button above (the install link still uses the Cursor name). Or add it to `~/.cursor/mcp.json` (all projects) or `.cursor/mcp.json` (one project):

```json
{
  "mcpServers": {
    "saveyourclicks-gads": {
      "url": "https://saveyourclicks.com/mcp/gads?via=github"
    }
  }
}
```

Save the file; the server appears under **Customize → MCPs** and asks you to sign in on first use. In the Grok Build terminal app:

```bash
grok mcp add --transport http saveyourclicks-gads https://saveyourclicks.com/mcp/gads?via=github
```

### ChatGPT

1. Open **Plugins** ([chatgpt.com/plugins](https://chatgpt.com/plugins)) → **+** → **Add custom MCP server**.
2. Enter a name (for example "SaveYourClicks Google Ads") and the server URL `https://saveyourclicks.com/mcp/gads?via=github`.
3. Authentication: **OAuth**, and leave the client credentials empty.
4. Tick **I understand and want to continue**, then **Create as a plugin**, install it and sign in with Google.
5. In a chat, type `@` and pick it.

Plans: OpenAI documents custom MCP servers on ChatGPT web for **Business** (admins and owners) and **Enterprise/Edu** (with the "Create plugins with MCPs" permission). Pro users report it works after turning on **Developer mode** in Settings → Security; Plus is not confirmed. On Free, Go or Plus, use the Codex route below, which works on every ChatGPT plan.

### VS Code (GitHub Copilot)

One click: use the **Install in VS Code** or **VS Code Insiders** button above. Or run **MCP: Add Server** → **HTTP** → paste the URL, or add it to `.vscode/mcp.json` (note the `servers` key):

```json
{
  "servers": {
    "saveyourclicks-gads": {
      "type": "http",
      "url": "https://saveyourclicks.com/mcp/gads?via=github"
    }
  }
}
```

From a terminal:

```bash
code --add-mcp '{"name":"saveyourclicks-gads","type":"http","url":"https://saveyourclicks.com/mcp/gads?via=github"}'
```

MCP works on Copilot Free, Pro, Pro+ and Max. On Copilot Business and Enterprise, an admin must turn on the "MCP servers in Copilot" policy (off by default).

### Claude Code

```bash
claude mcp add --transport http --scope user saveyourclicks-gads https://saveyourclicks.com/mcp/gads?via=github
```

Then start `claude`, run `/mcp`, pick the server and sign in with Google. If you already added the connector on claude.ai with the same account, it is there already. Claude Code needs a paid Claude plan or a Console (API) account.

### Codex (CLI, IDE extension, ChatGPT desktop app)

```bash
codex mcp add saveyourclicks-gads --url https://saveyourclicks.com/mcp/gads?via=github
codex mcp login saveyourclicks-gads
```

Or in `~/.codex/config.toml`:

```toml
[mcp_servers.saveyourclicks-gads]
url = "https://saveyourclicks.com/mcp/gads?via=github"
```

The Codex CLI, the Codex IDE extension and the ChatGPT desktop app share this config. In the desktop app you can also use **Settings → MCP servers → Add server** (Streamable HTTP). Codex is included in every ChatGPT plan, Free and Go too.

<details>
<summary><strong>More clients</strong>: Grok, Devin, Kilo Code, Cline, Antigravity, Gemini CLI, Zed, goose, LM Studio, Raycast, Perplexity, Copilot Studio</summary>

Any client that supports remote MCP servers over Streamable HTTP with OAuth works the same way: paste the URL and sign in with Google.

- **Grok (grok.com):** [grok.com/connectors](https://grok.com/connectors) → **New Connector** → **Custom** → paste the URL → sign in. On Grok Business and Enterprise, an admin adds the connector first in console.x.ai.
- **Devin Desktop (formerly Windsurf):** `~/.config/devin/mcp_config.json` or `.devin/mcp_config.json`:
  ```json
  { "mcpServers": { "saveyourclicks-gads": { "url": "https://saveyourclicks.com/mcp/gads?via=github", "transport": "http" } } }
  ```
- **Devin CLI:** `devin mcp add -s user saveyourclicks-gads https://saveyourclicks.com/mcp/gads?via=github`, then `devin mcp login saveyourclicks-gads`.
- **Devin (app.devin.ai):** **Customize → MCPs** → **+** → **New MCP** → transport **HTTP** → URL → Authentication **Automatic** → **Add** → **Connect**. Choose **Access: Personal** so each member signs in with their own Google account.
- **Kilo Code:** **Settings → MCP** → **Add Server** → **Remote (HTTP)**, or `kilo.jsonc`:
  ```json
  { "mcp": { "saveyourclicks-gads": { "type": "remote", "url": "https://saveyourclicks.com/mcp/gads?via=github", "enabled": true } } }
  ```
- **Cline:** **MCP Servers** → **Remote Servers** → name, URL, transport **Streamable HTTP**. In `cline_mcp_settings.json` set `"type": "streamableHttp"` (without it Cline assumes SSE). CLI: `cline mcp add saveyourclicks-gads https://saveyourclicks.com/mcp/gads?via=github --transport http --yes`, then `cline mcp` → **Authorize OAuth**.
- **Antigravity (CLI, app, IDE):** `agy mcp add --type http saveyourclicks-gads https://saveyourclicks.com/mcp/gads?via=github`, or `"serverUrl": "https://saveyourclicks.com/mcp/gads?via=github"` in `mcp_config.json`, then `/mcp` → **Authenticate**.
- **Gemini CLI:** `gemini mcp add --transport http saveyourclicks-gads https://saveyourclicks.com/mcp/gads?via=github` (in `settings.json` use `httpUrl`, not `url`), then `/mcp auth saveyourclicks-gads`.
- **Zed:** **Settings → AI → MCP Servers** → **Add Remote Server**, or `"context_servers": { "saveyourclicks-gads": { "url": "https://saveyourclicks.com/mcp/gads?via=github" } }`.
- **goose:** **Extensions** → **Add custom extension** → type **Streamable HTTP** → URL.
- **LM Studio (0.3.17+):** [one-click install link](https://lmstudio.ai/install-mcp?name=saveyourclicks-gads&config=eyJ1cmwiOiJodHRwczovL3NhdmV5b3VyY2xpY2tzLmNvbS9tY3AvZ2Fkcz92aWE9Z2l0aHViIn0%3D), or `"url"` in `~/.lmstudio/mcp.json`. Tool use depends on the local model you load.
- **Raycast (Pro):** **Install MCP Server** → transport **HTTP** → URL → OAuth type **Dynamic** → **Sign In**.
- **Perplexity (Pro, Enterprise):** **Account settings → Connectors** → **+ Custom connector** → **Remote** → URL; under **Advanced** choose OAuth and Streamable HTTP.
- **Microsoft Copilot Studio:** agent → **Tools** → **Add a tool** → **New tool** → **Model Context Protocol** → URL → **OAuth 2.0**, type **Dynamic discovery**.

</details>

## Free AI visibility check (hosted connector)

> **Ask: "Check my AI visibility for example.com"**

The hosted Google Ads connector includes `check_ai_visibility`, a free check of how visible your site is in ChatGPT. It asks ChatGPT (with web search) about **20 real buyer questions** from your market and reports:

- **Mention rate:** in how many of the answers your brand is named.
- **Average position** of your brand when it is mentioned.
- **Citations:** how often your site is cited as a source.
- **Competitors** ChatGPT names instead of you.
- **Sources** ChatGPT relies on for your market.
- Where available, questions where competitors were named and you were not, and suggested next steps.

How it works:

- Just ask your assistant. If it does not know your website, it asks you or reads your ads' final URLs. Brand, country and language are optional (for example `brand: Example`, `country: US`, `language: en`); `.ir` domains are checked for the Iranian market in Persian automatically.
- A run takes **3 to 7 minutes**. The assistant starts it and fetches the result a few minutes later with the returned `check_id`; if it says "still running", ask again shortly.
- A finished result for a domain is **reused for 7 days**.
- **Only the domain** (plus the optional brand, country and language) is sent to the checker. No Google Ads data leaves your connection.
- The result links to the **full report, free, in Outbloom**.

The free check measures ChatGPT only. To track every AI engine over time (ChatGPT, Gemini, Google AI Overviews, AI Mode, Claude, Perplexity and more), see [Outbloom AI visibility](https://outbloom.ai/ai-visibility).

`check_ai_visibility` is part of the hosted connector only (powered by Outbloom). It is not included in the open-source code in this repository.

## What you can ask

- "Which search terms spent money in the last 30 days without a single conversion?"
- "Add 'free' as a phrase-match negative keyword to my brand campaign." (you see a preview and confirm first)
- "Which campaigns are limited by budget, and how much of their daily budget do they spend?"
- "Show keywords with a Quality Score below 5 and which part of the score is weakest."
- "Compare campaign performance this month with last month."
- "Who are my top competitors in Auction Insights, and how often do they show above me?"
- "Raise the daily budget of the campaign 'Spring Sale' by 20%." (preview first, at most double per change)
- "At what hours and on which days do we get the most conversions?"
- "List all accounts under my manager account."
- "How are the headlines and descriptions of my responsive search ads performing?"
- "What changed in the account last week?"
- "Check my AI visibility for example.com." (hosted connector)

## Tools

Every tool carries a human title and MCP annotations (`readOnlyHint`, `destructiveHint`, `idempotentHint`, `openWorldHint`), so clients such as Claude and ChatGPT can tell read tools from write tools and ask you before a write. Tools take a `customer_id` (use `get_accessible_customers` to find it); amounts are in the account's own currency.

**Generic / custom**

| Tool | Title | What it does | Access |
|---|---|---|---|
| `run_gaql_query` | Run GAQL Query | Any Google Ads Query Language (GAQL) query; a GAQL search cannot change the account | read |

**Account**

| Tool | Title | What it does | Access |
|---|---|---|---|
| `get_account_info` | Get Account Info | Account name, currency, time zone, auto-tagging and other settings | read |
| `get_account_performance` | Get Account Performance | Daily account-level metrics | read |
| `get_accessible_customers` | List Accessible Accounts | Accounts linked to your Google login, plus the client accounts under each manager (MCC) account | read |

**Campaigns**

| Tool | Title | What it does | Access |
|---|---|---|---|
| `list_campaigns` | List Campaigns | Campaigns with status, type and budget | read |
| `get_campaign_performance` | Get Campaign Performance | Daily campaign metrics, including impression share for Search | read |
| `get_campaign_settings` | Get Campaign Settings | Bid strategy, target CPA or ROAS, networks and budget | read |
| `get_campaign_by_type` | Get Campaigns by Type | Campaigns by channel type (Search, Display, Shopping, Video, Performance Max, Demand Gen) | read |
| `get_campaign_budget_utilization` | Get Campaign Budget Utilization | How much of each daily budget is spent: under-spending and budget-limited campaigns | read |
| `get_campaign_performance_comparison` | Compare Campaign Performance | Two date ranges side by side, with percentage change | read |

**Ad groups**

| Tool | Title | What it does | Access |
|---|---|---|---|
| `list_ad_groups` | List Ad Groups | Ad groups with status, optionally for one campaign | read |
| `get_ad_group_performance` | Get Ad Group Performance | Daily ad group metrics | read |

**Ads**

| Tool | Title | What it does | Access |
|---|---|---|---|
| `get_ad_performance` | Get Ad Performance | Ad metrics with ad type, final URLs and ad strength | read |
| `get_responsive_search_ad_assets` | Get Responsive Search Ad Assets | Performance of each responsive search ad headline and description | read |
| `get_ad_strength_overview` | Get Ad Strength Overview | How many responsive search ads are Excellent, Good, Average or Poor | read |

**Keywords**

| Tool | Title | What it does | Access |
|---|---|---|---|
| `get_keyword_performance` | Get Keyword Performance | Keyword metrics with Quality Score | read |
| `get_keyword_quality_scores` | Get Keyword Quality Scores | Quality Score and its parts: expected CTR, ad relevance, landing page experience | read |
| `get_keyword_match_type_analysis` | Get Keyword Match Type Analysis | Performance by match type (broad, phrase, exact) | read |
| `get_top_keywords_by_conversions` | Get Top Keywords by Conversions | Keywords ranked by conversions | read |
| `get_low_performing_keywords` | Get Low-Performing Keywords | Keywords with high cost and few or no conversions | read |

**Search terms**

| Tool | Title | What it does | Access |
|---|---|---|---|
| `get_search_terms` | Get Search Terms | The real searches that triggered your ads, by cost | read |
| `get_wasteful_search_terms` | Get Wasteful Search Terms | Search terms with spend and no conversions (negative keyword candidates) | read |
| `get_converting_search_terms` | Get Converting Search Terms | Search terms that brought conversions (new keyword ideas) | read |

**Negative keywords**

| Tool | Title | What it does | Access |
|---|---|---|---|
| `get_negative_keywords` | Get Negative Keywords | Campaign-level negative keywords | read |
| `get_shared_negative_lists` | Get Shared Negative Keyword Lists | Shared negative keyword lists and their keywords | read |

**Geography**

| Tool | Title | What it does | Access |
|---|---|---|---|
| `get_geographic_performance` | Get Geographic Performance | Performance by country where ads were shown | read |
| `get_user_location_performance` | Get User Location Performance | Performance by the user's physical location | read |
| `get_location_targets` | Get Location Targets | Targeted and excluded locations per campaign | read |

**Demographics and devices**

| Tool | Title | What it does | Access |
|---|---|---|---|
| `get_device_performance` | Get Device Performance | Desktop, mobile and tablet | read |
| `get_age_performance` | Get Age Performance | Performance by age range | read |
| `get_gender_performance` | Get Gender Performance | Performance by gender | read |

**Time**

| Tool | Title | What it does | Access |
|---|---|---|---|
| `get_hourly_performance` | Get Hourly Performance | Performance by hour of day (for ad scheduling) | read |
| `get_day_of_week_performance` | Get Day of Week Performance | Performance by day of week | read |
| `get_monthly_trends` | Get Monthly Trends | Monthly totals over the last N months | read |

**Conversions**

| Tool | Title | What it does | Access |
|---|---|---|---|
| `get_conversion_actions` | Get Conversion Actions | Conversion actions with type, category, status and counting | read |
| `get_conversions_by_campaign` | Get Conversions by Campaign | Conversions, conversion value and cost per conversion by campaign | read |
| `get_conversion_by_action` | Get Conversions by Action | Conversions by conversion action | read |

**Bidding**

| Tool | Title | What it does | Access |
|---|---|---|---|
| `get_bidding_strategies` | Get Bidding Strategies | Portfolio bid strategies in the account | read |
| `get_campaign_bid_strategy_details` | Get Campaign Bid Strategy Details | Bid strategy type and targets per campaign | read |

**Landing pages**

| Tool | Title | What it does | Access |
|---|---|---|---|
| `get_landing_page_performance` | Get Landing Page Performance | Clicks, conversions and cost by landing page | read |
| `get_expanded_landing_page_performance` | Get Expanded Landing Page Performance | The same by full final URL, parameters included | read |

**Audiences**

| Tool | Title | What it does | Access |
|---|---|---|---|
| `get_campaign_audience_performance` | Get Campaign Audience Performance | Audience segments at campaign level | read |
| `get_ad_group_audience_performance` | Get Ad Group Audience Performance | Audience segments at ad group level | read |

**Networks, history, recommendations, labels**

| Tool | Title | What it does | Access |
|---|---|---|---|
| `get_network_performance` | Get Network Performance | Performance by network (Search, search partners, Display and others) | read |
| `get_change_history` | Get Change History | Recent changes in the account | read |
| `get_recommendations` | Get Recommendations | Google's recommendations for the account | read |
| `get_labels` | Get Labels | Labels in the account | read |

**Auction Insights (competitors)**

| Tool | Title | What it does | Access |
|---|---|---|---|
| `get_auction_insights_by_campaign` | Get Auction Insights by Campaign | Competitor domains per campaign: impression share, overlap rate, position-above rate | read |
| `get_auction_insights_by_keyword` | Get Auction Insights by Keyword | Which competitors appear for each keyword | read |
| `get_top_competitors` | Get Top Competitors | Competitors across all campaigns, ranked by impression share | read |

**Write tools** (two-step confirm)

| Tool | Title | What it does | Access |
|---|---|---|---|
| `add_negative_keyword` | Add Negative Keyword | Add a campaign negative keyword (broad, phrase or exact) | write |
| `remove_negative_keyword` | Remove Negative Keyword | Remove a campaign negative keyword | write |
| `update_campaign_budget` | Update Campaign Budget | Change a campaign's daily budget (at most double or half per change) | write |
| `pause_campaign` | Pause Campaign | Pause a campaign | write |
| `enable_campaign` | Enable Campaign | Enable a paused campaign | write |
| `pause_ad_group` | Pause Ad Group | Pause an ad group | write |
| `enable_ad_group` | Enable Ad Group | Enable a paused ad group | write |
| `pause_keyword` | Pause Keyword | Pause a keyword | write |
| `enable_keyword` | Enable Keyword | Enable a paused keyword | write |
| `adjust_keyword_bid` | Adjust Keyword Bid | Set a keyword's max CPC on Manual CPC campaigns (at most double or half per change) | write |

**Hosted extras** (hosted connector only, not in this repository)

| Tool | Title | What it does | Access |
|---|---|---|---|
| `check_ai_visibility` | Check AI Visibility (ChatGPT) | The [free AI visibility check](#free-ai-visibility-check-hosted-connector): mention rate, position, citations, competitors and sources in ChatGPT answers | read |
| `get_professional_help` | Get Professional Help | Contact options for hands-on Google Ads help; used only when you ask for it | read |

**Counts:** hosted connector 62 tools (52 read, 10 write; 2 of the read tools are the hosted extras). This repository: 60 tools (50 read, 10 write).

## Write tools and safety

None of the 10 write tools changes your account in one call:

1. **Preview.** The first call reads the live state, checks the limits and asks Google to validate the change (`validate_only`, so nothing changes). It returns a plain-language preview with the values before and after, and a one-time confirm token, valid for 10 minutes and tied to your connection and those exact arguments.
2. **Confirm.** Only after you say yes does the assistant call again with the token. The server reads the state again, refuses if anything changed since the preview, makes the change once and returns how to undo it.

Limits on top of that:

- A budget or a bid can at most double or halve in one change.
- At most 25 changes per connection per day.
- Keyword bids only on Manual CPC campaigns (with automated bidding Google ignores keyword bids, so the tool refuses).
- Negative keywords take an explicit match type: broad, phrase or exact (broad if you do not say).
- The preview shows when a budget is shared by several campaigns, and the current spend.
- Every preview and every change is logged with the values before and after, the result and the undo step.
- The write tools are annotated as destructive, so clients such as Claude also ask for your permission before running them.

## Manager (MCC) accounts

`get_accessible_customers` lists the accounts linked to your Google login and, for every manager (MCC) account among them, the client accounts under it. Any of these IDs works as `customer_id` in the other tools: the server finds the right manager and sends it as the `login-customer-id` for you.

## Privacy and security

- **Your Google Ads data is not stored.** It is fetched live with your own Google token and streamed to your AI client.
- **What is kept:** OAuth tokens (MCP access token 24 hours, refresh token 90 days), your Google account email, a log of which tools were called with their arguments (never the data Google returns), and for write tools a record of each change with the values before and after.
- **Per-user isolation:** each user signs in with their own Google account and reaches only the accounts that login can access.
- **Changes only with your yes:** see [Write tools and safety](#write-tools-and-safety).
- **Disconnect any time** at [Google Account permissions](https://myaccount.google.com/permissions), and remove the connector from your AI client.
- **The AI visibility check** sends only the domain and the optional brand, country and language to the checker, never Google Ads data.
- HTTPS only. The hosted service follows the [Google API Services User Data Policy](https://developers.google.com/terms/api-services-user-data-policy). Full details: [saveyourclicks.com/privacy](https://saveyourclicks.com/privacy/).

## Hosted or self-hosted?

| | Hosted connector (free) | Self-hosted (this repository) |
|---|---|---|
| Setup | Paste a URL, sign in with Google | Your own Google Cloud project, OAuth client, Google Ads developer token and HTTPS server |
| Cost | Free | Free (MIT); you pay for your own hosting |
| Tools | 62 (52 read, 10 write) | 60 (50 read, 10 write) |
| Free AI visibility check (`check_ai_visibility`) | Yes | No |
| `get_professional_help` | Yes | No |
| Two-step writes, limits, change log, MCC routing | Yes | Yes |
| Developer token | Provided | Your own (Basic access or higher for real accounts) |
| Google OAuth app | Run by SaveYourClicks (Google's review of `adwords` pending) | Your own (needs Google's verification for public use) |
| Updates | Automatic | `git pull` |

Also left out of the open-source copy: the optional opt-in emails and the "Connected" page after sign-in (the server sends you straight back to your AI client instead). They load only when their files exist (`shared/optional.py`), so the core server runs without them.

## Self-host quick start

You need Python 3.10 or newer (tested on 3.12), a Google Cloud project, a Google Ads API developer token and a public HTTPS host for remote clients such as claude.ai.

```bash
git clone https://github.com/yusofansari/google-ads-mcp.git
cd google-ads-mcp
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env        # then fill it in (see below)
python google_ads/run.py    # 127.0.0.1:8102, endpoint /mcp/gads
```

`requirements.txt` pins `mcp[cli]>=1.27.0,<2`. Keep the pin: mcp 2.x renamed FastMCP and breaks this code.

**1. Google Cloud and Google Ads setup**

1. In the [Google Cloud console](https://console.cloud.google.com/), create a project and enable the **Google Ads API**.
2. Set up the OAuth consent screen and add the scopes `adwords` and `userinfo.email`. `adwords` is a sensitive scope: Google shows an "unverified app" screen until your app passes Google's verification, and while the app is in Testing only the test users you list can sign in.
3. Create an OAuth client ID of type **Web application** with the authorized redirect URI `<MCP_BASE_URL>/mcp/gads/callback`.
4. Get a developer token in Google Ads under **Tools → Setup → API Center** (on a manager account). A new token works with test accounts only until Google grants Basic access ([developer token guide](https://developers.google.com/google-ads/api/docs/api-policy/developer-token)).

**2. Environment** (`.env`, every variable is documented in [`.env.example`](.env.example))

| Variable | Required | Meaning |
|---|---|---|
| `GOOGLE_CLIENT_ID` / `GOOGLE_CLIENT_SECRET` | yes | The OAuth client from step 1 |
| `GADS_DEVELOPER_TOKEN` | yes | Your Google Ads API developer token, sent with every request |
| `MCP_BASE_URL` | yes | Public base URL, no trailing slash (for example `https://mcp.example.com`). The OAuth issuer, the endpoint `<base>/mcp/gads` and the Google redirect URI are built from it |
| `GADS_GOOGLE_CLIENT_ID` / `GADS_GOOGLE_CLIENT_SECRET` | no | A separate OAuth client for Google Ads (for example in its own Cloud project); empty = the main client |

Fixed in code: port 8102 on 127.0.0.1, SQLite database in `data/mcp.db`, MCP access token 24 hours, refresh token 90 days, stateless Streamable HTTP with JSON responses, OAuth 2.1 with dynamic client registration and PKCE.

**3. Run it behind HTTPS**

[`deploy/`](deploy/) has a systemd unit (`mcp-gads-public.service`) and nginx location blocks (`nginx-gads-public.conf`) for the MCP endpoint, the OAuth routes and the two `.well-known` metadata paths. Then add `<MCP_BASE_URL>/mcp/gads` to your AI client like the hosted URL above.

**4. Check it**

```bash
curl https://mcp.example.com/mcp/gads           # health check: "ok"
python tests/test_annotations.py --env .env     # titles and read/write annotations of every tool
```

**Layout**

```
google_ads/   Google Ads server: tools (server.py), guarded writes (safe_writes.py), HTTP entry point (run.py), stdio entry point (stdio.py)
shared/       OAuth 2.1 provider, Google callback, SQLite token store, annotations, tool-call log, config
deploy/       systemd and nginx examples
tests/        annotation checks
```

**How it works:** the server is built on FastMCP (MCP Python SDK) and the official `google-ads` client library. It acts as an OAuth 2.1 authorization server for your AI client (dynamic client registration, PKCE) and hands the user on to Google's consent screen. Google tokens stay on the server; the client only gets its own MCP token. Each tool call uses the signed-in user's Google token and your developer token to query the Google Ads API and returns the result directly.

## Run locally over stdio (Docker or Python)

For MCP clients that start a local process instead of connecting to a URL. This mode has no OAuth server and no web host: it uses one Google account, given as a refresh token. Without any Google settings the server still starts and lists its 60 tools, so you can inspect it first.

```bash
docker build -t google-ads-mcp .
docker run -i --rm \
  -e GOOGLE_CLIENT_ID=... -e GOOGLE_CLIENT_SECRET=... -e GOOGLE_REFRESH_TOKEN=... -e GADS_DEVELOPER_TOKEN=... \
  google-ads-mcp

# or without Docker, after pip install -r requirements.txt
python google_ads/stdio.py
```

| Variable | Required | Meaning |
|---|---|---|
| `GOOGLE_CLIENT_ID` / `GOOGLE_CLIENT_SECRET` | to call tools | An OAuth client of your own (Google Cloud project with the Google Ads API enabled) |
| `GOOGLE_REFRESH_TOKEN` | to call tools | A refresh token of that client with the scope `https://www.googleapis.com/auth/adwords`. One way to get it: add `https://developers.google.com/oauthplayground` as a redirect URI of the client, then use the [OAuth 2.0 Playground](https://developers.google.com/oauthplayground) with "Use your own OAuth credentials" |
| `GADS_DEVELOPER_TOKEN` | yes | Your Google Ads API developer token |

Client configuration (Claude Desktop, Cursor and others use the same shape):

```json
{
  "mcpServers": {
    "google-ads-mcp": {
      "command": "docker",
      "args": ["run", "-i", "--rm", "-e", "GOOGLE_CLIENT_ID", "-e", "GOOGLE_CLIENT_SECRET", "-e", "GOOGLE_REFRESH_TOKEN", "-e", "GADS_DEVELOPER_TOKEN", "google-ads-mcp"],
      "env": { "GOOGLE_CLIENT_ID": "...", "GOOGLE_CLIENT_SECRET": "...", "GOOGLE_REFRESH_TOKEN": "...", "GADS_DEVELOPER_TOKEN": "..." }
    }
  }
}
```

## Glama

[![yusofansari/google-ads-mcp MCP server](https://glama.ai/mcp/servers/yusofansari/google-ads-mcp/badges/score.svg)](https://glama.ai/mcp/servers/yusofansari/google-ads-mcp)

This server is listed on [Glama](https://glama.ai/mcp/servers/yusofansari/google-ads-mcp). The listing lets you browse its tools, check its quality score and try it in the browser with the [MCP Inspector](https://glama.ai/mcp/inspector) before you install anything. The free hosted version is listed there as well: [SaveYourClicks Google Ads](https://glama.ai/mcp/connectors/com.saveyourclicks/google-ads).

## FAQ

**Is it really free?**
Yes. The hosted connector and the AI visibility check cost nothing, and the code is MIT-licensed. You do not need your own developer token for the hosted connector. Your AI client may limit custom connectors by plan (for example one custom connector on the Claude Free plan).

**Why does Google show an "unverified app" screen?**
`adwords` is a sensitive scope, and Google's review of it for this connector is still pending. Until it is finished, choose **Advanced**, then continue to SaveYourClicks.

**Can the AI change my campaigns without asking?**
No. Only the 10 write tools can change anything, and each one first returns a preview that Google has validated. The change happens only after you say yes, within the limits above. Reports, GAQL queries and every other tool are read-only.

**Is my data stored?**
No Google Ads data is stored. Only OAuth tokens, your account email, a log of tool names and arguments, and change records for write tools are kept. See [Privacy and security](#privacy-and-security).

**Does it work with manager (MCC) accounts?**
Yes. Client accounts under your manager account are reached automatically. See [Manager (MCC) accounts](#manager-mcc-accounts).

**Which AI clients work?**
Any client that supports remote MCP servers over Streamable HTTP with OAuth: Claude, ChatGPT, Grok Build (formerly Cursor), VS Code, Claude Code, Codex, Grok, Devin, Kilo Code, Cline and the others listed above.

**Is the AI visibility check in the open-source code?**
No. It runs on the hosted connector only, because it calls Outbloom's API with a private key. It measures ChatGPT; for other AI engines and ongoing tracking, see [Outbloom](https://outbloom.ai/ai-visibility).

**How do I disconnect?**
Remove the connector in your AI client and revoke access at [Google Account permissions](https://myaccount.google.com/permissions).

## Links

- Google Ads MCP connector page: [saveyourclicks.com/mcp/google-ads](https://saveyourclicks.com/mcp/google-ads/) (also in [Persian](https://saveyourclicks.com/mcp/google-ads/fa/) and [Arabic](https://saveyourclicks.com/mcp/google-ads/ar/))
- All SaveYourClicks MCP connectors: [saveyourclicks.com/mcp](https://saveyourclicks.com/mcp/)
- Privacy policy: [saveyourclicks.com/privacy](https://saveyourclicks.com/privacy/)

## Related servers

- [**google-search-console-mcp**](https://github.com/yusofansari/google-search-console-mcp): Google Search Console MCP server with Google AI Overviews data. Hosted connectors `https://saveyourclicks.com/mcp/gsc?via=github` (45 tools, read-only) and `https://saveyourclicks.com/mcp/gsc-full?via=github` (47 tools, with sitemap and property changes).
- [**google-analytics-mcp**](https://github.com/yusofansari/google-analytics-mcp): Google Analytics 4 MCP server. Hosted connector `https://saveyourclicks.com/mcp/ga4?via=github` (46 tools, read-only).

## License

[MIT](LICENSE)

## Author

**Yusof Ansari-Renani** — [saveyourclicks.com](https://saveyourclicks.com)

- [LinkedIn](https://www.linkedin.com/in/yusof-ansari-renani-325319222/)
- [Telegram](https://t.me/yusofansari)

---

*Keywords: Google Ads MCP, Google Ads MCP server, Google Ads MCP connector, remote MCP server, Claude connector, ChatGPT MCP, Grok Build MCP, Cursor MCP, VS Code MCP, Codex MCP, Model Context Protocol, Google Ads API, GAQL, MCC, PPC automation, AI visibility check, generative engine optimization, AI Google Ads management.*
