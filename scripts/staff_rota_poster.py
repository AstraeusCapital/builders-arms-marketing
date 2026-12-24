"""Christmas staff rota poster. Edit ROTA and re-run -> output/builders_arms_staff_rota_christmas.jpg"""
import os
from PIL import Image
from festive_hours_poster import *
ROTA = [
    ('CHRISTMAS EVE', 'THURSDAY 24 DEC', [('Deepak', 'OPENS 2PM'), ('Subodh', '3PM'), ('Binam & Anup', '5PM')]),
    ('CHRISTMAS DAY', 'FRIDAY 25 DEC', [('Ritiz', 'OPENS 11:30AM'), ('Deepak', '12PM TO 4PM'), ('Everyone else', 'OFF')]),
    ('BOXING DAY', 'SATURDAY 26 DEC', [('Subodh', 'OPENS 12PM'), ('Binam', '1:30PM'), ('Deepak', '3PM'), ('Anup', '3:30PM')]),
    ('BANK HOLIDAY', 'MONDAY 28 DEC', [('Binam & Anup', 'OPEN 2PM'), ('Deepak', '3:30PM')]),
    ('TUESDAY', '29 DECEMBER', [('As normal', '')]),
    ('WEDNESDAY', '30 DECEMBER', [('As normal', 'DEEPAK OPENS')]),
    ("NEW YEAR'S EVE", 'THURSDAY 31 DEC', [('Subodh', 'OPENS 3PM'), ('Binam', '4PM'), ('Deepak', '4:30PM')]),
    ("NEW YEAR'S DAY", 'FRIDAY 1 JAN', [('As normal', '')]),
]
H, L, R, LH, PAD = 1920, 125, 955, 45, 28
im = scene(H, 150, 110)
p = Image.open(os.path.join(ROOT, 'brand', 'logo_plaque.png')).convert('RGBA'); p = p.resize((440, round(440 * p.height / p.width)), Image.LANCZOS)
im.paste(p, (320, 252), p)
put(im, 'Christmas Rota', F(PLAYF, 126), 372, foil=True)
y = 506; fn, fd, fp, ft = F(BEBAS, 52), F(BARLOW, 27), F(BARLOW, 42), F(BEBAS, 46)
for day, date, who in ROTA:
    rule(im, y, L - 15, R + 15); h = max(len(who) * LH, 72) + PAD
    t = y + (h - 72) // 2 if len(who) < 3 else y + PAD // 2 + 4
    put(im, day, fn, t + 3, x=L); put(im, date, fd, t + 52, SOFT, x=L + 2, tr=2)
    c = y + (h - len(who) * LH) / 2
    for n, tm in who:
        dim = n in ('As normal', 'Everyone else')
        put(im, n, fp, round(c + (LH - 30) / 2 + 1), SOFT if dim else CREAM, x=460)
        if tm: put(im, tm, ft, round(c + (LH - 32) / 2 + 1), SOFT, right=R, foil=tm != 'OFF')
        c += LH
    y += h
rule(im, y, L - 15, R + 15); print('rows end', y)
im.save(os.path.join(ROOT, 'output', 'builders_arms_staff_rota_christmas.jpg'), quality=96, subsampling=0)
