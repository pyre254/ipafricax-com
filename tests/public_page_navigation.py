"""Verify real public-page deep links, refreshes, and home navigation.

Run against the running preview; override APP_TEST_URL for supported hosting.
No accounts, credentials, or production records are created.
"""
import asyncio
import os
from playwright.async_api import async_playwright


async def main():
    origin = os.environ.get('APP_TEST_URL', 'http://localhost:8080').rstrip('/')
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        for width in [1280, 375]:
            context = await browser.new_context(viewport={'width': width, 'height': 1800})
            page = await context.new_page()
            errors = []
            page.on('pageerror', lambda error: errors.append(str(error)))
            for path, heading in [('/marketplace', 'Discover IP across Africa'), ('/auth?mode=signin', 'Welcome back')]:
                response = await page.goto(origin + path, wait_until='networkidle')
                assert response is not None and response.status == 200, path
                await page.get_by_role('heading', name=heading, exact=True).wait_for()
                await page.reload(wait_until='networkidle')
                await page.get_by_role('heading', name=heading, exact=True).wait_for()
                if path.startswith('/auth'):
                    assert await page.get_by_label('Email', exact=True).is_visible()
                    assert await page.get_by_label('Password', exact=True).is_visible()
                print(f'PASS: direct link and refresh {path} at {width}px')
            await page.goto(origin, wait_until='networkidle')
            await page.get_by_role('link', name='Marketplace', exact=True).first.click()
            await page.get_by_role('heading', name='Discover IP across Africa', exact=True).wait_for()
            if width < 640:
                await page.get_by_role('button', name='Open menu', exact=True).click()
                await page.get_by_role('menuitem', name='Sign in', exact=True).click()
            else:
                await page.get_by_role('link', name='Sign in', exact=True).click()
            await page.get_by_role('heading', name='Welcome back', exact=True).wait_for()
            assert not errors, errors
            print(f'PASS: home → Marketplace → sign-in at {width}px; no page errors')
            await context.close()
        await browser.close()


if __name__ == '__main__':
    asyncio.run(main())