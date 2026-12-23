import asyncio, sys
from playwright.async_api import async_playwright
U='http://127.0.0.1:8801/christmas/index.html'
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--no-proxy-server'])
        for name,(w,h) in {'d':(1440,900),'m':(390,844)}.items():
            pg = await b.new_page(viewport={'width':w,'height':h}); errs=[]
            pg.on('pageerror', lambda e: errs.append('PAGEERR '+str(e)))
            pg.on('console', lambda m: errs.append(m.text) if m.type=='error' else None)
            await pg.goto(U); await pg.wait_for_timeout(1000)
            await pg.screenshot(path=f'shots/{name}-intro1.png')
            await pg.wait_for_timeout(1400); await pg.screenshot(path=f'shots/{name}-intro2.png')
            await pg.wait_for_timeout(1400)
            print(name,'intro gone:', await pg.evaluate("!document.getElementById('intro')"))
            await pg.screenshot(path=f'shots/{name}-hero.png')
            for i in ['christmas','food','menu','inside','sport','gallery','functions','contact']:
                await pg.evaluate(f"document.getElementById('{i}').scrollIntoView()"); await pg.wait_for_timeout(1100)
                await pg.screenshot(path=f'shots/{name}-{i}.png')
            await pg.evaluate("window.scrollTo(0,document.body.scrollHeight)"); await pg.wait_for_timeout(900)
            await pg.screenshot(path=f'shots/{name}-footer.png')
            sw=await pg.evaluate("document.documentElement.scrollWidth")
            print(name,'scrollW',sw,'OVERFLOW' if sw>w+1 else 'ok', await pg.evaluate("document.querySelector('#countdown').innerText.replace(/\\n/g,' ')"), errs[:5])
            await pg.close()
        await b.close()
asyncio.run(main())
