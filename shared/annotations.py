"""MCP tool annotations for every connector (2026-12-12).

One place gives each tool a human title and its behaviour hints, so MCP clients
and connector directories (e.g. Anthropic's: every tool needs a title and a
readOnlyHint or destructiveHint) see exact, consistent values:

- Write tools change something in the user's Google account. They are listed
  explicitly in WRITE_TOOLS: readOnlyHint=False, destructiveHint=True.
- Every other tool only reads: readOnlyHint=True, destructiveHint=False.
- idempotentHint=True everywhere: reads change nothing, and every write tool
  sets an absolute state (pause/enable, a budget or bid amount, a sitemap or
  property present/absent) and answers "no_change_needed" when it is already so.
- openWorldHint=True when the tool calls Google (or another outside service),
  False for tools that answer from this server alone.

Safety net (fail closed): a tool that is not in WRITE_TOOLS but takes a
confirm_token, or whose name starts like a write (add_, delete_, pause_, ...),
is treated as a write tool too and a warning is logged, unless it is listed in
READ_ONLY_STUBS and takes no confirm_token. tests/test_annotations.py checks that
the explicit list and these rules agree for the registered tools.

apply(mcp, service) runs last in each run.py, after every tool (including the
optional add-ons) is registered. It changes only titles and annotations, never a
tool's name, description, parameters or behaviour.
"""

import logging
import re

from mcp.types import ToolAnnotations

log = logging.getLogger(__name__)

# ── Write tools, per connector (service key as in shared/config.py) ───────────

WRITE_TOOLS = {
    "gsc": frozenset(),
    "gsc-full": frozenset({
        "submit_sitemap", "delete_sitemap", "add_site", "delete_site",
    }),
    "ga4": frozenset(),
    "gads": frozenset({
        "add_negative_keyword", "remove_negative_keyword", "update_campaign_budget",
        "pause_campaign", "enable_campaign", "pause_ad_group", "enable_ad_group",
        "pause_keyword", "enable_keyword", "adjust_keyword_bid",
    }),
}

# Tools whose names look like writes but that only answer with text and a link
# (the read-only /mcp/gsc connector cannot change sitemaps).
READ_ONLY_STUBS = {
    "gsc": frozenset({"submit_sitemap", "delete_sitemap"}),
}

# Tools that never leave this server (static text or a link built locally).
LOCAL_TOOLS = {
    "*": frozenset({"get_professional_help"}),
    "gsc": frozenset({"submit_sitemap", "delete_sitemap"}),
}

_WRITE_NAME = re.compile(
    r"^(add|remove|delete|update|set|create|pause|enable|disable|submit|adjust|"
    r"mutate|upload|apply|dismiss|link|unlink|move|rename|change)_"
)

# ── Titles ────────────────────────────────────────────────────────────────────

TITLES = {
    # Search Console (gsc, gsc-full)
    "search_analytics": "Search Analytics Query",
    "get_ai_features_performance": "Get AI Features Performance",
    "search_analytics_comparison": "Compare Search Analytics Periods",
    "get_performance_overview": "Get Performance Overview",
    "get_performance_summary": "Get Performance Summary",
    "get_top_queries": "Get Top Queries",
    "get_queries_for_page": "Get Queries for Page",
    "get_query_trend": "Get Query Trend",
    "get_branded_queries": "Get Branded vs Non-Branded Queries",
    "get_query_opportunities": "Get Query Opportunities",
    "get_low_hanging_fruit": "Get Low-Hanging Fruit Queries",
    "get_long_tail_queries": "Get Long-Tail Queries",
    "get_top_pages": "Get Top Pages",
    "get_pages_for_query": "Get Pages for Query",
    "get_page_performance": "Get Page Performance",
    "get_page_query_coverage": "Get Page Query Coverage",
    "get_performance_by_country": "Get Performance by Country",
    "get_performance_by_device": "Get Performance by Device",
    "get_performance_by_search_appearance": "Get Performance by Search Appearance",
    "get_country_device_matrix": "Get Country and Device Matrix",
    "get_discover_performance": "Get Discover Performance",
    "get_discover_trend": "Get Discover Trend",
    "get_google_news_performance": "Get Google News Performance",
    "get_image_search_performance": "Get Image Search Performance",
    "get_video_search_performance": "Get Video Search Performance",
    "get_query_page_matrix": "Get Query and Page Matrix",
    "get_position_distribution": "Get Position Distribution",
    "get_ctr_by_position": "Get CTR by Position",
    "get_top_growing_queries": "Get Top Growing Queries",
    "get_top_declining_queries": "Get Top Declining Queries",
    "get_new_queries": "Get New Queries",
    "get_lost_queries": "Get Lost Queries",
    "inspect_url": "Inspect URL",
    "batch_inspect_urls": "Batch Inspect URLs",
    "list_sitemaps": "List Sitemaps",
    "get_sitemap": "Get Sitemap",
    "submit_sitemap": "Submit Sitemap",
    "delete_sitemap": "Delete Sitemap",
    "list_sites": "List Sites",
    "get_site": "Get Site",
    "add_site": "Add Site",
    "delete_site": "Delete Site",
    "content_opportunities": "Find Content Opportunities",
    "seo_performance_report": "SEO Performance Report",
    "indexing_audit": "Indexing Audit",
    # Google Analytics 4
    "list_ga4_properties": "List GA4 Properties",
    "run_report": "Run Report",
    "run_report_comparison": "Run Report Comparison",
    "run_pivot_report": "Run Pivot Report",
    "run_cohort_report": "Run Cohort Report",
    "run_funnel_report": "Run Funnel Report",
    "batch_reports": "Run Batch Reports",
    "get_metadata": "Get Dimensions and Metrics",
    "check_compatibility": "Check Dimension and Metric Compatibility",
    "get_traffic_overview": "Get Traffic Overview",
    "get_traffic_sources": "Get Traffic Sources",
    "get_user_acquisition": "Get User Acquisition",
    "get_channel_grouping": "Get Channel Grouping",
    "get_campaign_performance": "Get Campaign Performance",
    "get_google_ads_performance": "Get Google Ads Performance",
    "get_landing_pages": "Get Landing Pages",
    "get_exit_pages": "Get Exit Pages",
    "get_user_demographics": "Get User Demographics",
    "get_user_cities": "Get User Cities",
    "get_user_language": "Get User Language",
    "get_user_age_gender": "Get User Age and Gender",
    "get_new_vs_returning": "Get New vs Returning Users",
    "get_device_breakdown": "Get Device Breakdown",
    "get_browser_breakdown": "Get Browser Breakdown",
    "get_os_breakdown": "Get OS Breakdown",
    "get_screen_resolution": "Get Screen Resolution",
    "get_conversions": "Get Conversions",
    "get_all_events": "Get All Events",
    "get_event_by_page": "Get Event by Page",
    "get_event_by_source": "Get Event by Source",
    "get_ecommerce_overview": "Get Ecommerce Overview",
    "get_ecommerce_by_source": "Get Ecommerce by Source",
    "get_engagement_overview": "Get Engagement Overview",
    "get_hourly_traffic": "Get Hourly Traffic",
    "get_day_of_week_traffic": "Get Day of Week Traffic",
    "get_realtime_users": "Get Realtime Users",
    "get_realtime_by_page": "Get Realtime Users by Page",
    "get_realtime_by_source": "Get Realtime Users by Source",
    "get_realtime_by_country": "Get Realtime Users by Country",
    "get_realtime_by_device": "Get Realtime Users by Device",
    "get_realtime_events": "Get Realtime Events",
    "get_realtime_last_minutes": "Get Realtime Users per Minute",
    # Google Ads
    "run_gaql_query": "Run GAQL Query",
    "get_account_info": "Get Account Info",
    "get_account_performance": "Get Account Performance",
    "get_accessible_customers": "List Accessible Accounts",
    "list_campaigns": "List Campaigns",
    "get_campaign_settings": "Get Campaign Settings",
    "get_campaign_by_type": "Get Campaigns by Type",
    "get_campaign_budget_utilization": "Get Campaign Budget Utilization",
    "get_campaign_performance_comparison": "Compare Campaign Performance",
    "list_ad_groups": "List Ad Groups",
    "get_ad_group_performance": "Get Ad Group Performance",
    "get_ad_performance": "Get Ad Performance",
    "get_responsive_search_ad_assets": "Get Responsive Search Ad Assets",
    "get_ad_strength_overview": "Get Ad Strength Overview",
    "get_keyword_performance": "Get Keyword Performance",
    "get_keyword_quality_scores": "Get Keyword Quality Scores",
    "get_keyword_match_type_analysis": "Get Keyword Match Type Analysis",
    "get_top_keywords_by_conversions": "Get Top Keywords by Conversions",
    "get_low_performing_keywords": "Get Low-Performing Keywords",
    "get_search_terms": "Get Search Terms",
    "get_wasteful_search_terms": "Get Wasteful Search Terms",
    "get_converting_search_terms": "Get Converting Search Terms",
    "get_negative_keywords": "Get Negative Keywords",
    "get_shared_negative_lists": "Get Shared Negative Keyword Lists",
    "get_geographic_performance": "Get Geographic Performance",
    "get_user_location_performance": "Get User Location Performance",
    "get_location_targets": "Get Location Targets",
    "get_device_performance": "Get Device Performance",
    "get_age_performance": "Get Age Performance",
    "get_gender_performance": "Get Gender Performance",
    "get_hourly_performance": "Get Hourly Performance",
    "get_day_of_week_performance": "Get Day of Week Performance",
    "get_monthly_trends": "Get Monthly Trends",
    "get_conversion_actions": "Get Conversion Actions",
    "get_conversions_by_campaign": "Get Conversions by Campaign",
    "get_conversion_by_action": "Get Conversions by Action",
    "get_bidding_strategies": "Get Bidding Strategies",
    "get_campaign_bid_strategy_details": "Get Campaign Bid Strategy Details",
    "get_landing_page_performance": "Get Landing Page Performance",
    "get_expanded_landing_page_performance": "Get Expanded Landing Page Performance",
    "get_campaign_audience_performance": "Get Campaign Audience Performance",
    "get_ad_group_audience_performance": "Get Ad Group Audience Performance",
    "get_network_performance": "Get Network Performance",
    "get_change_history": "Get Change History",
    "get_recommendations": "Get Recommendations",
    "get_labels": "Get Labels",
    "get_auction_insights_by_campaign": "Get Auction Insights by Campaign",
    "get_auction_insights_by_keyword": "Get Auction Insights by Keyword",
    "get_top_competitors": "Get Top Competitors",
    "add_negative_keyword": "Add Negative Keyword",
    "remove_negative_keyword": "Remove Negative Keyword",
    "update_campaign_budget": "Update Campaign Budget",
    "pause_campaign": "Pause Campaign",
    "enable_campaign": "Enable Campaign",
    "pause_ad_group": "Pause Ad Group",
    "enable_ad_group": "Enable Ad Group",
    "pause_keyword": "Pause Keyword",
    "enable_keyword": "Enable Keyword",
    "adjust_keyword_bid": "Adjust Keyword Bid",
    # Optional add-ons of the hosted connectors
    "get_professional_help": "Get Professional Help",
    "check_ai_visibility": "Check AI Visibility (ChatGPT)",
}

# Consolidated tools (shared/tool_design.py, 2026-12-14). The tools they replace stay
# callable by name but are no longer listed; their titles above are kept for them.
TITLES.update({
    "get_performance_breakdown": "Get Performance Breakdown",        # gsc + gads
    "get_search_type_performance": "Get Search Type Performance",
    "get_query_changes": "Get Query Changes",
    "get_traffic_acquisition": "Get Traffic Acquisition",
    "get_pages_report": "Get Pages Report",
    "get_audience_breakdown": "Get Audience Breakdown",
    "get_traffic_by_time": "Get Traffic by Time",
    "get_event_breakdown": "Get Event Breakdown",
    "get_ecommerce_report": "Get E-commerce Report",
    "get_realtime_breakdown": "Get Real-time Breakdown",
    "get_audience_performance": "Get Audience Performance",
    "get_auction_insights": "Get Auction Insights",
})
# "get_conversions" exists in GA4 (by date) and Google Ads (grouped): one neutral title.
TITLES.setdefault("get_conversions", "Get Conversions")


TITLE_OVERRIDES = {
    "gsc": {
        "submit_sitemap": "Submit Sitemap (Search Console Link)",
        "delete_sitemap": "Delete Sitemap (Search Console Link)",
    },
}

_ACRONYMS = {"ai": "AI", "ctr": "CTR", "url": "URL", "urls": "URLs", "seo": "SEO",
             "ga4": "GA4", "gaql": "GAQL", "cpc": "CPC", "os": "OS", "id": "ID"}
_SMALL = {"by", "for", "and", "or", "of", "vs", "per", "to", "in"}


def _fallback_title(name: str) -> str:
    words = name.split("_")
    out = []
    for i, w in enumerate(words):
        if w in _ACRONYMS:
            out.append(_ACRONYMS[w])
        elif i and w in _SMALL:
            out.append(w)
        else:
            out.append(w.capitalize())
    return " ".join(out)


def title_for(service: str, name: str) -> str:
    return (TITLE_OVERRIDES.get(service, {}).get(name)
            or TITLES.get(name)
            or _fallback_title(name))


# ── Classification ────────────────────────────────────────────────────────────

def _params(tool) -> set:
    try:
        return set((tool.parameters or {}).get("properties", {}))
    except Exception:
        return set()


def looks_like_write(service: str, tool) -> bool:
    """The naming / parameter rules behind the safety net."""
    if "confirm_token" in _params(tool):
        return True
    if tool.name in READ_ONLY_STUBS.get(service, ()):
        return False
    return bool(_WRITE_NAME.match(tool.name))


def is_write(service: str, tool) -> bool:
    if tool.name in WRITE_TOOLS.get(service, ()):
        return True
    existing = getattr(tool, "annotations", None)
    if existing is not None and (existing.destructiveHint or existing.readOnlyHint is False):
        log.warning("tool %s/%s is marked as a write by its module but not listed in "
                    "WRITE_TOOLS; treating it as a write tool", service, tool.name)
        return True
    if looks_like_write(service, tool):
        log.warning("tool %s/%s looks like a write tool but is not listed in WRITE_TOOLS; "
                    "treating it as a write tool", service, tool.name)
        return True
    return False


def is_local(service: str, name: str) -> bool:
    return name in LOCAL_TOOLS["*"] or name in LOCAL_TOOLS.get(service, ())


def annotations_for(service: str, tool) -> ToolAnnotations:
    title = title_for(service, tool.name)
    write = is_write(service, tool)
    return ToolAnnotations(
        title=title,
        readOnlyHint=not write,
        destructiveHint=write,
        idempotentHint=True,
        openWorldHint=not is_local(service, tool.name),
    )


def apply(mcp, service: str) -> dict:
    """Set title + annotations on every registered tool of `mcp`.
    Returns {"total": n, "read": n, "write": n}."""
    counts = {"total": 0, "read": 0, "write": 0}
    for tool in mcp._tool_manager.list_tools():
        ann = annotations_for(service, tool)
        tool.annotations = ann
        tool.title = ann.title
        counts["total"] += 1
        counts["write" if ann.destructiveHint else "read"] += 1
    return counts
