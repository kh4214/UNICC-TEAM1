"""Playwright sessions restricted to local or mock pages during Phase 1."""
from contextlib import contextmanager
from urllib.parse import urlparse
from agent.browser_verifier import normalize_https_endpoint


class LocalOnlyNavigationError(ValueError):
    pass


def is_local_url(url):
    parsed = urlparse(url)
    return parsed.scheme == "file" or (
        parsed.scheme in {"http", "https"}
        and parsed.hostname in {"localhost", "127.0.0.1", "::1"}
    )


class BrowserSessionManager:
    """Creates and closes one non-persistent context per task.

    This component deliberately has no ChatGPT or Gemini adapter.  Its navigation
    API rejects non-local URLs, so Phase 1 cannot accidentally automate either
    platform before authorization and guest-access review.
    """

    def __init__(self, browser, *, locale="en-US", timezone_id="UTC", geolocation_endpoint=None):
        self.browser = browser
        self.locale = locale
        self.timezone_id = timezone_id
        self.geolocation_endpoint = normalize_https_endpoint(geolocation_endpoint) if geolocation_endpoint else None

    def _is_allowed_network_url(self, url):
        return is_local_url(url) or url == self.geolocation_endpoint

    def _network_policy(self, route):
        if self._is_allowed_network_url(route.request.url):
            route.continue_()
        else:
            route.abort()

    @contextmanager
    def fresh_session(self, task_id):
        if not task_id:
            raise ValueError("A task ID is required for an isolated browser session.")
        context = self.browser.new_context(
            locale=self.locale,
            timezone_id=self.timezone_id,
            # A new_context call is intentionally used rather than persistent state.
        )
        try:
            # A browser context is an isolated, incognito-like profile: no cookies,
            # local/session storage, or HTTP cache are shared with another task.
            if hasattr(context, "route"):
                context.route("**/*", self._network_policy)
            page = context.new_page()
            yield page
        finally:
            context.close()

    def navigate_local(self, page, url):
        if not is_local_url(url):
            raise LocalOnlyNavigationError(
                "Phase 1 browser sessions may navigate only to a local/mock URL."
            )
        return page.goto(url)


@contextmanager
def launch_local_browser(*, headless=True, geolocation_endpoint=None):
    """Launch Chromium for local/mock validation; import Playwright only when used."""
    try:
        from playwright.sync_api import sync_playwright
    except ImportError as exc:
        raise RuntimeError("Install dependencies with `pip install -r requirements.txt`.") from exc
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=headless)
        try:
            yield BrowserSessionManager(browser, geolocation_endpoint=geolocation_endpoint)
        finally:
            browser.close()
