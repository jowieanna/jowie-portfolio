#!/usr/bin/env python3
"""Jowie 2.0 regression suite (Playwright, Chromium). Guards everything Jowie has approved.

    python3 src/tools/serve.py 8080 &        # in one terminal
    python3 src/tools/regression.py           # exits 1 on any failure

Needs `pip install playwright && playwright install chromium`. Browser emulation only: it does not replace
checks on a real phone.
"""
import asyncio, json, sys
from playwright.async_api import async_playwright

B = sys.argv[1] if len(sys.argv) > 1 else 'http://127.0.0.1:8080'
PAGES = ['/', '/work/posa', '/work/anime-after-hours', '/work/work-force', '/lab']
PHONES = [320, 375, 390, 430]
WIDTHS = [320, 360, 390, 599, 600, 767, 768, 899, 900, 1199, 1200, 1365, 1366, 1679, 1680, 1920, 2560]
fails, passes = [], [0]


def check(name, ok, detail=''):
    if ok:
        passes[0] += 1
    else:
        fails.append('%s %s' % (name, detail))


async def ctx(b, w, h=900, touch=False, **kw):
    return await b.new_context(viewport={'width': w, 'height': h}, has_touch=touch, is_mobile=touch, **kw)


async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        # ---- splash: fresh arrival, internal navigation, skip, deal, reload, reduced motion
        for w, touch in [(1440, False), (1280, False)] + [(x, True) for x in PHONES]:
            c = await ctx(b, w, 844 if touch else 900, touch)
            pg = await c.new_page()
            await pg.goto(B + '/'); await pg.wait_for_timeout(300)
            await pg.evaluate("window.scrollTo(0,400); window.dispatchEvent(new Event('scroll'))")   # automatic scroll is not a skip
            await pg.wait_for_timeout(200)
            check('splash on fresh visit @%d' % w, await pg.evaluate("!!document.querySelector('.splash .sp-wm')"))
            await pg.wait_for_timeout(2400)
            check('splash ends @%d' % w, await pg.evaluate("!document.querySelector('.splash')"))
            check('cards dealt @%d' % w, await pg.evaluate("[...document.querySelectorAll('.deal')].every(e=>getComputedStyle(e).opacity==='1')"))
            await pg.click('a.pj-read >> nth=0'); await pg.wait_for_load_state()
            await pg.click('.nav-wm'); await pg.wait_for_load_state(); await pg.wait_for_timeout(400)
            check('no splash after internal link @%d' % w, await pg.evaluate("!document.querySelector('.splash')"))
            await pg.go_back(); await pg.go_back(); await pg.wait_for_timeout(400)
            check('no splash on Back @%d' % w, await pg.evaluate("!document.querySelector('.splash')"))
            await pg.reload(); await pg.wait_for_timeout(500)
            check('splash on reload (fresh arrival) @%d' % w, await pg.evaluate("!!document.querySelector('.splash')"))
            if touch:
                await pg.touchscreen.tap(20, 800)
            else:
                await pg.keyboard.press('Space')
            await pg.wait_for_timeout(350)
            check('skip ends splash @%d' % w, await pg.evaluate("!document.querySelector('.splash')"))
            await pg.wait_for_timeout(900)
            check('cards dealt after skip @%d' % w, await pg.evaluate("[...document.querySelectorAll('.deal')].every(e=>getComputedStyle(e).opacity==='1')"))
            await c.close()
        # Jowie's rule: every fresh homepage document load shows it; internal navigation in the same visit never does
        c = await ctx(b, 1440); pg = await c.new_page()
        await pg.goto(B + '/work/posa'); await pg.wait_for_timeout(300)
        async with c.expect_page() as newtab:
            await pg.click('.nav-wm', modifiers=['Control'])          # homepage opened in a new tab from inside the site
        nt = await newtab.value; await nt.wait_for_load_state(); await nt.wait_for_timeout(500)
        check('splash in a new tab opened from a link', await nt.evaluate("!!document.querySelector('.splash')"))
        t2 = await c.new_page(); await t2.goto(B + '/'); await t2.wait_for_timeout(500)
        check('splash in a new tab (typed address)', await t2.evaluate("!!document.querySelector('.splash')"))
        await c.close()
        c = await ctx(b, 1440); pg = await c.new_page(); await pg.goto(B + '/'); await pg.wait_for_timeout(500)
        check('splash in a new browsing session', await pg.evaluate("!!document.querySelector('.splash')"))
        await c.close()

        # slow connection: the splash must start only once the page has loaded, so it is still on screen afterwards
        for w, touch in [(1440, False), (390, True)]:
            c = await ctx(b, w, 844 if touch else 900, touch)
            async def slow(route):
                await asyncio.sleep(3); await route.continue_()
            await c.route('**/fonts/**', slow)
            pg = await c.new_page(); await pg.goto(B + '/', wait_until='load')
            await pg.wait_for_timeout(600)
            check('slow load: splash visible after load @%d' % w, await pg.evaluate(
                "(()=>{const s=document.querySelector('.splash .sp-sheet');return !!s&&getComputedStyle(s).backgroundColor!=='rgba(0, 0, 0, 0)'&&s.getBoundingClientRect().height>0})()"))
            await pg.wait_for_timeout(2600)
            check('slow load: splash ends, cards dealt @%d' % w, await pg.evaluate(
                "!document.querySelector('.splash')&&[...document.querySelectorAll('.deal')].every(e=>getComputedStyle(e).opacity==='1')"))
            await c.close()
        c = await ctx(b, 1440, reduced_motion='reduce'); pg = await c.new_page(); await pg.goto(B + '/'); await pg.wait_for_timeout(300)
        check('no splash under reduced motion', await pg.evaluate("!document.querySelector('.splash')"))
        check('footer caret hidden on desktop', await pg.evaluate("getComputedStyle(document.querySelector('.sig-caret')).display==='none'"))
        await c.close()

        # ---- mobile signature caret, underlines, pills
        for w in PHONES:
            c = await ctx(b, w, 844, True); pg = await c.new_page(); await pg.goto(B + '/'); await pg.wait_for_timeout(300)
            r = await pg.evaluate("""(()=>{const c=document.querySelector('.foot-wm .sig-caret'),s=getComputedStyle(c),r=c.getBoundingClientRect(),e=document.querySelector('.foot-wm .l:last-of-type').getBoundingClientRect();
              return [s.display, s.animationName, r.width>0&&r.height>0, r.left>=e.right-1, document.documentElement.scrollWidth<=innerWidth]})()""")
            check('caret shows and blinks @%d' % w, r[0] == 'block' and r[1] == 'sigBlink' and r[2] and r[3], r)
            check('no overflow from caret @%d' % w, r[4])
            check('no underline on About links @%d' % w, await pg.evaluate(
                "[...document.querySelectorAll('a.lk')].every(a=>getComputedStyle(a).textDecorationLine==='none'&&getComputedStyle(a).borderBottomStyle==='none')"))
            await c.close()
        c = await ctx(b, 390, 844, True, reduced_motion='reduce'); pg = await c.new_page(); await pg.goto(B + '/')
        check('caret static under reduced motion', await pg.evaluate("getComputedStyle(document.querySelector('.sig-caret')).animationName==='none'"))
        await c.close()

        # ---- desktop interactions
        c = await ctx(b, 1440); await c.grant_permissions(['clipboard-read', 'clipboard-write'], origin=B)
        pg = await c.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto(B + '/'); await pg.keyboard.press('Space'); await pg.wait_for_timeout(400)
        check('Get in touch default', (await pg.inner_text('.nav-copy')).lower() == 'get in touch')
        await pg.click('.nav-copy'); await pg.wait_for_timeout(150)
        check('Email copied label', (await pg.inner_text('.nav-copy')).lower() == 'email copied')
        check('clipboard holds email', await pg.evaluate("navigator.clipboard.readText()") == 'joannaosigbeme@gmail.com')
        await pg.wait_for_timeout(1700)
        check('label returns', (await pg.inner_text('.nav-copy')).lower() == 'get in touch')
        await pg.click('.nav [data-theme-toggle]'); await pg.wait_for_timeout(400)
        check('dark theme', await pg.evaluate("document.documentElement.classList.contains('t-dark')"))
        await pg.click('.nav [data-theme-toggle]')
        cur = "(document.querySelector('.nav-links a[aria-current]')||{}).textContent||null"
        seq = {}
        for k, js in [('top', '0'), ('lab', "document.querySelector('#lab').offsetTop+100"), ('footer', 'document.body.scrollHeight')]:
            await pg.evaluate('window.scrollTo(0,%s)' % js); await pg.wait_for_timeout(400); seq[k] = await pg.evaluate(cur)
        check('active section indicator', seq == {'top': 'Work', 'lab': 'Lab', 'footer': None}, seq)
        await pg.evaluate("window.scrollTo(0,0)")
        await pg.click('.nav-links a[data-nav=lab]'); await pg.wait_for_load_state()
        check('/lab opens with Lab current', pg.url.endswith('/lab') and await pg.evaluate(cur) == 'Lab')
        check('/lab empty state or collection', await pg.evaluate("!!document.querySelector('.lp-empty, .lp-grid')"))
        await pg.goto(B + '/work/posa')
        await pg.click('[data-gal-next]'); await pg.wait_for_timeout(700)
        check('gallery moves', await pg.evaluate("document.querySelector('[data-gal-i]').textContent") == '2')
        await pg.locator('[data-lb=posa-gallery]').nth(1).click(); await pg.wait_for_timeout(300)
        check('lightbox opens', await pg.evaluate("!document.querySelector('.lb').hidden"))
        await pg.keyboard.press('Escape'); await pg.wait_for_timeout(200)
        check('lightbox closes, focus returns', await pg.evaluate("document.querySelector('.lb').hidden && document.activeElement.classList.contains('zi')"))
        for u in PAGES + ['/nope']:
            await pg.goto(B + u)
            check('no Concept Data pill on %s' % u, await pg.evaluate("document.querySelectorAll('.chip').length") == 0)
        check('no page errors (desktop)', not errs, errs)
        await c.close()

        # ---- layout sweep: no overflow, no console errors, both themes
        for theme in ['light', 'dark']:
            for w in WIDTHS:
                c = await ctx(b, w, touch=w < 900, color_scheme=theme)
                for u in PAGES:
                    pg = await c.new_page(); errs = []
                    pg.on('pageerror', lambda e: errs.append(str(e)))
                    pg.on('console', lambda m: m.type == 'error' and errs.append(m.text))
                    await pg.goto(B + u); await pg.wait_for_timeout(150)
                    ok = await pg.evaluate("document.documentElement.scrollWidth<=document.documentElement.clientWidth")
                    check('no overflow %s @%d %s' % (u, w, theme), ok)
                    check('no console errors %s @%d %s' % (u, w, theme), not errs, errs[:2])
                    await pg.close()
                await c.close()
        await b.close()
    print('%d passed, %d failed' % (passes[0], len(fails)))
    for f in fails:
        print('FAIL', f)
    sys.exit(1 if fails else 0)

asyncio.run(main())
