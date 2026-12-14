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
PAGES = ['/', '/work/riderpass', '/work/posa', '/work/anime-after-hours', '/work/work-force', '/lab']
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

        # slow connection: the splash starts on first paint, without waiting for fonts or images
        for w, touch in [(1440, False), (390, True)]:
            c = await ctx(b, w, 844 if touch else 900, touch)
            async def slow(route):
                await asyncio.sleep(4); await route.continue_()
            await c.route('**/fonts/**', slow); await c.route('**/images/**', slow)
            pg = await c.new_page(); await pg.goto(B + '/', wait_until='commit')
            await pg.wait_for_timeout(500)
            check('slow connection: splash on screen within 0.5 s @%d' % w, await pg.evaluate(
                "(()=>{const s=document.querySelector('.splash .sp-sheet'),w=document.querySelector('.splash .sp-wm svg');return !!s&&!!w&&s.getBoundingClientRect().height>0})()"))
            await pg.wait_for_timeout(2600)
            check('slow connection: splash ends on time @%d' % w, await pg.evaluate("!document.querySelector('.splash')"))
            await c.close()
        c = await ctx(b, 1440, reduced_motion='reduce'); pg = await c.new_page(); await pg.goto(B + '/'); await pg.wait_for_timeout(300)
        check('splash plays under Reduce Motion (desktop)', await pg.evaluate("!!document.querySelector('.splash')&&document.documentElement.classList.contains('sp')"))
        check('desktop footer dots blink under Reduce Motion', await pg.evaluate("getComputedStyle(document.querySelector('.foot-wm .eye')).animationName==='blink'"))
        await pg.wait_for_timeout(3200)
        check('splash clears and the cards show under Reduce Motion', await pg.evaluate(
            "!document.querySelector('.splash')&&!document.documentElement.classList.contains('sp')&&[...document.querySelectorAll('.deal')].every(e=>+getComputedStyle(e).opacity>0.99)"))
        await c.close()

        # ---- footer: no caret anywhere; the two dots blink by themselves on touch screens
        for w in PHONES:
            c = await ctx(b, w, 844, True); pg = await c.new_page(); await pg.goto(B + '/'); await pg.wait_for_timeout(300)
            r = await pg.evaluate("""(()=>{const e=[...document.querySelectorAll('.foot-wm .eye')].map(x=>getComputedStyle(x));
              return [document.querySelectorAll('.sig-caret, .caret, .foot-wm i:not(.eye):not(.hopper):not(.pu)').length, e.map(s=>s.animationName+' '+s.animationDuration+' '+s.animationIterationCount), document.documentElement.scrollWidth<=innerWidth]})()""")
            check('no caret after the footer wordmark @%d' % w, r[0] == 0, r)
            check('both footer dots blink on touch @%d' % w, all(x == 'blinkTouch 3.2s infinite' for x in r[1]) and len(r[1]) == 2, r)
            check('no overflow @%d' % w, r[2])
            # watch a full cycle: each dot must actually close (scaleY drops) at least once within 4 s
            closed = await pg.evaluate("""new Promise(res=>{const e=[...document.querySelectorAll('.foot-wm .eye')],seen=[false,false],t0=performance.now();
              (function f(){e.forEach((x,i)=>{const m=new DOMMatrix(getComputedStyle(x).transform);if(m.d<0.5)seen[i]=true});
              if(performance.now()-t0<4200)requestAnimationFrame(f);else res(seen)})()})""")
            check('footer dots visibly close and reopen @%d' % w, all(closed), closed)
            check('no underline on About links @%d' % w, await pg.evaluate(
                "[...document.querySelectorAll('a.lk')].every(a=>getComputedStyle(a).textDecorationLine==='none'&&getComputedStyle(a).borderBottomStyle==='none')"))
            await c.close()
        c = await ctx(b, 1440); pg = await c.new_page(); await pg.goto(B + '/'); await pg.wait_for_timeout(300)
        check('desktop footer dots unchanged (slow blink)', await pg.evaluate("getComputedStyle(document.querySelector('.foot-wm .eye')).animationName==='blink'"))
        check('no caret on desktop', await pg.evaluate("document.querySelectorAll('.sig-caret').length===0"))
        await c.close()
        # ---- splash across repeated fresh opens, reloads, tabs and internal navigation (desktop and phone)
        for w, touch in [(1440, False), (390, True), (375, True)]:
            c = await ctx(b, w, 844 if touch else 900, touch)
            shown = []
            for k in range(5):                                        # five separate fresh opens (new tabs)
                pg = await c.new_page(); await pg.goto(B + '/'); await pg.wait_for_timeout(250)
                shown.append(await pg.evaluate("!!document.querySelector('.splash')")); await pg.close()
            check('splash on 5/5 fresh opens @%d' % w, all(shown), shown)
            pg = await c.new_page(); await pg.goto(B + '/'); await pg.wait_for_timeout(250)
            rl = []
            for k in range(3):
                await pg.reload(); await pg.wait_for_timeout(250); rl.append(await pg.evaluate("!!document.querySelector('.splash')"))
            check('splash on 3/3 reloads @%d' % w, all(rl), rl)
            await pg.goto(B + '/work/anime-after-hours'); await pg.wait_for_timeout(200)
            await pg.go_back(); await pg.wait_for_timeout(300)
            check('no splash on Back from a case study @%d' % w, await pg.evaluate("!document.querySelector('.splash')"))
            await pg.goto(B + '/lab'); await pg.wait_for_timeout(200)
            await pg.click('.nav-wm'); await pg.wait_for_load_state(); await pg.wait_for_timeout(300)
            check('no splash after a link home from /lab @%d' % w, await pg.evaluate("!document.querySelector('.splash')"))
            await pg.wait_for_timeout(11000)                          # the note has expired: a reload is fresh
            await pg.reload(); await pg.wait_for_timeout(250)
            check('splash on reload after internal navigation @%d' % w, await pg.evaluate("!!document.querySelector('.splash')"))
            await c.close()
        c = await ctx(b, 390, 844, True, reduced_motion='reduce'); pg = await c.new_page(); await pg.goto(B + '/')
        await pg.wait_for_timeout(300)
        check('splash plays under Reduce Motion (phone)', await pg.evaluate("!!document.querySelector('.splash')"))
        check('phone footer dots blink under Reduce Motion', await pg.evaluate(
            "[...document.querySelectorAll('.foot-wm .eye')].every(x=>getComputedStyle(x).animationName==='blinkTouch')"))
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
        check('gallery next button moves', await pg.evaluate("document.querySelector('[data-gal-i]').textContent") == '2')
        await pg.keyboard.press('ArrowRight'); await pg.wait_for_timeout(700)
        check('gallery right arrow key works after button focus', await pg.evaluate("document.querySelector('[data-gal-i]').textContent") == '3')
        await pg.keyboard.press('ArrowLeft'); await pg.wait_for_timeout(700)
        check('gallery left arrow key works after button focus', await pg.evaluate("document.querySelector('[data-gal-i]').textContent") == '2')
        await pg.click('[data-gal-prev]'); await pg.wait_for_timeout(700)
        check('gallery previous button moves', await pg.evaluate("document.querySelector('[data-gal-i]').textContent") == '1')
        await pg.locator('[data-lb=posa-gallery]').nth(1).click(); await pg.wait_for_timeout(300)
        check('lightbox opens', await pg.evaluate("!document.querySelector('.lb').hidden"))
        check('lightbox next arrow click works', await pg.evaluate("document.querySelector('.lb-count').textContent.startsWith('02')"))
        await pg.locator('.lb-next').click(); await pg.wait_for_timeout(150)
        check('lightbox desktop next arrow advances', await pg.evaluate("document.querySelector('.lb-count').textContent.startsWith('03')"))
        await pg.locator('.lb-prev').click(); await pg.wait_for_timeout(150)
        check('lightbox desktop previous arrow returns', await pg.evaluate("document.querySelector('.lb-count').textContent.startsWith('02')"))
        await pg.keyboard.press('ArrowRight'); await pg.wait_for_timeout(150)
        check('lightbox right arrow key advances', await pg.evaluate("document.querySelector('.lb-count').textContent.startsWith('03')"))
        await pg.keyboard.press('ArrowLeft'); await pg.wait_for_timeout(150)
        check('lightbox left arrow key returns', await pg.evaluate("document.querySelector('.lb-count').textContent.startsWith('02')"))
        await pg.keyboard.press('Escape'); await pg.wait_for_timeout(200)
        check('lightbox Escape closes and focus returns', await pg.evaluate("document.querySelector('.lb').hidden && document.activeElement.classList.contains('zi')"))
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
