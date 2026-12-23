import asyncio
from playwright.async_api import async_playwright
U='http://127.0.0.1:8801/christmas/index.html'
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--no-proxy-server'])
        for tag,(w,h) in {'ip':(390,844),'sa':(360,780)}.items():
            c = await b.new_context(viewport={'width':w,'height':h}, device_scale_factor=2, is_mobile=True, has_touch=True); pg = await c.new_page(); errs=[]
            pg.on('pageerror', lambda e: errs.append(str(e)))
            await pg.goto(U); await pg.wait_for_timeout(1100); await pg.screenshot(path=f'shots/{tag}-0intro.png')
            await pg.wait_for_timeout(2400); await pg.screenshot(path=f'shots/{tag}-1hero.png')
            await pg.evaluate("window.scrollBy(0,innerHeight*.75)"); await pg.wait_for_timeout(900); await pg.screenshot(path=f'shots/{tag}-2hero2.png')
            for i in ['christmas','festive-hours','food','menu','inside','sport','gallery','functions','contact']:
                await pg.evaluate(f"document.getElementById('{i}').scrollIntoView()"); await pg.wait_for_timeout(1000)
                await pg.screenshot(path=f'shots/{tag}-3{i}.png')
            await pg.evaluate("window.scrollTo(0,document.body.scrollHeight-innerHeight*1.6)"); await pg.wait_for_timeout(900); await pg.screenshot(path=f'shots/{tag}-4finale.png')
            sw=await pg.evaluate("document.documentElement.scrollWidth")
            print(tag,'overflow' if sw>w+1 else 'no overflow', errs)
            await c.close()
        await b.close()
asyncio.run(main())
