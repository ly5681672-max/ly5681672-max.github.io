"""Crawl4AI transport for public recruitment notices (no LLM or API key)."""
import asyncio
from urllib.parse import urlparse


def allowed(url, domains):
    parsed = urlparse(url)
    host = (parsed.hostname or "").lower().rstrip(".")
    return (parsed.scheme == "https" and not parsed.username and not parsed.password
            and parsed.port in (None, 443) and any(
                host == domain or host.endswith("." + domain) for domain in domains))


async def _crawl(url, domains):
    from crawl4ai import AsyncWebCrawler, BrowserConfig, CrawlerRunConfig, CacheMode
    if not allowed(url, domains):
        raise ValueError("Not an HTTPS official notice URL")
    async with AsyncWebCrawler(config=BrowserConfig(headless=True, verbose=False)) as crawler:
        result = await crawler.arun(url=url, config=CrawlerRunConfig(
            cache_mode=CacheMode.BYPASS, check_robots_txt=True,
            page_timeout=20000, verbose=False))
    final = getattr(result, "redirected_url", None) or result.url
    if not result.success or result.status_code != 200 or not allowed(final, domains):
        raise ValueError("Official crawl failed or redirected outside allowlist")
    content = result.html
    if not content or len(content.encode("utf-8")) > 2_000_000:
        raise ValueError("Missing or oversized official HTML")
    return final, content


def crawl_official_html(url, domains):
    return asyncio.run(_crawl(url, domains))
