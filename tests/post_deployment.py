"""Read-only production browser checks. No record writes, payments, or email requests.

Full mode requires host-exported environment-name evidence and a dedicated confirmed
ordinary test account. Logs contain fixed check labels only, never page/error content.
"""
import argparse
import asyncio
import os
import re
from pathlib import Path
from urllib.parse import parse_qs, urlsplit
from playwright.async_api import async_playwright
from deployment_config import check_inventory, production_origin


async def run(args):
    origin = production_origin(os.environ.get("APP_TEST_URL", ""), args.allow_local)
    if not args.routes_only:
        check_inventory(os.environ.get("PRODUCTION_ENV_INVENTORY", ""), origin,
                        os.environ.get("PRODUCTION_DEPLOYMENT_ID", ""))
        print("PASS: required production variable names present in matching deployment inventory")
        if not os.environ.get("APP_TEST_EMAIL") or not os.environ.get("APP_TEST_PASSWORD"):
            raise ValueError("Dedicated test-account credentials are required for full checks")

    failures = []
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        try:
            for width in (1280, 375):
                context = await browser.new_context(viewport={"width": width, "height": 1800})
                context.set_default_timeout(30000)
                page = await context.new_page()
                signals = []
                phase = "page checks"
                page.on("pageerror", lambda _error: signals.append("page exception"))
                page.on("response", lambda response: signals.append("asset failure")
                        if response.request.resource_type in ("script", "stylesheet") and response.status >= 400 else None)
                page.on("requestfailed", lambda request: signals.append("asset network failure")
                        if request.resource_type in ("script", "stylesheet")
                        and request.failure != "net::ERR_ABORTED" else None)
                # Never follow an unsafe sign-in continuation with test credentials/session.
                async def restrict_navigation(route):
                    request = route.request
                    if request.is_navigation_request() and request.frame == page.main_frame:
                        target = urlsplit(request.url)
                        if target.scheme + "://" + target.netloc != origin:
                            signals.append("external navigation blocked")
                            await route.abort()
                            return
                    await route.continue_()
                await context.route("**/*", restrict_navigation)

                async def step(label, operation):
                    try:
                        await operation()
                        if signals:
                            raise AssertionError("Browser error")
                        print(f"PASS: {label} ({width}px)")
                        return True
                    except Exception:
                        # Browser exception messages may contain tokens/PII; never log them.
                        failures.append(f"{label} ({width}px)")
                        print(f"FAIL: {label} ({width}px); phase: {phase}")
                        for signal in sorted(set(signals)):
                            print("Browser signal: " + signal)
                        signals.clear()
                        return False

                async def load(path, heading):
                    response = await page.goto(origin + path, wait_until="networkidle")
                    if response is None or response.status != 200:
                        raise AssertionError("Route did not return 200")
                    await page.get_by_role("heading", name=heading, exact=True).wait_for()
                    response = await page.reload(wait_until="networkidle")
                    if response is None or response.status != 200:
                        raise AssertionError("Refresh did not return 200")
                    await page.get_by_role("heading", name=heading, exact=True).wait_for()
                    if path.startswith("/auth"):
                        await page.get_by_label("Email", exact=True).wait_for()
                        await page.get_by_label("Password", exact=True).wait_for()
                    if args.screenshots:
                        folder = Path(args.screenshots)
                        folder.mkdir(parents=True, exist_ok=True)
                        await page.screenshot(path=str(folder / f"{'signin' if path.startswith('/auth') else 'marketplace'}-{width}.png"))

                await step("Marketplace direct load and refresh", lambda: load("/marketplace", "Discover IP across Africa"))
                await step("Sign-in direct load and refresh", lambda: load("/auth?mode=signin", "Welcome back"))

                async def navigation():
                    await page.goto(origin, wait_until="networkidle")
                    await page.get_by_role("link", name="Marketplace", exact=True).first.click()
                    await page.get_by_role("heading", name="Discover IP across Africa", exact=True).wait_for()
                    if width < 640:
                        await page.get_by_role("button", name="Open menu", exact=True).click()
                        await page.get_by_role("menuitem", name="Sign in", exact=True).click()
                    else:
                        await page.get_by_role("link", name="Sign in", exact=True).click()
                    await page.get_by_role("heading", name="Welcome back", exact=True).wait_for()
                await step("Home to Marketplace to sign-in navigation", navigation)

                async def signed_out_redirect(path):
                    await page.goto(origin + path, wait_until="networkidle")
                    await page.wait_for_url(re.compile(re.escape(origin) + r"/auth\?"))
                    parsed = urlsplit(page.url)
                    if parsed.path != "/auth" or parse_qs(parsed.query).get("mode") != ["signin"]:
                        raise AssertionError("Incorrect sign-in redirect")
                    await page.get_by_role("heading", name="Welcome back", exact=True).wait_for()
                for path in ("/dashboard", "/profile", "/admin/ip-verification"):
                    await step("Signed-out redirect " + path, lambda path=path: signed_out_redirect(path))

                if not args.routes_only:
                    async def login_and_check(next_value, expected):
                        nonlocal phase
                        phase = "open sign-in"
                        await page.goto(origin + "/auth?mode=signin" + next_value, wait_until="networkidle")
                        await page.get_by_label("Email", exact=True).fill(os.environ["APP_TEST_EMAIL"])
                        await page.get_by_label("Password", exact=True).fill(os.environ["APP_TEST_PASSWORD"])
                        await page.get_by_role("button", name="Sign in", exact=True).click()
                        phase = "authentication redirect"
                        await page.wait_for_url(origin + expected)
                        await page.get_by_role("button", name="Account menu", exact=True).wait_for()
                        phase = "profile readback"
                        if expected == "/profile":
                            await page.get_by_label("Full name", exact=True).wait_for()
                            if not await page.get_by_label("Full name", exact=True).input_value():
                                raise AssertionError("Test account profile did not read back")
                        else:
                            await page.get_by_role("heading", name=re.compile(r"^Welcome.*\.$")).wait_for()
                            # Read back real caller-authorized data, not a signed-in shell.
                            await page.goto(origin + "/profile", wait_until="networkidle")
                            await page.get_by_label("Full name", exact=True).wait_for()
                            if not await page.get_by_label("Full name", exact=True).input_value():
                                raise AssertionError("Test account profile did not read back")
                            await page.goto(origin + expected, wait_until="networkidle")
                        phase = "session refresh"
                        await page.reload(wait_until="networkidle")
                        if page.url != origin + expected:
                            raise AssertionError("Session did not survive refresh")
                        phase = "sign-out"
                        await page.get_by_role("button", name="Account menu", exact=True).click()
                        await page.get_by_role("menuitem", name="Sign out", exact=True).click()
                        await page.wait_for_url(origin + "/")
                        await page.wait_for_load_state("networkidle")
                        phase = "signed-out access denial"
                        await signed_out_redirect("/dashboard")

                    for continuation, expected, label in (
                        ("", "/dashboard", "Password sign-in, profile readback, refresh and sign-out"),
                        ("&next=list-service", "/profile", "Professional continuation"),
                        ("&next=admin-verification", "/dashboard", "Ordinary account denied administrator verification"),
                        ("&next=unknown", "/dashboard", "Unknown continuation fallback"),
                        ("&next=https%3A%2F%2Fexample.com", "/dashboard", "External continuation rejected"),
                    ):
                        passed = await step(label, lambda c=continuation, e=expected: login_and_check(c, e))
                        if not passed:
                            # Do not retry bad passwords or cascade across an uncertain session.
                            break
                await context.close()
        finally:
            await browser.close()
    if failures:
        raise ValueError("Post-deployment browser checks failed; see fixed check labels above")
    print("PASS: routes-only subset; production inventory and password sign-in NOT checked" if args.routes_only
          else "PASS: full post-deployment checks; inventory evidence and live browser behavior verified")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--routes-only", action="store_true", help="Explicit partial check, not a full release sign-off")
    parser.add_argument("--allow-local", action="store_true", help="Allow localhost for development validation only")
    parser.add_argument("--screenshots", help="Optional signed-out screenshots directory; never captures account pages")
    options = parser.parse_args()
    try:
        asyncio.run(run(options))
    except ValueError as error:
        print("FAIL: " + str(error))
        raise SystemExit(1) from None
    except Exception:
        print("FAIL: post-deployment runner could not complete; no sensitive error details logged")
        raise SystemExit(1) from None