"""Tool design layer for the MCP servers (2026-12-14).

Runs in each run.py / stdio.py after every tool is registered and before
shared/annotations.apply(). Three jobs, following MCP tool-design practice
(and the Glama TDQS / server-coherence review of 2026-12-13):

1. Consolidation. Single-dimension report tools of the same kind become one
   tool with a selector parameter (e.g. Google Ads age / gender / device /
   hour ... -> get_performance_breakdown(dimension=...)). The old tools stay
   registered in memory but are no longer listed: a client that still calls an
   old name (a cached tool list, a saved prompt) gets exactly the old tool, and
   the new tool routes each selector value to that same old tool, so both give
   byte-identical results. Nothing about the Google API calls changes.
2. Parameter documentation. Every parameter of every listed tool gets a
   description in its JSON schema (formats, defaults, where IDs come from).
   Existing descriptions are kept.
3. Tool descriptions. Every listed read tool gets a description that says what
   it returns, its defaults, when to use it and which sibling tool to use
   instead. Write tools and the optional add-ons (help, AI visibility, the
   read-only sitemap stubs) keep their own texts: those depend on settings of
   the connector variant (e.g. WRITE_DOC_STYLE for the Claude directory).

apply() never changes behaviour of a tool that is called by its old name.
"""

import logging
from dataclasses import dataclass, field
from typing import Annotated, Any, Callable, Literal

from pydantic import Field

from mcp.server.fastmcp.exceptions import ToolError
from mcp.server.fastmcp.tools.base import Tool

log = logging.getLogger(__name__)

# Connector key (shared/config.py service) -> design family.
BASE = {"gsc": "gsc", "gsc-full": "gsc", "ga4": "ga4", "gads": "gads"}

# Tools whose texts are owned elsewhere (variant-dependent or write tools).
KEEP_DESCRIPTION = frozenset({
    "check_ai_visibility", "get_professional_help",
    "submit_sitemap", "delete_sitemap", "add_site", "delete_site",
    "add_negative_keyword", "remove_negative_keyword", "update_campaign_budget",
    "pause_campaign", "enable_campaign", "pause_ad_group", "enable_ad_group",
    "pause_keyword", "enable_keyword", "adjust_keyword_bid",
})


def _routed(*_a, **_k):  # pragma: no cover - never called, the router intercepts
    raise ToolError("internal: consolidated tool called without the router")


# ══════════════════════════════════════════════════════════════════════════════
# 1. Consolidated tools: signature (schema) + description; routing table below
# ══════════════════════════════════════════════════════════════════════════════

_DATE = "Date as YYYY-MM-DD or relative: 'today', 'yesterday' or 'NdaysAgo' (e.g. '28daysAgo')."
_DEF = "Empty = the report's own default (see the tool description)."

# ── Search Console ───────────────────────────────────────────────────────────

def gsc_get_performance_breakdown(
    site_url: str,
    dimension: Annotated[Literal["country", "device", "search_appearance", "country_device"], Field(
        description="'country' (ISO 3166-1 alpha-3 codes such as 'usa'), 'device' (DESKTOP, MOBILE, TABLET), "
                    "'search_appearance' (rich result and feature types) or 'country_device' (every country x device pair).")],
    start_date: Annotated[str | None, Field(description=_DATE + " Default '28daysAgo'.")] = None,
    end_date: Annotated[str | None, Field(description=_DATE + " Default '3daysAgo' (Search Console data lags 2-3 days).")] = None,
    limit: Annotated[int | None, Field(description="Maximum rows for 'country' (default 30) and 'country_device' (default 50). "
                                                   "'device' and 'search_appearance' always return every value.")] = None,
    search_type: Annotated[str | None, Field(description="'web' (default), 'image', 'video', 'news', 'discover' or 'googleNews'.")] = None,
    filters: Annotated[Any, Field(description="Optional dimension filters for 'country' and 'device' "
                                              "(same syntax as search_analytics).")] = None,
) -> Any:
    """Clicks, impressions, CTR and average position of the property split by one dimension: country, device, search appearance (rich results such as review snippets, FAQ or video) or every country x device pair. Default: the 28 days ending 3 days ago, web search. Use it to compare markets, devices or result types; for queries or pages use get_top_queries or get_top_pages, for any other grouping or several dimensions at once use search_analytics."""
    return _routed()


def gsc_get_search_type_performance(
    site_url: str,
    search_type: Annotated[Literal["image", "video", "google_news", "discover"], Field(
        description="'image' (Google Images) and 'video' (video results) return rows by query; "
                    "'google_news' (news.google.com and the Google News app) and 'discover' (Google Discover) "
                    "return rows by page, because Google reports no queries there.")],
    start_date: Annotated[str | None, Field(description=_DATE + " Default '28daysAgo'.")] = None,
    end_date: Annotated[str | None, Field(description=_DATE + " Default '3daysAgo'.")] = None,
    limit: Annotated[int | None, Field(description="Maximum rows (default 50).")] = None,
) -> Any:
    """Clicks, impressions, CTR and position in one Google surface other than web search: Google Images or video results (rows by query), Google News or Google Discover (rows by page). Default: 50 rows, the 28 days ending 3 days ago. Use it to see traffic from those surfaces; for the News tab inside Google Search or a custom grouping use search_analytics with that search_type, for Discover by day use get_discover_trend."""
    return _routed()


def gsc_get_query_changes(
    site_url: str,
    change: Annotated[Literal["growing", "declining", "new", "lost"], Field(
        description="'growing' / 'declining': queries with the largest gain / loss; "
                    "'new': queries with clicks now but not in the previous period; "
                    "'lost': queries with clicks in the previous period but none now.")],
    days: Annotated[int | None, Field(description="Length of each period in days (default 28). The current period "
                                                  "ends 3 days ago and is compared with the N days before it.")] = None,
    limit: Annotated[int | None, Field(description="Maximum rows (default 50).")] = None,
    min_impressions: Annotated[int | None, Field(description="For 'growing' and 'declining': minimum impressions "
                                                             "in either period (default 10).")] = None,
    min_clicks: Annotated[int | None, Field(description="For 'new' and 'lost': minimum clicks in the period where "
                                                        "the query has data (default 1).")] = None,
    search_type: Annotated[str | None, Field(description="'web' (default), 'image' or 'video'.")] = None,
) -> Any:
    """Query-level changes between the last N days (default 28, ending 3 days ago) and the N days before: the queries growing or declining the most, the new queries and the lost queries, with clicks, impressions, CTR and position for both periods. Default: 50 rows. Use it to explain a traffic change; for a custom two-period comparison of any dimension use search_analytics_comparison, for one query over time use get_query_trend."""
    return _routed()


# ── GA4 ──────────────────────────────────────────────────────────────────────

_PROP = "Numeric GA4 property ID, e.g. '123456789' (without 'properties/'). Get it from list_ga4_properties."


def ga4_get_traffic_acquisition(
    property_id: Annotated[str, Field(description=_PROP)],
    group_by: Annotated[Literal["source_medium", "channel_group", "campaign"], Field(
        description="'source_medium' (e.g. google / organic), 'channel_group' (GA4 default channel group: "
                    "Organic Search, Paid Search, Direct ...) or 'campaign' (UTM / Ads campaign name).")],
    start_date: Annotated[str | None, Field(description=_DATE + " Default '7daysAgo'.")] = None,
    end_date: Annotated[str | None, Field(description=_DATE + " Default 'yesterday'.")] = None,
    limit: Annotated[int | None, Field(description="Maximum rows (default 20).")] = None,
) -> Any:
    """Sessions, users, engagement and conversions split by session source / medium, by default channel group or by campaign (session-level attribution: every visit counts where it came from). Default: 20 rows, last 7 days. Use it to see where traffic comes from; for how users were first acquired use get_user_acquisition, for Google Ads keywords and ad groups use get_google_ads_performance."""
    return _routed()


def ga4_get_pages_report(
    property_id: Annotated[str, Field(description=_PROP)],
    page_type: Annotated[Literal["all", "landing", "exit"], Field(
        description="'all' (pages by views), 'landing' (pages where sessions start) or 'exit' (pages where sessions end).")],
    start_date: Annotated[str | None, Field(description=_DATE + " Default '7daysAgo'.")] = None,
    end_date: Annotated[str | None, Field(description=_DATE + " Default 'yesterday'.")] = None,
    limit: Annotated[int | None, Field(description="Maximum rows (default 20).")] = None,
) -> Any:
    """Page report with engagement metrics: all pages ranked by views, landing pages (where sessions start) or exit pages (where sessions end). Default: 20 rows, last 7 days. For one page day by day use get_page_performance; for an event split by page use get_event_breakdown."""
    return _routed()


def ga4_get_audience_breakdown(
    property_id: Annotated[str, Field(description=_PROP)],
    dimension: Annotated[Literal["country", "city", "language", "age_gender", "new_vs_returning",
                                 "device", "browser", "os", "screen_resolution"], Field(
        description="Who the users are: 'country', 'city', 'language', 'age_gender' (needs Google Signals), "
                    "'new_vs_returning'; what they use: 'device' (desktop / mobile / tablet), 'browser', 'os', "
                    "'screen_resolution'.")],
    start_date: Annotated[str | None, Field(description=_DATE + " Default '7daysAgo'.")] = None,
    end_date: Annotated[str | None, Field(description=_DATE + " Default 'yesterday'.")] = None,
    limit: Annotated[int | None, Field(description="Maximum rows: default 20 (country, city, language), 15 (browser, "
                                                   "os, screen_resolution); age_gender, new_vs_returning and device "
                                                   "return every value.")] = None,
    country: Annotated[str | None, Field(description="Only for 'city': limit to one country, written as GA4 reports it "
                                                     "(English name, e.g. 'United States').")] = None,
) -> Any:
    """Users, sessions and engagement split by one audience or technology dimension: country, city, language, age and gender (needs Google Signals), new vs returning, device category, browser, operating system or screen resolution. Default: last 7 days. Use it to profile the audience; for several dimensions in one table use run_report or run_pivot_report."""
    return _routed()


def ga4_get_traffic_by_time(
    property_id: Annotated[str, Field(description=_PROP)],
    granularity: Annotated[Literal["hour", "day_of_week"], Field(
        description="'hour' (0-23, property time zone) or 'day_of_week'.")],
    start_date: Annotated[str | None, Field(description=_DATE + " Default '7daysAgo' for hour, '30daysAgo' for day_of_week.")] = None,
    end_date: Annotated[str | None, Field(description=_DATE + " Default 'yesterday'.")] = None,
) -> Any:
    """Sessions, users and engagement by hour of day or by day of week, to find peak times (property time zone). Default: last 7 days for hours, last 30 days for weekdays. For a day-by-day series use get_traffic_overview."""
    return _routed()


def ga4_get_event_breakdown(
    property_id: Annotated[str, Field(description=_PROP)],
    event_name: Annotated[str, Field(description="GA4 event name exactly as collected, e.g. 'page_view', 'purchase', "
                                                 "'sign_up' (see get_all_events).")],
    by: Annotated[Literal["page", "source"], Field(description="'page' (page path) or 'source' (session source / medium).")],
    start_date: Annotated[str | None, Field(description=_DATE + " Default '7daysAgo'.")] = None,
    end_date: Annotated[str | None, Field(description=_DATE + " Default 'yesterday'.")] = None,
    limit: Annotated[int | None, Field(description="Maximum rows (default 20).")] = None,
) -> Any:
    """Event count and users of one event split by page path or by traffic source, to see where an action happens or which channels drive it. Default: 20 rows, last 7 days. For the list of all events use get_all_events; for conversions by day use get_conversions."""
    return _routed()


def ga4_get_ecommerce_report(
    property_id: Annotated[str, Field(description=_PROP)],
    group_by: Annotated[Literal["date", "source"], Field(description="'date' (one row per day) or 'source' "
                                                                     "(session source / medium).")],
    start_date: Annotated[str | None, Field(description=_DATE + " Default '7daysAgo'.")] = None,
    end_date: Annotated[str | None, Field(description=_DATE + " Default 'yesterday'.")] = None,
    limit: Annotated[int | None, Field(description="Maximum rows for 'source' (default 20).")] = None,
) -> Any:
    """E-commerce results (purchase revenue, transactions, average purchase value) per day or per traffic source. Default: last 7 days. Needs GA4 e-commerce events (purchase); otherwise the rows are empty."""
    return _routed()


def ga4_get_realtime_breakdown(
    property_id: Annotated[str, Field(description=_PROP)],
    dimension: Annotated[Literal["page", "country", "device", "event"], Field(
        description="'page' (screen / page title), 'country', 'device' (device category) or 'event' (event name with counts).")],
) -> Any:
    """Users active in the last 30 minutes split by page, country, device category or event (GA4 Realtime API; it has no traffic-source dimension). For the total use get_realtime_users; for minute by minute use get_realtime_last_minutes."""
    return _routed()


# ── Google Ads ───────────────────────────────────────────────────────────────

_CID = ("Google Ads account ID: 10 digits, dashes optional (e.g. '123-456-7890'). Required; get it from "
        "get_accessible_customers. Client accounts under a manager (MCC) work directly.")


def gads_get_performance_breakdown(
    customer_id: Annotated[str, Field(description=_CID)],
    dimension: Annotated[Literal["age", "gender", "device", "hour", "day_of_week", "network", "month",
                                 "country", "user_location"], Field(
        description="'age' (18-24 ... 65+, UNDETERMINED), 'gender', 'device' (DESKTOP, MOBILE, TABLET ...), "
                    "'hour' (0-23), 'day_of_week', 'network' (Search, Search partners, Display, YouTube ...), "
                    "'month' (monthly totals), 'country' (where ads were shown: user location or area of interest) "
                    "or 'user_location' (the user's physical location only).")],
    start_date: Annotated[str | None, Field(description=_DATE + " Default '30daysAgo' ('7daysAgo' for hour). "
                                                                "Not used by 'month'.")] = None,
    end_date: Annotated[str | None, Field(description=_DATE + " Default 'yesterday'. Not used by 'month'.")] = None,
    campaign_id: Annotated[str | None, Field(description="Numeric campaign ID (see list_campaigns) to limit the "
                                                          "report to one campaign. Not used by 'network' and 'month'.")] = None,
    limit: Annotated[int | None, Field(description="Maximum rows for 'country' and 'user_location' (default 100).")] = None,
    months: Annotated[int | None, Field(description="Only for 'month': number of past months (default 6).")] = None,
) -> Any:
    """Impressions, clicks, cost, conversions, CTR, CPC and cost per conversion split by one segment: age, gender, device, hour of day, day of week, ad network, month, country (where ads were shown) or user location (physical location). Costs are in the account currency. Default: last 30 days to yesterday. Use it for bid adjustments and targeting decisions; for campaigns, ad groups or keywords use their own performance tools."""
    return _routed()


def gads_get_landing_page_performance(
    customer_id: Annotated[str, Field(description=_CID)],
    url_type: Annotated[Literal["final", "expanded"], Field(
        description="'final' (default): the final URL as set in the ad; 'expanded': the full URL users landed on, "
                    "including tracking and ValueTrack parameters.")] = "final",
    start_date: Annotated[str | None, Field(description=_DATE + " Default '30daysAgo'.")] = None,
    end_date: Annotated[str | None, Field(description=_DATE + " Default 'yesterday'.")] = None,
    limit: Annotated[int | None, Field(description="Maximum rows (default 100).")] = None,
) -> Any:
    """Impressions, clicks, cost, conversions, value, CTR and cost per conversion per landing page, by final URL or by expanded URL (with parameters). Default: final URLs, 100 rows, last 30 days to yesterday. Use it to compare landing pages; for on-site behaviour after the click use GA4."""
    return _routed()


def gads_get_audience_performance(
    customer_id: Annotated[str, Field(description=_CID)],
    level: Annotated[Literal["campaign", "ad_group"], Field(
        description="'campaign' (audiences added to campaigns) or 'ad_group' (audiences added to ad groups).")],
    start_date: Annotated[str | None, Field(description=_DATE + " Default '30daysAgo'.")] = None,
    end_date: Annotated[str | None, Field(description=_DATE + " Default 'yesterday'.")] = None,
    campaign_id: Annotated[str | None, Field(description="Numeric campaign ID (see list_campaigns) to limit the report.")] = None,
) -> Any:
    """Performance of the audience segments added to campaigns or ad groups (observation or targeting): impressions, clicks, cost, conversions and CTR per segment. Default: last 30 days to yesterday. Use it to judge remarketing, in-market or custom segments; for age, gender or device use get_performance_breakdown."""
    return _routed()


def gads_get_auction_insights(
    customer_id: Annotated[str, Field(description=_CID)],
    level: Annotated[Literal["campaign", "keyword"], Field(description="'campaign' or 'keyword'.")],
    start_date: Annotated[str | None, Field(description=_DATE + " Default '30daysAgo'.")] = None,
    end_date: Annotated[str | None, Field(description=_DATE + " Default 'yesterday'.")] = None,
    campaign_id: Annotated[str | None, Field(description="Numeric campaign ID to limit the report.")] = None,
    ad_group_id: Annotated[str | None, Field(description="Only for 'keyword': numeric ad group ID to limit the report.")] = None,
) -> Any:
    """Auction Insights per campaign or per keyword: the competitor domains in your auctions with impression share, overlap rate, position-above rate, top-of-page and absolute-top rates and outranking share. Default: last 30 days to yesterday. Google only returns this data to accounts with Auction Insights access. For one ranked list across all campaigns use get_top_competitors."""
    return _routed()


def gads_get_conversions(
    customer_id: Annotated[str, Field(description=_CID)],
    group_by: Annotated[Literal["campaign", "action"], Field(
        description="'campaign' (conversions per campaign) or 'action' (per conversion action, e.g. purchase, lead form).")],
    start_date: Annotated[str | None, Field(description=_DATE + " Default '30daysAgo'.")] = None,
    end_date: Annotated[str | None, Field(description=_DATE + " Default 'yesterday'.")] = None,
) -> Any:
    """Conversions, conversion value and cost per conversion grouped by campaign or by conversion action. Default: last 30 days to yesterday. For the configuration of conversion actions (type, counting, status) use get_conversion_actions."""
    return _routed()


@dataclass
class Family:
    stub: Callable
    name: str
    selector: str
    choices: dict                     # selector value -> old tool name
    default: str | None = None        # selector default (only when the new name equals an old one)


FAMILIES: dict[str, list[Family]] = {
    "gsc": [
        Family(gsc_get_performance_breakdown, "get_performance_breakdown", "dimension", {
            "country": "get_performance_by_country", "device": "get_performance_by_device",
            "search_appearance": "get_performance_by_search_appearance", "country_device": "get_country_device_matrix"}),
        Family(gsc_get_search_type_performance, "get_search_type_performance", "search_type", {
            "image": "get_image_search_performance", "video": "get_video_search_performance",
            "google_news": "get_google_news_performance", "discover": "get_discover_performance"}),
        Family(gsc_get_query_changes, "get_query_changes", "change", {
            "growing": "get_top_growing_queries", "declining": "get_top_declining_queries",
            "new": "get_new_queries", "lost": "get_lost_queries"}),
    ],
    "ga4": [
        Family(ga4_get_traffic_acquisition, "get_traffic_acquisition", "group_by", {
            "source_medium": "get_traffic_sources", "channel_group": "get_channel_grouping",
            "campaign": "get_campaign_performance"}),
        Family(ga4_get_pages_report, "get_pages_report", "page_type", {
            "all": "get_top_pages", "landing": "get_landing_pages", "exit": "get_exit_pages"}),
        Family(ga4_get_audience_breakdown, "get_audience_breakdown", "dimension", {
            "country": "get_user_demographics", "city": "get_user_cities", "language": "get_user_language",
            "age_gender": "get_user_age_gender", "new_vs_returning": "get_new_vs_returning",
            "device": "get_device_breakdown", "browser": "get_browser_breakdown", "os": "get_os_breakdown",
            "screen_resolution": "get_screen_resolution"}),
        Family(ga4_get_traffic_by_time, "get_traffic_by_time", "granularity", {
            "hour": "get_hourly_traffic", "day_of_week": "get_day_of_week_traffic"}),
        Family(ga4_get_event_breakdown, "get_event_breakdown", "by", {
            "page": "get_event_by_page", "source": "get_event_by_source"}),
        Family(ga4_get_ecommerce_report, "get_ecommerce_report", "group_by", {
            "date": "get_ecommerce_overview", "source": "get_ecommerce_by_source"}),
        Family(ga4_get_realtime_breakdown, "get_realtime_breakdown", "dimension", {
            "page": "get_realtime_by_page", "country": "get_realtime_by_country",
            "device": "get_realtime_by_device", "event": "get_realtime_events"}),
    ],
    "gads": [
        Family(gads_get_performance_breakdown, "get_performance_breakdown", "dimension", {
            "age": "get_age_performance", "gender": "get_gender_performance", "device": "get_device_performance",
            "hour": "get_hourly_performance", "day_of_week": "get_day_of_week_performance",
            "network": "get_network_performance", "month": "get_monthly_trends",
            "country": "get_geographic_performance", "user_location": "get_user_location_performance"}),
        Family(gads_get_landing_page_performance, "get_landing_page_performance", "url_type", {
            "final": "get_landing_page_performance", "expanded": "get_expanded_landing_page_performance"},
            default="final"),
        Family(gads_get_audience_performance, "get_audience_performance", "level", {
            "campaign": "get_campaign_audience_performance", "ad_group": "get_ad_group_audience_performance"}),
        Family(gads_get_auction_insights, "get_auction_insights", "level", {
            "campaign": "get_auction_insights_by_campaign", "keyword": "get_auction_insights_by_keyword"}),
        Family(gads_get_conversions, "get_conversions", "group_by", {
            "campaign": "get_conversions_by_campaign", "action": "get_conversion_by_action"}),
    ],
}

# Not listed any more, still callable by name (the listed tool covers it).
HIDDEN_ONLY = {
    # get_campaign_settings returns the same bidding fields (plus budget and networks);
    # only the retired Enhanced CPC flag is extra here.
    "gads": frozenset({"get_campaign_bid_strategy_details"}),
    # GA4's Realtime API has no source dimension: the old tool always failed (see UNSUPPORTED).
    "ga4": frozenset({"get_realtime_by_source"}),
}

# Old names that fail by design: a clear answer instead of an API error.
UNSUPPORTED = {
    "ga4": {
        "get_realtime_by_source": (
            "GA4's Realtime API has no traffic-source dimension, so real-time users cannot be split by "
            "source. Use get_realtime_breakdown (page, country, device or event) for the last 30 minutes, "
            "or get_traffic_acquisition for sources over days."),
    },
}


# ══════════════════════════════════════════════════════════════════════════════
# 2. Parameter documentation (generic per design family, then per tool)
# ══════════════════════════════════════════════════════════════════════════════

_GSC_SEARCH_TYPE = ("Search Console result type: 'web' (default), 'image', 'video', 'news' (News tab in Google "
                    "Search), 'discover' (Google Discover) or 'googleNews' (news.google.com and the Google News app). "
                    "Discover and googleNews have no query data.")
_GSC_FILTERS = ("Optional dimension filters. One filter: {\"dimension\": \"query\", \"operator\": \"contains\", "
                "\"expression\": \"shoes\"}; a list of filters = AND; a list of lists = OR groups. Operators: contains, "
                "equals, notContains, notEquals, includingRegex, excludingRegex. Dimensions: query, page, country "
                "(ISO alpha-3, e.g. 'usa'), device (DESKTOP, MOBILE, TABLET), searchAppearance.")
_GA4_FILTER = ("Optional GA4 filter as a dict: {\"field\": \"country\", \"match\": \"United States\"}, "
               "{\"field\": \"pagePath\", \"contains\": \"/blog\"}, {\"field\": \"pagePath\", \"regex\": \"^/p/\"}, "
               "{\"field\": \"eventName\", \"in_list\": [\"sign_up\", \"purchase\"]}, numeric {\"field\": \"sessions\", "
               "\"numeric_gt\": 10} (also numeric_eq, numeric_lt, between_from / between_to); combine with "
               "{\"and\": [...]}, {\"or\": [...]}, {\"not\": {...}}.")

PARAM_DOCS = {
    "gsc": {
        "site_url": "Search Console property exactly as list_sites returns it: a Domain property such as "
                    "'sc-domain:example.com' or a URL-prefix property such as 'https://www.example.com/' "
                    "(with the trailing slash).",
        "start_date": _DATE + " Search Console data lags 2-3 days.",
        "end_date": _DATE + " Search Console data lags 2-3 days, so '3daysAgo' is the usual end.",
        "search_type": _GSC_SEARCH_TYPE,
        "filters": _GSC_FILTERS,
        "limit": "Maximum number of rows to return.",
        "row_limit": "Maximum number of rows to return.",
        "start_row": "Zero-based row offset for paging through results (use with row_limit).",
        "dimensions": "Dimensions to group by, up to 3: 'date', 'query', 'page', 'country', 'device', "
                      "'searchAppearance'. Example: [\"query\", \"page\"].",
        "aggregation_type": "'auto' (default), 'byPage' (count each page separately) or 'byProperty' "
                            "(one result per query for the whole property).",
        "data_state": "'final' (default, finished data only) or 'all' (also the newest, still changing days).",
        "page_url": "Page to analyse: a full URL ('https://example.com/page') or a URL part / path ('/blog/').",
        "query_text": "The search query to analyse, e.g. 'running shoes'.",
        "match_type": "'equals' (default, the exact query) or 'contains' (every query containing the text).",
        "brand_terms": "Words that mark a query as branded, e.g. [\"acme\", \"acme shop\"]; matching is "
                       "case-insensitive 'contains'.",
        "min_impressions": "Only rows with at least this many impressions.",
        "max_ctr": "Only rows with a CTR at or below this value, as a fraction (0.03 = 3%).",
        "min_position": "Only rows with an average position at or above this value (1 = top result).",
        "max_position": "Only rows with an average position at or below this value.",
        "min_words": "Only queries with at least this many words.",
        "min_clicks": "Only queries with at least this many clicks.",
        "days": "Length of each period in days; the current period ends 3 days ago (data lag) and is compared "
                "with the N days before it.",
        "url": "Full URL to inspect, inside the property (e.g. 'https://example.com/page').",
        "urls": "Full URLs to inspect, all inside the property; up to 50 recommended per call.",
        "sitemap_url": "Full sitemap URL exactly as submitted, e.g. 'https://example.com/sitemap.xml' (see list_sitemaps).",
        "top_n": "Number of pages with the most impressions to inspect (max 50).",
        "period1_start": "Start of the older period. " + _DATE,
        "period1_end": "End of the older period. " + _DATE,
        "period2_start": "Start of the newer period. " + _DATE,
        "period2_end": "End of the newer period. " + _DATE,
        "sort_by": "Column to sort by, e.g. 'period2_clicks' (default), 'clicks_change', 'period2_impressions'.",
        "sort_order": "'desc' (default) or 'asc'.",
        "fetch_limit": "Rows fetched from each period before joining (raise it for large sites).",
        "dimension": "One of 'page' (default), 'date', 'country' or 'device'.",
        "compare_overall": "Also return all-Search rows and the share coming from AI features (default true).",
        "scope": "Search Console scope of the data: 'overall' (default).",
        "confirm_token": "Token from the preview of this change; empty for the preview itself.",
    },
    "ga4": {
        "property_id": _PROP,
        "start_date": _DATE,
        "end_date": _DATE,
        "limit": "Maximum number of rows to return.",
        "offset": "Zero-based row offset for paging (use with limit).",
        "keep_empty_rows": "Also return rows whose metrics are all zero (default false).",
        "dimensions": "GA4 API dimension names, e.g. [\"date\", \"sessionSource\", \"pagePath\"]; up to 9. "
                      "get_metadata lists every dimension of the property, custom ones included.",
        "metrics": "GA4 API metric names, e.g. [\"sessions\", \"totalUsers\", \"screenPageViews\"]; up to 10. "
                   "See get_metadata.",
        "dimension_filter": _GA4_FILTER,
        "metric_filter": "Optional filter on metric values, same dict syntax as dimension_filter with numeric "
                         "operators, e.g. {\"field\": \"sessions\", \"numeric_gt\": 10}.",
        "order_by_metric": "Metric to sort by, e.g. 'sessions'.",
        "order_by_dimension": "Dimension to sort by, e.g. 'date'.",
        "order_descending": "Sort direction: true = highest first.",
        "period1_start": "Start of the older period. " + _DATE,
        "period1_end": "End of the older period. " + _DATE,
        "period2_start": "Start of the newer period. " + _DATE,
        "period2_end": "End of the newer period. " + _DATE,
        "pivot_dimensions": "Dimensions that become columns, e.g. [\"deviceCategory\"].",
        "pivot_limit": "Maximum number of pivot columns.",
        "cohort_dimension": "Dimension that defines the cohort; 'firstSessionDate' is the supported value.",
        "granularity": "'DAILY', 'WEEKLY' (default) or 'MONTHLY'.",
        "cohort_count": "Number of periods to follow each cohort.",
        "steps": "Ordered funnel steps, each {\"name\": \"...\", \"event\": \"<GA4 event name>\"}, e.g. "
                 "[{\"name\": \"Visit\", \"event\": \"session_start\"}, {\"name\": \"Sign-up\", \"event\": \"sign_up\"}].",
        "breakdown_dimension": "Optional dimension to split every funnel step by, e.g. 'deviceCategory' or 'country'.",
        "reports": "Up to 5 report definitions, each a dict with dimensions, metrics and optionally start_date, "
                   "end_date, limit and dimension_filter (same meaning as in run_report).",
        "page_path": "Page path as GA4 records it, without the domain, e.g. '/pricing'.",
        "event_name": "GA4 event name exactly as collected, e.g. 'page_view', 'purchase', 'sign_up'.",
        "minutes": "Minutes to look back, 1-60 (default 30).",
        "country": "Country name in English as GA4 reports it, e.g. 'United States'.",
    },
    "gads": {
        "customer_id": _CID,
        "start_date": _DATE,
        "end_date": _DATE,
        "campaign_id": "Numeric campaign ID (see list_campaigns). Empty = all campaigns.",
        "ad_group_id": "Numeric ad group ID (see list_ad_groups). Empty = all ad groups.",
        "keyword_id": "Numeric keyword (criterion) ID, as returned by get_keyword_performance.",
        "limit": "Maximum number of rows to return.",
        "status_filter": "'all', 'enabled' or 'paused'.",
        "query": "A read-only GAQL SELECT statement, e.g. \"SELECT campaign.name, metrics.clicks FROM campaign "
                 "WHERE segments.date DURING LAST_7_DAYS ORDER BY metrics.clicks DESC LIMIT 10\".",
        "channel_type": "Advertising channel type: SEARCH, DISPLAY, SHOPPING, VIDEO, PERFORMANCE_MAX, DEMAND_GEN, "
                        "MULTI_CHANNEL ... Empty = every campaign with its type.",
        "min_cost": "Minimum cost in the account's own currency (not micros).",
        "max_conversions": "Keywords with at most this many conversions count as non-converting.",
        "resource_type": "Only changes to this resource type, e.g. CAMPAIGN, AD_GROUP, AD, CRITERION. Empty = all.",
        "months": "Number of past months to include.",
        "period1_start": "Start of the older period. " + _DATE,
        "period1_end": "End of the older period. " + _DATE,
        "period2_start": "Start of the newer period. " + _DATE,
        "period2_end": "End of the newer period. " + _DATE,
        "keyword": "Keyword text, e.g. 'free shoes'.",
        "match_type": "'BROAD', 'PHRASE' or 'EXACT'.",
        "criterion_resource_name": "Resource name of the negative keyword, as returned by get_negative_keywords "
                                   "(customers/<id>/campaignCriteria/<campaign_id>~<criterion_id>).",
        "new_daily_budget": "New daily budget in the account's own currency (not micros).",
        "new_bid": "New maximum CPC bid in the account's own currency (not micros).",
        "confirm_token": "Token from the preview of this change; empty for the preview itself.",
    },
}

# check_ai_visibility (shared/ai_visibility.py) is registered on all three connectors.
_AI_VIS = {
    "brand": "Optional brand name as people write it (e.g. 'Acme'); empty = the domain name.",
    "country": "Optional market as a two-letter country code (e.g. 'US', 'DE'); .ir domains default to 'IR'.",
    "language": "Optional language code of the questions (e.g. 'en', 'de'); .ir domains default to 'fa'.",
    "check_id": "ID returned by an earlier call while the check is still running; pass it to get the result.",
}

# Per-tool overrides where a parameter means something more specific.
TOOL_PARAM_DOCS = {
    "gsc": {
        "check_ai_visibility": _AI_VIS,
        "get_query_trend": {"start_date": _DATE + " Default '90daysAgo' for a visible trend."},
        "get_page_performance": {"start_date": _DATE + " Default '90daysAgo' for a visible trend.",
                                 "page_url": "Page URL or URL part; matches every page that contains it."},
        "get_queries_for_page": {"page_url": "A full URL matches that page exactly; a path or URL part "
                                             "('/blog/') matches every page that contains it."},
        "indexing_audit": {"start_date": "Start of the period used to pick the top pages. " + _DATE,
                           "end_date": "End of the period used to pick the top pages. " + _DATE},
        "seo_performance_report": {"days": "Length of the report period in days; compared with the N days before."},
    },
    "ga4": {
        "check_ai_visibility": dict(_AI_VIS, site_url="Website to check: a domain or URL such as 'example.com' "
                                                       "(the site this GA4 property measures)."),
        "run_cohort_report": {"start_date": "First day of the cohort window, YYYY-MM-DD.",
                              "end_date": "Last day of the cohort window, YYYY-MM-DD or 'yesterday'."},
        "get_user_acquisition": {"limit": "Maximum rows (default 20)."},
    },
    "gads": {
        "check_ai_visibility": dict(_AI_VIS, site_url="Website to check: a domain or URL such as 'example.com' "
                                                       "(the advertiser's site)."),
        "get_low_performing_keywords": {"min_cost": "Minimum cost in the account's own currency (default 10)."},
        "get_wasteful_search_terms": {"min_cost": "Minimum cost in the account's own currency (default 5)."},
        "run_gaql_query": {"limit": "Maximum rows returned (default 500)."},
        "get_recommendations": {"limit": "Maximum recommendations to return (default 50).",
                                "campaign_id": "Numeric campaign ID (see list_campaigns); only that campaign's recommendations. Empty = the whole account."},
        "get_campaign_by_type": {"channel_type": "Advertising channel type in any case: SEARCH, DISPLAY, SHOPPING, VIDEO, PERFORMANCE_MAX, DEMAND_GEN, MULTI_CHANNEL ... Empty = every campaign with its type."},
    },
}


# ══════════════════════════════════════════════════════════════════════════════
# 3. Descriptions of the listed read tools
# ══════════════════════════════════════════════════════════════════════════════

_G = "the 28 days ending 3 days ago"

DESCRIPTIONS = {
    "gsc": {
        "list_sites": "All Search Console properties the signed-in Google account can access, with the permission level for each. Call it first: the site_url of every other tool must be one of these values (e.g. 'sc-domain:example.com' or 'https://www.example.com/').",
        "get_site": "Permission level of the signed-in account on one property, and the property's exact site_url. To see every property use list_sites.",
        "search_analytics": f"Custom Search Analytics query: clicks, impressions, CTR and average position grouped by up to 3 dimensions (date, query, page, country, device, searchAppearance), with filters, paging, any search type and data state. Default: {_G} (Search Console data lags 2-3 days), web search, 1000 rows (max 25000 per call). Use it when no ready-made report fits; for common views prefer get_top_queries, get_top_pages, get_performance_breakdown or get_query_page_matrix.",
        "search_analytics_comparison": f"Two date ranges side by side for the same dimensions: each row has clicks, impressions, CTR and position for both periods plus the changes. Each period is fetched in full before joining, so a 0 means no data in that period. Default: {_G} against the 28 days before. Use it for before/after analysis of any dimension except date; for ready-made query winners and losers use get_query_changes, for a full period report use seo_performance_report.",
        "get_ai_features_performance": "Clicks, impressions and CTR inside Google's generative AI features in Search (AI Overviews, AI Mode), grouped by page, date, country or device; by default also the same rows for all of Search and the share that came from AI features. Data starts 2026-05-18; Google reports no AI-feature data by query or search appearance. Default: 50 rows, the 28 days ending 3 days ago. For all-Search performance use search_analytics.",
        "get_performance_overview": f"Daily clicks, impressions, CTR and average position of the whole property (one row per day). Default: {_G}, web search. Use it for trends and charts; for one total per period use get_performance_summary.",
        "get_performance_summary": f"Totals for one period: clicks, impressions, average CTR and average position of the whole property, no breakdown. Default: {_G}, web search. Use it for a headline number; for a day-by-day series use get_performance_overview, for two periods compared use seo_performance_report.",
        "get_top_queries": f"Top search queries by clicks, with impressions, CTR and average position. Default: 50 rows, {_G}, web search; optional filters. For the pages behind one query use get_pages_for_query; for the queries of one page use get_queries_for_page.",
        "get_queries_for_page": f"Search queries that bring clicks or impressions to one page, with clicks, impressions, CTR and position. A full URL matches that page exactly; a path or URL part matches every page containing it. Default: 100 rows, {_G}. For the page's daily trend use get_page_performance.",
        "get_query_trend": "Daily clicks, impressions, CTR and position of one query. match_type 'equals' (default) follows the exact query, 'contains' every query containing the text. Default: the 90 days ending 3 days ago. For many queries across two periods use get_query_changes.",
        "get_branded_queries": f"Splits query performance into branded (the query contains one of brand_terms) and non-branded, with totals and top queries for each group. Default: up to 100 queries per group, {_G}. Use it to separate brand demand from discovery traffic.",
        "get_query_opportunities": f"Queries with many impressions but a low CTR (defaults: at least 100 impressions, CTR at most 3%), most impressions first: candidates for better titles and meta descriptions. Default: 50 rows, {_G}. For queries close to the top positions use get_low_hanging_fruit; for page-level opportunities with a score use content_opportunities.",
        "get_low_hanging_fruit": f"Queries at average position 4-20 with at least 50 impressions (defaults): rankings near or on page one that small improvements could lift. Default: 50 rows, {_G}. For low-CTR queries at any position use get_query_opportunities.",
        "get_long_tail_queries": f"Queries with at least min_words words (default 4): specific, often high-intent searches, with clicks, impressions, CTR and position. Default: 100 rows, {_G}.",
        "get_top_pages": f"Top pages by clicks, with impressions, CTR and average position. Default: 50 rows, {_G}, web search; optional filters. For the queries of one page use get_queries_for_page; for a page's daily trend use get_page_performance.",
        "get_pages_for_query": f"Every page of the site that ranks for one query, with clicks, impressions, CTR and position for each: shows whether several pages compete for the same query (cannibalization). match_type 'equals' (default) or 'contains'. Default: 50 rows, {_G}. For all such queries at once use get_query_page_matrix.",
        "get_page_performance": "Daily clicks, impressions, CTR and position of one page (page_url matches as 'contains', so a path also works). Default: the 90 days ending 3 days ago. For the queries of that page use get_queries_for_page.",
        "get_page_query_coverage": f"Pages ranked by the number of different queries they appear for, with clicks and impressions: shows which pages cover a topic broadly. Default: 50 pages, {_G}.",
        "get_discover_trend": f"Daily Google Discover clicks, impressions and CTR (Discover has no query or position data). Default: {_G}. For Discover by page use get_search_type_performance with search_type 'discover'.",
        "get_query_page_matrix": f"Queries for which more than one page of the site ranks, most competing pages first, with each page's clicks, impressions and position: the keyword-cannibalization report. Default: reads up to 1000 query-page rows of {_G}. For one query use get_pages_for_query.",
        "get_position_distribution": f"How many queries rank in each average-position bucket: 1-3, 4-10, 11-20, 21-50, 51-100 and over 100. Default: {_G}, web search; optional filters. Use it to see how visibility is spread across result pages.",
        "get_ctr_by_position": f"Actual CTR for each average-position range next to a typical expected CTR, to spot rankings that get more or fewer clicks than usual. Default: {_G}, web search.",
        "inspect_url": "Live URL Inspection of one URL in the property: index verdict and coverage state, last crawl time, robots.txt and indexing permission, Google-selected and user-declared canonical, mobile usability and rich results. Counts against Google's daily URL Inspection quota. For many URLs use batch_inspect_urls or indexing_audit.",
        "batch_inspect_urls": "URL Inspection for a list of URLs (one API call each, 5 at a time, about 7 seconds per group of 5): verdict, coverage state, last crawl and canonical for every URL. Up to 50 URLs recommended; counts against Google's daily URL Inspection quota. To pick the top pages automatically use indexing_audit.",
        "list_sitemaps": "All sitemaps submitted for the property: path, type, last submitted and last downloaded time, pending state, index flag, warnings, errors and URL counts. For one sitemap use get_sitemap.",
        "get_sitemap": "Details of one submitted sitemap: type, submission and download times, warnings, errors and content counts. sitemap_url must be the full URL as submitted (see list_sitemaps).",
        "content_opportunities": f"Pages at average position 5-20 with many impressions and a low CTR (defaults: at least 100 impressions, CTR at most 5%), each with opportunity_score = impressions x (5% - actual CTR), highest first: the pages where better titles and snippets gain the most clicks. Default: 30 rows, {_G}. For query-level lists use get_query_opportunities or get_low_hanging_fruit.",
        "seo_performance_report": "One-call SEO report comparing the last N days (default 28, ending 3 days ago) with the N days before: totals with changes, top 10 queries, top 5 growing and declining queries and top 10 pages. Use it for a periodic summary; for custom comparisons use search_analytics_comparison.",
        "indexing_audit": "Finds the top_n pages with the most impressions (default 20, max 50) and runs URL Inspection on each, grouped by verdict (indexed, not indexed, partial ...) with the reasons. Uses the URL Inspection quota. For your own list of URLs use batch_inspect_urls.",
    },
    "ga4": {
        "list_ga4_properties": "All GA4 accounts and properties the signed-in Google account can access, with each property's numeric ID and display name. Call it first: property_id in every other tool is one of these IDs.",
        "run_report": "Custom GA4 report: any dimensions (up to 9) and metrics (up to 10) with filters, sorting and paging. Default: last 7 days, 100 rows (max 250000). Use it when no ready-made report fits; check field names with get_metadata (custom dimensions included) and combinations with check_compatibility. For two periods use run_report_comparison; for several reports at once use batch_reports.",
        "run_report_comparison": "The same GA4 report for two date ranges side by side: each row has period1_<metric> and period2_<metric> ('0' when that key has no data in a period). Default: 14-8 days ago against the last 7 days. Use it for week-over-week or before/after checks.",
        "run_pivot_report": "Pivot table: row dimensions x column (pivot) dimensions with metric values, e.g. sessions by source (rows) and device category (columns). Default: last 7 days, up to 10 pivot columns. For flat tables use run_report.",
        "run_cohort_report": "Cohort retention: users grouped by first session date and followed over the next days, weeks or months (default metrics: active users and cohort active users). Default: weekly, 4 periods; set start_date and end_date (YYYY-MM-DD) to the cohort window.",
        "run_funnel_report": "Funnel of ordered steps (each a name and a GA4 event) with the users completing each step and the drop-off between steps, optionally split by one dimension such as deviceCategory. Default: last 30 days.",
        "batch_reports": "Up to 5 independent GA4 reports in one API call; each takes dimensions, metrics, start_date, end_date, limit and dimension_filter like run_report. Use it to fetch several views at once and save quota.",
        "get_metadata": "Every dimension and metric available in the property, custom ones included, with API names and descriptions. Use it before run_report to find exact field names.",
        "check_compatibility": "Checks whether a set of dimensions and metrics can be queried together and lists the incompatible ones. Use it before run_report when combining less common fields.",
        "get_traffic_overview": "Daily traffic of the property: sessions, total and new users, page views, bounce rate, average session duration, engagement rate, engaged sessions, sessions per user and views per session. Default: last 7 days. For engagement detail use get_engagement_overview; for conversions use get_conversions.",
        "get_user_acquisition": "New users by the channel, source and medium that first brought them (first-user attribution). Default: 20 rows, last 7 days. For session-level sources (every visit) use get_traffic_acquisition.",
        "get_google_ads_performance": "Google Ads traffic as GA4 sees it: campaign, ad group and keyword with sessions, users and engagement (needs Google Ads linked to GA4). Default: 20 rows, last 7 days. For costs, bids and impression share use the Google Ads API.",
        "get_page_performance": "Daily views, users and engagement of one page path (e.g. '/pricing'). Default: last 30 days. For many pages at once use get_pages_report.",
        "get_conversions": "Key events (conversions) per day. Default: last 7 days. For one event split by page or source use get_event_breakdown.",
        "get_all_events": "Every event name collected in the property with its count and users, most frequent first: the event inventory. Default: 50 rows, last 7 days.",
        "get_engagement_overview": "Daily engagement: engagement rate, average engagement time, engaged sessions and events per session. Default: last 7 days. For traffic volume use get_traffic_overview.",
        "get_realtime_users": "Users active right now (last 30 minutes). For a split by page, country, device or event use get_realtime_breakdown; for minute by minute use get_realtime_last_minutes.",
        "get_realtime_last_minutes": "Active users for each of the last N minutes (default 30, max 60). For the current total use get_realtime_users.",
    },
    "gads": {
        "get_accessible_customers": "Google Ads accounts the signed-in user can use: the accounts linked to the Google login and, for each manager (MCC) account, its client accounts. Call it first: customer_id in every other tool is one of these IDs.",
        "get_account_info": "Returns the settings of one Ads account: customer_id, name, currency code, time zone, auto-tagging on or off, tracking URL template and whether it is a manager (MCC) account. No metrics. Call it before reading costs (every cost is in this currency) or daily rows (days follow this time zone). If is_manager is true, pick one of its client accounts with get_accessible_customers for performance reports.",
        "get_account_performance": "Daily account totals: impressions, clicks, cost, conversions, conversion value, CTR, average CPC and cost per conversion (account currency). Default: last 30 days to yesterday. For a split by campaign use get_campaign_performance; for months use get_performance_breakdown with dimension 'month'.",
        "run_gaql_query": "Runs a read-only GAQL (Google Ads Query Language) SELECT and returns the raw rows; cost fields stay in micros (divide by 1,000,000 for the account currency). Default: 500 rows. Use it only when no ready-made report fits.",
        "list_campaigns": "Campaigns with ID, name, status, channel type and budget (no metrics). status_filter 'all' (default), 'enabled' or 'paused'. Use it to find campaign IDs; for metrics use get_campaign_performance.",
        "get_campaign_performance": "Daily metrics per campaign: impressions, clicks, cost, conversions, value, CTR, CPC and, for Search, impression share. Default: enabled campaigns, last 30 days to yesterday, up to 1000 rows; campaign_id narrows to one campaign. For two periods side by side use get_campaign_performance_comparison.",
        "get_campaign_settings": "Settings of each campaign: bidding strategy type with target CPA / target ROAS, daily budget (and whether it is shared) and network targeting (Search, Search partners, Display). Default: enabled campaigns. For portfolio bidding strategies use get_bidding_strategies; for location targeting use get_location_targets.",
        "get_campaign_by_type": "Lists the account's campaigns by advertising channel type, without metrics: campaign_id, name, status, channel type, channel sub-type and daily budget (account currency). channel_type keeps one type (SEARCH, DISPLAY, SHOPPING, VIDEO, PERFORMANCE_MAX, DEMAND_GEN, MULTI_CHANNEL ...; any case); empty returns every campaign that is not removed, ordered by type, then name. Use it to see the channel mix; list_campaigns filters the same campaigns by status, get_campaign_performance gives their metrics.",
        "get_campaign_budget_utilization": "How much of its daily budget each campaign spends on average, to spot budget-limited and under-spending campaigns. Default: last 7 days to yesterday.",
        "get_campaign_performance_comparison": "Compares every campaign across two date ranges: impressions, clicks, cost and conversions for period 1 (the older range) and period 2 (the newer one), each with its percentage change (+100 when the older value was 0). Default: 60 to 31 days ago against the last 30 days to yesterday. Covers campaigns with data in either range (removed campaigns are left out), sorted by the largest cost change. Use it to explain a rise or a drop; for the daily trend of one range use get_campaign_performance, for account totals get_account_performance.",
        "list_ad_groups": "Ad groups with ID, name, status and campaign (no metrics); optional campaign and status filters. Use it to find ad group IDs.",
        "get_ad_group_performance": "Daily metrics per ad group: impressions, clicks, cost, conversions, CTR and CPC. Default: last 30 days to yesterday, up to 500 rows; optional campaign_id and ad_group_id filters.",
        "get_ad_performance": "Metrics per ad with ad type, final URLs and ad strength. Default: last 30 days to yesterday, up to 500 rows; optional campaign and ad group filters. For the headlines and descriptions of Responsive Search Ads use get_responsive_search_ad_assets.",
        "get_responsive_search_ad_assets": "Headlines and descriptions of Responsive Search Ads with Google's performance label for each asset, to see which texts work best; optional campaign_id.",
        "get_ad_strength_overview": "Distribution of ad strength ratings (EXCELLENT, GOOD, AVERAGE, POOR) across active Responsive Search Ads.",
        "get_keyword_performance": "Metrics per keyword with match type and Quality Score: impressions, clicks, cost, conversions, CTR and CPC. Default: last 30 days to yesterday, up to 500 rows; optional campaign and ad group filters. For the actual searches behind keywords use get_search_terms.",
        "get_keyword_quality_scores": "Quality Score of active keywords with its three parts: expected CTR, ad relevance and landing page experience; optional campaign_id.",
        "get_keyword_match_type_analysis": "Totals per keyword match type (BROAD, PHRASE, EXACT) across all campaigns. Default: last 30 days to yesterday.",
        "get_top_keywords_by_conversions": "Keywords ranked by conversions, with cost per conversion. Default: top 50, last 30 days to yesterday. For costly keywords without conversions use get_low_performing_keywords.",
        "get_low_performing_keywords": "Keywords that spend without converting: cost of at least min_cost (account currency, default 10) and at most max_conversions (default 0.5). Default: 100 rows, last 30 days to yesterday. For search terms instead of keywords use get_wasteful_search_terms.",
        "get_search_terms": "Search terms report: the real searches that triggered ads, with metrics, highest cost first. Default: 500 rows, last 30 days to yesterday; optional campaign_id. For terms that spend without converting use get_wasteful_search_terms; for converting terms use get_converting_search_terms.",
        "get_wasteful_search_terms": "Search terms with a cost of at least min_cost (account currency, default 5) and no conversions: candidates for negative keywords. Default: 100 rows, last 30 days to yesterday.",
        "get_converting_search_terms": "Search terms that produced conversions, with cost per conversion: candidates for new keywords. Default: 100 rows, last 30 days to yesterday.",
        "get_negative_keywords": "Negative keywords set on campaigns, with match type and resource name (remove_negative_keyword needs it); optional campaign_id. For shared account-level lists use get_shared_negative_lists.",
        "get_shared_negative_lists": "Shared negative keyword lists of the account and the keywords in each. For negatives set directly on campaigns use get_negative_keywords.",
        "get_location_targets": "Location targeting of each campaign: targeted and excluded locations. For performance by location use get_performance_breakdown with dimension 'country' or 'user_location'.",
        "get_conversion_actions": "Conversion actions configured in the account with type, category, status and counting type (no results). For conversion results use get_conversions.",
        "get_bidding_strategies": "Portfolio (shared) bidding strategies with type, status and the number of campaigns using each. For the bidding settings of each campaign use get_campaign_settings.",
        "get_change_history": "Recent changes in the account with time, resource and type of change, optionally one resource type such as CAMPAIGN, AD_GROUP, AD or CRITERION. Default: 100 changes from the last 14 days (Google keeps about 30 days).",
        "get_recommendations": "Lists Google's own optimization recommendations for the account, such as KEYWORD, CAMPAIGN_BUDGET, RESPONSIVE_SEARCH_AD or TARGET_CPA_OPT_IN. Each row gives the type, the recommendation's resource_name, the campaign it applies to (a resource name; empty for account-level ones) and Google's impact estimate: base_ and potential_ impressions, clicks, cost (account currency) and conversions. Only recommendations that are still open are returned, in Google's order, up to limit (default 50); campaign_id keeps one campaign. New, small or test accounts often get none. Read-only: nothing is applied or dismissed. To check the underlying issues yourself, use get_keyword_quality_scores, get_ad_strength_overview or get_campaign_budget_utilization.",
        "get_labels": "Lists the account's enabled labels, sorted by name: label_id and name for each, plus a count. Labels are the advertiser's own tags on campaigns, ad groups, ads and keywords (for example 'Brand' or 'Q4 sale'); removed labels are left out, and an account without labels returns an empty list. Use it to learn how the account is organised or to get a label ID. To see which campaigns carry which label, use run_gaql_query with \"SELECT campaign.id, campaign.name, label.name FROM campaign_label\".",
        "get_top_competitors": "Competitors seen most in your auctions across all campaigns, aggregated from Auction Insights and ranked by average impression share. Default: last 30 days to yesterday. Google only returns this data to accounts with Auction Insights access. For one campaign or keyword use get_auction_insights.",
    },
}


# ══════════════════════════════════════════════════════════════════════════════
# apply()
# ══════════════════════════════════════════════════════════════════════════════

def _route(fam: Family, arguments: dict, hidden: dict) -> tuple[str, dict]:
    value = arguments.get(fam.selector, fam.default)
    if value in (None, ""):
        raise ToolError(f"{fam.selector} is required: one of {', '.join(fam.choices)}.")
    target = fam.choices.get(value)
    if target is None:
        raise ToolError(f"Unknown {fam.selector} '{value}'. Use one of: {', '.join(fam.choices)}.")
    accepted = set((hidden[target].parameters or {}).get("properties", {}))
    args = {k: v for k, v in arguments.items()
            if k != fam.selector and k in accepted and v is not None and v != ""}
    return target, args


def _install_router(tm, families: dict, hidden: dict, unsupported: dict) -> None:
    if getattr(tm, "_tool_design_router", False):
        return
    original = tm.call_tool

    async def call_tool(name, arguments, context=None, convert_result=False):
        arguments = arguments or {}
        fam = families.get(name)
        if fam is not None and name in tm._tools:
            target, args = _route(fam, arguments, hidden)
            try:
                return await hidden[target].run(args, context=context, convert_result=convert_result)
            except ToolError as e:
                msg = str(e).replace(f"Error executing tool {target}:", f"Error executing tool {name}:", 1)
                raise ToolError(msg) from e
        if name not in tm._tools:
            if name in unsupported:
                raise ToolError(unsupported[name])
            if name in hidden:
                return await hidden[name].run(arguments, context=context, convert_result=convert_result)
        return await original(name, arguments, context=context, convert_result=convert_result)

    tm.call_tool = call_tool
    tm._tool_design_router = True


def _document(tm, base: str) -> dict:
    n_desc = n_param = 0
    generic = PARAM_DOCS.get(base, {})
    per_tool = TOOL_PARAM_DOCS.get(base, {})
    descs = DESCRIPTIONS.get(base, {})
    for name, tool in tm._tools.items():
        if name in descs and name not in KEEP_DESCRIPTION:
            tool.description = descs[name]
            n_desc += 1
        props = (tool.parameters or {}).get("properties", {})
        for pname, schema in props.items():
            if schema.get("description"):
                continue
            doc = per_tool.get(name, {}).get(pname) or generic.get(pname)
            if doc:
                schema["description"] = doc
                n_param += 1
    return {"descriptions": n_desc, "param_docs": n_param}


def apply(mcp, service: str) -> dict:
    """Consolidate, document and describe the tools of one connector. Idempotent."""
    base = BASE.get(service)
    if base is None:
        return {}
    tm = mcp._tool_manager
    hidden: dict = getattr(tm, "_tool_design_hidden", {})
    families: dict = {}
    order = list(tm._tools)
    new_tools: dict = {}
    for fam in FAMILIES.get(base, []):
        members = list(fam.choices.values())
        missing = [m for m in members if m not in tm._tools and m not in hidden]
        if missing:
            log.warning("tool_design: %s/%s skipped, missing %s", service, fam.name, missing)
            continue
        for m in members:
            if m in tm._tools:
                hidden[m] = tm._tools[m]
        doc = (fam.stub.__doc__ or "").strip()
        new_tools[fam.name] = (Tool.from_function(fam.stub, name=fam.name, description=doc,
                                                  structured_output=False), members)
        families[fam.name] = fam
    for n in HIDDEN_ONLY.get(base, ()):
        if n in tm._tools:
            hidden[n] = tm._tools[n]
    gone = set(hidden) | {m for _, ms in new_tools.values() for m in ms}
    rebuilt = {}
    for name in order:
        for fam_name, (tool, members) in new_tools.items():
            if name == members[0] and fam_name not in rebuilt:
                rebuilt[fam_name] = tool
        if name not in gone and name not in rebuilt:
            rebuilt[name] = tm._tools[name]
    for fam_name, (tool, _) in new_tools.items():   # first member was not in order (already hidden)
        rebuilt.setdefault(fam_name, tool)
    tm._tools.clear()
    tm._tools.update(rebuilt)
    tm._tool_design_hidden = hidden
    _install_router(tm, families or getattr(tm, "_tool_design_families", {}), hidden, UNSUPPORTED.get(base, {}))
    tm._tool_design_families = families
    stats = _document(tm, base)
    stats.update({"listed": len(tm._tools), "hidden": len(hidden), "consolidated": len(families)})
    log.info("tool_design %s: %s", service, stats)
    return stats
