import asyncio
from playwright.async_api import async_playwright
U='http://127.0.0.1:8801/christmas/index.html'
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--no-proxy-server'])
        ctx = await b.new_context(viewport={'width':1440,'height':900}); pg = await ctx.new_page(); errs=[]
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto(U); await pg.wait_for_timeout(600)
        await pg.mouse.click(700,400); await pg.wait_for_timeout(1000)
        print('skip by click removes intro:', await pg.evaluate("!document.getElementById('intro')"))
        await pg.screenshot(path='shots/d-hero2.png')
        await pg.reload(); await pg.wait_for_timeout(300)
        print('second load shows no intro:', await pg.evaluate("!document.documentElement.classList.contains('show-intro') && !document.getElementById('intro')"))
        for t in ['grills','mains','naan']:
            await pg.click(f'#t-{t}'); await pg.wait_for_timeout(500)
        print('panel:', await pg.evaluate("document.querySelector('.panel.on').id"))
        await pg.evaluate("document.querySelector('.filter[data-cat=food]').click()")
        await pg.evaluate("document.querySelector('.tile[data-lb]:not([hidden])').click()"); await pg.wait_for_timeout(300)
        print('lightbox:', await pg.evaluate("document.getElementById('lb').classList.contains('on')"))
        await pg.keyboard.press('Escape')
        await pg.click('#snowToggle'); print('snow toggle:', await pg.evaluate("document.getElementById('snowToggle').textContent"))
        # reduced motion: no intro, no snow canvas
        rm = await b.new_context(viewport={'width':390,'height':844}, reduced_motion='reduce'); r = await rm.new_page()
        await r.goto(U); await r.wait_for_timeout(500)
        print('reduced motion -> intro shown:', await r.evaluate("document.documentElement.classList.contains('show-intro')"), '| snow canvas:', await r.evaluate("!!document.getElementById('snow')"))
        await r.click('.burger'); await r.wait_for_timeout(500); await r.screenshot(path='shots/m-drawer.png')
        # Christmas Day / New Year modes of the countdown
        for when in ['2026-12-25T12:00:00Z','2026-12-27T20:00:00Z','2027-01-01T10:00:00Z']:
            c = await b.new_context(viewport={'width':1200,'height':800}); q = await c.new_page()
            await q.add_init_script(f"(()=>{{const T=Date.parse('{when}');const R=Date;class D extends R{{constructor(...a){{super(...(a.length?a:[T]))}} static now(){{return T}}}};window.Date=D;}})();try{{sessionStorage.setItem('ba-intro','1')}}catch(e){{}}")
            await q.goto(U); await q.wait_for_timeout(500)
            print(when, '->', await q.evaluate("document.getElementById('countdown').innerText.replace(/\\n/g,' ')"), '| status:', await q.evaluate("document.querySelector('[data-today]').textContent"))
            await c.close()
        print('errors', errs)
        await b.close()
asyncio.run(main())
