#!/usr/bin/env python3
"""Builds the everyday and Christmas versions of thebuildersarms.com from one source."""
import json, os, re, shutil, sys, zipfile, html as H
ROOT = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(ROOT, 'src')
rd = lambda n: open(os.path.join(SRC, n), encoding='utf-8').read()
sys.path.insert(0, SRC)
import xmas_parts as XP

PHONE, TEL = '01902 352027', 'tel:01902352027'
FB = 'https://www.facebook.com/thebuildersarmswolves/'
IG = 'https://www.instagram.com/thebuildersarm/'
MSG = 'https://m.me/thebuildersarmswolves'
REVIEW = 'https://g.page/r/CRKlGj_Zi9naEAE/review'
MAPS = 'https://www.google.com/maps/search/?api=1&query=The+Builders+Arms+36+Derry+St+Wolverhampton+WV2+1EY'

# ───────────────────────── icons ─────────────────────────
ICONS = {
 'phone': '<path d="M5 4h4l2 5-2.5 1.5a11 11 0 0 0 5 5L15 13l5 2v4a2 2 0 0 1-2 2A16 16 0 0 1 3 6a2 2 0 0 1 2-2z"/>',
 'search': '<circle cx="11" cy="11" r="6.500"/><path d="M16 16l5 5"/>',
 'pin': '<path d="M12 21s7-6.2 7-11.5A7 7 0 0 0 5 9.500C5 14.800 12 21 12 21z"/><circle cx="12" cy="9.500" r="2.500"/>',
 'clock': '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>',
 'arrow': '<path d="M5 12h14M13 6l6 6-6 6"/>',
 'plus': '<path d="M12 5v14M5 12h14"/>',
 'ball': '<circle cx="12" cy="12" r="9"/><path d="M12 7.500l4 3-1.500 4.500h-5L8 10.500z"/><path d="M12 3v4.500M3.500 10l4.500.5M6.500 19l3-4M17.500 19l-3-4M20.500 10l-4.500.5"/>',
 'trophy': '<path d="M8 4h8v5a4 4 0 0 1-8 0z"/><path d="M8 6H5a3 3 0 0 0 3 4M16 6h3a3 3 0 0 1-3 4M12 13v4M8.500 20h7M10 17h4"/>',
 'glove': '<path d="M7 11V7a3 3 0 0 1 6 0M13 8a2.500 2.500 0 0 1 5 0v5a5 5 0 0 1-5 5H9a4 4 0 0 1-4-4v-1a2 2 0 0 1 2-2h5"/><path d="M8 18v2h8v-2"/>',
 'users': '<circle cx="9" cy="8" r="3"/><path d="M3 20a6 6 0 0 1 12 0"/><circle cx="17" cy="9" r="2.500"/><path d="M16 14.500a5 5 0 0 1 5 5"/>',
 'glass': '<path d="M6 4h9v14a2 2 0 0 1-2 2H8a2 2 0 0 1-2-2z"/><path d="M15 8h2a2 2 0 0 1 2 2v3a2 2 0 0 1-2 2h-2M6 9h9"/>',
 'star': '<path d="M12 3l2.600 5.600 6.100.700-4.500 4.200 1.200 6L12 16.600 6.600 19.500l1.200-6L3.300 9.300l6.100-.700z"/>',
 'tree': '<path d="M12 3l4 5h-2l3.500 4.500H15l4 5H5l4-5H6.500L10 8H8z"/><path d="M12 17.500V21"/>',
 'gift': '<path d="M4 11h16v9H4zM3 7h18v4H3zM12 7v13"/><path d="M12 7c-1-3-5-3.500-5-1s3 1 5 1zm0 0c1-3 5-3.500 5-1s-3 1-5 1z"/>',
 'briefcase': '<path d="M3 8h18v11H3zM9 8V5h6v3M3 13h18"/>',
 'menu': '<path d="M6 3h12v18l-3-2-3 2-3-2-3 2zM9 8h6M9 12h6"/>',
 'chilli': '<path fill="currentColor" stroke="none" d="M13.200 6.300c4.600.300 7.300 4.200 5.600 8.300-1.900 4.600-8.700 7.300-15.800 5.200 5.300-1.300 7.600-4.600 8.200-9.200.200-1.700.800-3.400 2-4.300z"/><path d="M14.500 6.200c-.200-2 .900-3.300 3-3.500" stroke="#2f7d3a" stroke-width="2"/>',
 'fb': '<path d="M24 12.070C24 5.400 18.630 0 12 0S0 5.400 0 12.070C0 18.100 4.390 23.100 10.130 24v-8.440H7.080v-3.490h3.050V9.410c0-3.020 1.790-4.690 4.530-4.690 1.310 0 2.680.240 2.680.240v2.970h-1.510c-1.490 0-1.960.930-1.960 1.890v2.250h3.330l-.530 3.490h-2.800V24C19.610 23.100 24 18.100 24 12.070z"/>',
 'ig': '<rect x="3" y="3" width="18" height="18" rx="5"/><circle cx="12" cy="12" r="4"/><circle cx="17.300" cy="6.700" r="1" fill="currentColor" stroke="none"/>',
 'msg': '<path d="M12 0C5.240 0 0 4.950 0 11.640c0 3.500 1.440 6.530 3.770 8.620.200.170.310.420.320.680l.070 2.130c.020.680.720 1.120 1.340.850l2.380-1.050c.200-.090.420-.100.630-.050 1.100.300 2.270.460 3.490.460 6.760 0 12-4.950 12-11.640C24 4.950 18.760 0 12 0zm7.200 8.930l-3.520 5.600c-.560.880-1.750 1.100-2.600.480l-2.800-2.100a.720.720 0 0 0-.860 0l-3.780 2.870c-.500.380-1.160-.220-.820-.750l3.520-5.600c.560-.880 1.750-1.100 2.600-.480l2.800 2.100c.260.200.600.200.860 0l3.780-2.870c.500-.380 1.160.220.820.750z"/>',
}
FILL = {'fb', 'msg'}
def sprite(X=False):
    return '<svg width="0" height="0" style="position:absolute" aria-hidden="true"><defs>' + (XP.defs() if X else '') + ''.join(
        f'<symbol id="i-{k}" viewBox="0 0 24 24">{v.replace(".500",".5").replace(".600",".6").replace(".700",".7").replace(".300",".3").replace(".200",".2").replace(".100",".1").replace(".800",".8")}</symbol>' for k, v in ICONS.items()) + '</defs></svg>'
def ic(name, cls=''):
    c = 'icon' + (' fill' if name in FILL else '') + (' ' + cls if cls else '')
    return f'<svg class="{c}" aria-hidden="true"><use href="#i-{name}"/></svg>'

# ───────────────────────── menu (source: Builders_Arms_Food_Menu_FINAL.pdf, 29 Nov 2026) ─────────────────────────
# item: (name, price, description, markers)   markers: h=spicy, hh=hot (madras), hhh=very hot (vindaloo), n=nuts, g=gluten, d=dairy
NV_STARTERS = [
 ('Chicken Tikka', '7.50', 'Chicken pieces marinated overnight in yoghurt, garlic, ginger paste and mixed spices, cooked in the clay oven.', 'd'),
 ('Chicken Wings', '6.50', 'Chicken wings marinated in yoghurt, garlic, ginger and mixed spices, cooked in the clay oven.', 'd'),
 ('Lamb Seekh Kebab', '8.50', 'Skewered tender minced lamb marinated in spices, gently cooked in the clay oven.', ''),
 ('Fish Pakora', '8.95', 'Fish pieces coated in spicy batter, deep fried until golden and crispy.', ''),
 ('Chicken Pakora', '8.00', 'Chicken pieces coated in spicy batter, deep fried until golden and crispy.', 'g'),
 ('Crispy Prawns', '11.00', '', 'g'),
 ('Crispy Wings', '8.00', '', 'g'),
 ('Crispy Chilli Wings', '9.00', '', 'g h'),
 ('Chicken Taka Tak', '8.50', 'Chicken tikka cooked with onion and peppers in chilli sauce.', 'g h'),
 ('Tandoori Fish', '10.50', 'Fish pieces marinated in yoghurt, garlic, ginger and mixed spices, gently cooked in the clay oven.', 'd'),
 ('Tadka Lamb Chops (5 pieces)', '14.00', '', 'h'),
 ('Lamb Chops (5 pieces)', '13.00', '', 'd'),
]
VEG_STARTERS = [
 ('Papadom (2 pc)', '3.50', 'Served with dips and salad.', ''),
 ('Tandoori Paneer Tikka', '9.50', 'Cottage cheese marinated in yoghurt, garlic, ginger and mixed spices, cooked gently in the clay oven.', 'd'),
 ('Paneer Pakora', '8.50', 'Cottage cheese pieces coated in spicy batter, deep fried until golden and crispy.', 'd'),
 ('Maharaja Mushrooms', '10.00', 'Golden mushroom kofta in a rich, creamy cheese sauce, finished with fresh parsley and delicate herbs.', 'g d'),
 ('Garlic Chilli Mushrooms', '8.00', '', 'g h'),
 ('Chilli Paneer', '8.50', '', 'g h'),
 ('Onion Bhaji', '6.00', '', 'g'),
]
GRILLS = [
 ('Mixed Grill', 'Chicken Tikka, Chicken Wings, Lamb Seekh Kebab, Fish and Lamb Chops.', ('Full Platter', '23.95'), ('Medium Platter', '18.95')),
 ('Boneless Grill', 'Fish Pakora, Chicken Tikka and Lamb Seekh Kebab.', ('Large Grill', '20.95'), ('Medium Grill', '17.95')),
 ('Veg Grill', 'Onion Bhaji, Gobi Manchurian, Tandoori Paneer Tikka and Soya Chilli.', ('Large Grill', '20.95'), ('Medium Grill', '16.95')),
]
INDO = [
 ('Chicken Noodles', '8.50', '', 'g'), ('Prawn Noodles', '11.50', '', 'g'), ('Veg Noodles', '8.00', '', 'g'),
 ('Chilli Prawns', '11.50', '', 'g h'), ('Gobi Manchurian', '7.95', '', 'g h'), ('Chilli Chicken', '8.95', '', 'g h'),
 ('Chilli Fish', '9.50', '', 'g h'), ('Soya Chilli', '8.50', '', 'g h'),
 ('Salt and Pepper Chicken', '8.50', '', 'g'), ('Salt and Pepper Prawns', '11.00', '', 'g'), ('Salt and Pepper Mushroom', '8.00', '', 'g'),
]
# (name, chicken, lamb, prawns, desc, markers)
MAINS = [
 ('Curry', '9.50', '10.50', '12.95', 'Choice of meat cooked in Indian spices in an onion and garlic sauce.', ''),
 ('Balti', '10.50', '11.50', '13.50', 'Choice of meat cooked with onion and mixed peppers.', ''),
 ('Karahi', '10.50', '11.50', '13.50', 'Choice of meat cooked in a thick tomato, garlic and ginger blend with spicy onion sauce & mixed pepper.', ''),
 ('Madras', '10.50', '11.50', '13.50', 'Choice of meat cooked in a thick sauce full of strong spices.', 'hh'),
 ('Bhuna', '10.50', '11.50', '13.50', 'Choice of meat cooked with thick bhuna sauce.', ''),
 ('Jalfrezi', '10.50', '11.50', '13.50', 'Choice of meat cooked in a garlic sauce with sliced capsicum, onion, fresh green chillies and ginger.', 'h'),
 ('Saag', '10.50', '11.50', '13.50', 'Choice of meat cooked in curried spinach with spicy garlic and ginger sauce.', 'd'),
 ('Korma', '10.95', '11.95', '13.95', 'Choice of meat slow-cooked in a mild, creamy almond sauce & coconut sauce.', 'd n'),
 ('Butter', '10.95', '11.95', '13.95', 'Choice of meat cooked in a mild butter and tomato sauce with coconut sauce.', 'd n'),
 ('Tikka Masala', '10.95', '11.95', '13.95', 'Choice of meat grilled in the clay oven, then cooked in a sweet and creamy tomato sauce with almonds & coconut.', 'd n'),
 ('Labadar', '10.95', '11.95', '13.95', 'Choice of meat cooked in a delicious homemade gravy with a touch of single cream.', 'd n'),
 ('Dopiaza', '10.95', '11.95', '13.50', 'Choice of meat cooked with plenty of onions in a rich, spicy masala gravy, infused with traditional aromatic spices.', ''),
 ('Vindaloo', '10.95', '11.95', '13.50', 'Choice of meat cooked in an intensely hot, fiery masala gravy with garlic and a powerful blend of traditional Indian spices.', 'hhh'),
]
RECS = [
 ('Keema Peas', '12.00', 'Minced lamb with onions, garlic, spices and peas.', ''),
 ('Lamb Punjabi Bhuna', '12.95', 'Tender lamb cooked in north Indian flavours.', 'h'),
 ('Lamb Sharabi', '12.95', 'Lamb cooked with Indian spices and a touch of whiskey.', 'h'),
 ('Lamb On The Bone', '13.50', 'Slow-braised with homemade herbs and spices.', ''),
 ('Lamb Rara', '12.95', 'Lamb and lamb mince with peas in a thick sauce.', ''),
 ('Masaladar Soya Curry', '10.50', 'Tender soya chunks cooked in a rich, aromatic Indian sauce with traditional spices. A hearty, flavourful vegetarian delight.', 'g'),
 ('Methi Chicken', '11.50', 'Chicken cooked with fenugreek and a hint of fresh spinach.', 'd'),
 ('Achari Chicken', '11.50', 'Chicken curry with homemade pickle flavours.', ''),
 ('Fish Curry', '11.50', 'Boneless fish cooked in spices with an onion, garlic and ginger sauce.', ''),
 ('South Indian Garlic Chilli Chicken', '12.50', 'Chicken in a thick, garlicky South Indian chilli sauce with coconut cream and curry leaves.', 'h'),
 ('Shahi Bhuna', '14.00', 'A delicious combination of chicken, lamb and prawns, slow-cooked together in a rich, aromatic Indian curry sauce.', 'd'),
]
VEG_MAINS = [
 ('Paneer Malai Methi', '9.50', 'Indian cottage cheese cooked with fenugreek and a hint of fresh spinach.', 'd'),
 ('Mattar Paneer', '9.00', 'Indian cottage cheese and green peas cooked with exotic spices.', 'd'),
 ('Saag Aloo', '7.50', 'Potato cooked with fresh spinach puree.', 'd'),
 ('Shahi Paneer', '9.00', 'Cottage cheese cooked in a buttery tomato sauce with a hint of coconut and almonds.', 'd n'),
 ('Dal Makhani', '8.50', 'Mixed lentils cooked with butter and cream.', 'd'),
 ('Bhindi Masala', '8.50', 'Fresh okra cooked with onions, ginger, garlic and a mix of spices.', ''),
 ('Saag Paneer', '9.50', 'Indian cottage cheese chunks cooked in spicy curried spinach.', 'd'),
 ('Chana Masala', '7.50', 'Chickpeas cooked in a dry spicy masala or sauce.', ''),
 ('Tadka Daal', '8.00', 'Lentils fried in onions, garlic and ginger.', ''),
 ('Mixed Veg Sabji', '8.00', 'Vegetables cooked in a dry masala sauce.', 'd'),
 ('Karahi Paneer', '9.50', 'Indian cottage cheese cubes cooked in a thick tomato, garlic and ginger blend, fried in spicy onion & mixed peppers.', 'd'),
 ('Mushroom Bhaji', '8.00', 'Fresh mushrooms cooked with onions, ginger, garlic and a mix of spices.', 'd'),
 ('Paneer Butter Masala', '9.50', 'Indian cottage cheese cubes cooked in a rich tomato, ginger, garlic and onion with almond & coconut.', 'd n'),
]
BIRYANI = [('Chicken Biryani', '10.95', '', ''), ('Lamb Biryani', '11.95', '', ''), ('Prawn Biryani', '13.50', '', ''), ('Veg Biryani', '9.50', '', 'd'),
           ('Mixed Biryani', '13.95', 'Chicken and lamb.', ''), ("Builder's Biryani", '14.50', 'Chicken, lamb and prawns.', '')]
WRAPS = [('Chicken Tikka Wrap', '7.95', '', 'g d'), ('Kebab Wrap', '8.50', '', 'g d'), ('Fish Wrap', '8.00', '', 'g d'), ('Mix Wrap', '8.95', '', 'g d')]
RICE = [('Basmati Rice', '3.00', '', ''), ('Pilau Rice', '3.25', '', 'd'), ('Egg Fried Rice', '3.50', '', ''), ('Garlic Fried Rice', '3.25', '', ''),
        ('Mushroom Rice', '3.50', '', ''), ('Keema Rice', '4.95', '', ''), ('Chicken Fried Rice', '5.50', '', 'g')]
CHIPS = [('Plain Chips', '2.95', '', ''), ('Chilli Chips', '3.50', '', 'h'), ('Dry Masala Chips', '3.50', '', ''), ('Cheesy Chilli Chips', '4.50', '', 'd h'), ('Cheesy Chips', '4.00', '', 'd')]
NAAN = [('Plain Naan', '2.50', '', 'g d'), ('Chilli Naan', '2.90', '', 'g d h'), ('Garlic Naan', '2.90', '', 'g d'), ('Coriander Naan', '2.90', '', 'g d'),
        ('Cheese Naan', '3.75', '', 'g d'), ('Garlic Cheese Naan', '3.95', '', 'g d'), ('Cheese Chilli Naan', '3.95', '', 'g d h'), ('Peshwari Naan', '3.75', '', 'g d n'),
        ('Keema Naan', '3.75', '', 'g d'), ('Cheese Keema Naan', '4.00', '', 'g d'), ('Onion Kulcha Naan', '3.50', '', 'g d'), ('Paneer Kulcha Naan', '3.75', '', 'g d'),
        ('Tandoori Roti', '2.25', '', 'g'), ('Tandoori Paratha', '3.50', '', 'g d')]
EXTRAS = [('Indian Salad', '3.95', '', ''), ('Sauce Dips', '0.50', '', ''),
          ('Extra Curry Sauce', '4.50', 'Korma, Masala, Butter, Madras, Jalfrezi, Balti and other curry sauces.', 'd n'), ('Green Salad', '1.50', '', ''), ('Raita', '2.95', '', 'd')]
KIDS = [('Veg Fingers', '4.50', '', 'g'), ('Fish Fingers', '4.50', '', 'g'), ('Chicken Nuggets', '4.50', '', 'g')]

e = lambda s: H.escape(s, quote=False)
FEAT = ' data-feat="1"'
def marks(m):
    out = ''
    for k in m.split():
        if k == 'h': out += f'<span class="mk hot" title="Spicy">{ic("chilli")}<span class="sr">Spicy</span></span>'
        elif k == 'hh': out += f'<span class="mk hot" title="Hot">{ic("chilli")}{ic("chilli")}<span class="sr">Hot</span></span>'
        elif k == 'hhh': out += f'<span class="mk hot" title="Very hot">{ic("chilli")}{ic("chilli")}{ic("chilli")}<span class="sr">Very hot</span></span>'
        else:
            lab = {'n': 'Contains nuts', 'g': 'Contains gluten', 'd': 'Contains dairy'}[k]
            out += f'<span class="mk {k}" title="{lab}" aria-hidden="true">{k.upper()}</span><span class="sr">{lab}</span>'
    return out
def item(name, price, desc, m):
    d = f'<p class="item-desc">{e(desc)}</p>' if desc else ''
    return f'<div class="item"><div class="item-name">{e(name)}{marks(m)}</div><div class="item-price">£{price}</div>{d}</div>'
def items(lst, cls=''):
    return f'<div class="items {cls}">' + ''.join(item(*i) for i in lst) + '</div>'
def panel(pid, title, sub, inner, on=False):
    s = f'<p>{e(sub)}</p>' if sub else ''
    return f'<div class="panel{" on" if on else ""}" id="m-{pid}" role="tabpanel" aria-labelledby="t-{pid}"><div class="panel-head"><h3>{e(title)}</h3>{s}</div>{inner}</div>'

SPICE = ('<p class="note spice-note">Choose your spice level: <b>Mild</b>, <b>Medium</b>, <b>Madras</b> ' + marks('hh') + ' or <b>Vindaloo</b> ' + marks('hhh') + '. Just tell us when you order.</p>')
def menu_html():
    tabs = [('starters', 'Non Veg Starters'), ('vegstarters', 'Veg Starters'), ('grills', 'Sizzling Grills'), ('indo', 'Indo Chinese'),
            ('mains', 'Non Veg Mains'), ('recs', "Builder's Recommendations"), ('veg', 'Veg Mains'), ('biryani', 'Biryani & Wraps'),
            ('rice', 'Rice & Chips'), ('naan', 'Naan & Extras'), ('kids', 'Kids')]
    t = '<div class="tabs-wrap"><div class="tabs" role="tablist" aria-label="Menu sections">' + ''.join(
        f'<button class="tab" role="tab" id="t-{k}" data-tab="{k}" aria-controls="m-{k}" aria-selected="{"true" if i == 0 else "false"}" tabindex="{0 if i == 0 else -1}">{e(v)}</button>'
        for i, (k, v) in enumerate(tabs)) + '</div></div>'
    grills = '<div class="grills">' + ''.join(
        f'<div class="grill"><h4>{e(n)}</h4><p>Includes {e(d)}</p><div class="grill-prices"><div><b>£{a[1]}</b><small>{e(a[0])}</small></div><div><b>£{b[1]}</b><small>{e(b[0])}</small></div></div></div>'
        for n, d, a, b in GRILLS) + '</div><p class="note">Medium serves 2. Large and Full Platter serve 3. All grills are served with fresh salad, mint sauce and chilli sauce.</p>'
    mains = '<div class="mains"><div class="mains-cols"><span>Dish</span><span>Chicken</span><span>Lamb</span><span>Prawns</span></div>' + ''.join(
        f'<div class="main-row" data-s="chicken lamb prawn prawns curry"><div class="item-name">{e(n)}{marks(m)}</div>'
        f'<div class="item-price"><small>Chicken</small>£{c}</div><div class="item-price"><small>Lamb</small>£{l}</div><div class="item-price"><small>Prawns</small>£{p}</div>'
        + (f'<p class="item-desc">{e(d)}</p>' if d else '') + '</div>' for n, c, l, p, d, m in MAINS) + '</div>'
    request = (f'<div class="request"><div class="seal">{ic("star")}</div><div><h4>Special Requests</h4><p>Our chefs are highly experienced and passionate about cooking. '
               'If there is a particular dish you enjoy that isn\'t listed on our menu, please speak to a member of staff. We will always do our best to prepare it for you.</p></div>'
               f'<a class="btn btn-gold" href="{TEL}">{ic("phone")} Call Us</a></div>')
    def split(a_title, a_sub, a, b_title, b_sub, b):
        f = lambda t, s, l: f'<div><h4>{e(t)}</h4>' + (f'<p class="sub">{e(s)}</p>' if s else '') + items(l) + '</div>'
        return '<div class="split">' + f(a_title, a_sub, a) + f(b_title, b_sub, b) + '</div>'
    p = ''.join([
        panel('starters', 'Non Veg Starters', 'From the clay oven and the fryer', items(NV_STARTERS), True),
        panel('vegstarters', 'Veg Starters', '', items(VEG_STARTERS)),
        panel('grills', 'Sizzling Grills', 'Straight from the tandoor to your table', grills),
        panel('indo', 'Indo Chinese', 'Bold, fiery fusion favourites', items(INDO)),
        panel('mains', 'Non Veg Mains', 'Choose chicken, lamb or prawns', mains + SPICE + request),
        panel('recs', "The Builder's Recommendations", 'The dishes our regulars come back for', items(RECS)),
        panel('veg', 'Veg Mains', '', items(VEG_MAINS) + SPICE),
        panel('biryani', 'Biryani & Wraps', '', split('Biryani', 'All biryani served with curry sauce.', BIRYANI, 'Wraps', 'Naan wrap filled with your choice of filling and fresh salad.', WRAPS)),
        panel('rice', 'Rice & Chips', '', split('Rice', '', RICE, 'Chips', '', CHIPS)),
        panel('naan', 'Naan, Roti & Extras', '', split('Naan / Roti', '', NAAN, 'Extras', '', EXTRAS)),
        panel('kids', 'Kids Menu', '', items(KIDS, 'one')),
    ])
    legend = (f'<div class="legend"><span>{marks("h")} Spicy</span><span>{marks("n")} Nuts</span><span>{marks("g")} Gluten</span><span>{marks("d")} Dairy</span>'
              '<p><strong>Please note:</strong> all our food may contain traces of nuts. Please inform us of any food allergies before ordering. '
              'All our food is freshly prepared by our chefs, so please allow a little extra time during busy periods. We appreciate your patience.</p></div>')
    search = ('<div class="find" role="search"><label class="sr" for="find">Search the menu</label><svg class="icon" aria-hidden="true"><use href="#i-search"/></svg>'
              '<input id="find" type="search" placeholder="Find a dish, e.g. paneer" autocomplete="off" enterkeyhint="search">'
              '<button type="button" id="findX" aria-label="Clear search" hidden>×</button></div><p class="find-n" id="findN" role="status"></p>')
    return search + t + p + legend

def count_menu():
    return sum(len(x) for x in [NV_STARTERS, VEG_STARTERS, INDO, MAINS, RECS, VEG_MAINS, BIRYANI, WRAPS, RICE, CHIPS, NAAN, EXTRAS, KIDS]) + len(GRILLS)

def price_of(name):
    """Price straight from the menu data, so a photo card can never disagree with the menu."""
    for lst in (NV_STARTERS, VEG_STARTERS, INDO, RECS, VEG_MAINS, BIRYANI, WRAPS, RICE, CHIPS, NAAN, EXTRAS, KIDS):
        for i in lst:
            if i[0] == name: return i[1]
    raise KeyError(name)

# ───────────────────────── page pieces ─────────────────────────
# better cover frames. New file names on purpose, so nobody is served the old ones from cache
POSTERS = {'signature_lamb': 'signature_lamb_v2', 'professional': 'professional_v2'}
poster = lambda n: f'assets/posters/{POSTERS.get(n, n)}.jpg'
def ny(xmas, new_year):
    """Christmas build only: text that src/xmas.js swaps for the New Year wording from 27 December."""
    return f'<x-t data-ny="{H.escape(new_year)}">{xmas}</x-t>'  # own tag, so no "span" styling catches it
def vid(name, cls='', extra=''):
    c = f' class="{cls}"' if cls else ''
    return f'<video{c} muted loop playsinline preload="none" poster="{poster(name)}" data-src="assets/{name}.mp4" {extra}></video>'

def pvid(names):
    lst = ','.join(f'assets/{n}.mp4' for n in names)
    return f'<video muted playsinline preload="none" poster="{poster(names[0])}" data-src="assets/{names[0]}.mp4" data-list="{lst}"></video>'
DIMS = json.load(open(os.path.join(SRC, 'video_dims.json'), encoding='utf-8'))
tall = lambda n: DIMS[n][1] > DIMS[n][0]

HOURS_ROWS = [(1, 'Monday', '4pm – 10pm'), (2, 'Tuesday', '4pm – 10pm'), (3, 'Wednesday', '4pm – 10pm'), (4, 'Thursday', '4pm – 10pm'),
              (5, 'Friday', '3pm – 10:30pm'), (6, 'Saturday', '2pm – 10:30pm'), (0, 'Sunday', '2pm – 10pm')]
HOURS_JS = {0: [840, 1320], 1: [960, 1320], 2: [960, 1320], 3: [960, 1320], 4: [960, 1320], 5: [900, 1350], 6: [840, 1350]}
# festive opening times supplied by the pub (pub and kitchen open together; Christmas Day is drinks only)
FESTIVE = [
 ('Christmas Eve', 'Thursday 24 December', 'Open from 3pm', '', '2026-12-24', {'o': 900}),
 ('Christmas Day', 'Friday 25 December', '11:30am – 4pm', 'Drinks only. Kitchen closed.', '2026-12-25', {'o': 690, 'c': 960, 'note': 'drinks only, kitchen closed'}),
 ('Boxing Day', 'Saturday 26 December', 'Open from 12pm', '', '2026-12-26', {'o': 720}),
 ('Bank Holiday Monday', 'Monday 28 December', 'Open from 2pm', '', '2026-12-28', {'o': 840}),
 ("New Year's Eve", 'Thursday 31 December', 'Open from 3pm', '', '2026-12-31', {'o': 900}),
 ("New Year's Day", 'Friday 1 January', 'Open from 2pm', '', '2027-01-01', {'o': 840}),
]

def build(theme):
    X = theme == 'christmas'
    title = ("Christmas at The Builder's Arms | Desi Pub & Grill, Wolverhampton" if X else "The Builder's Arms | Desi Pub & Grill, Wolverhampton")
    desc = ("Christmas at The Builder's Arms, Wolverhampton. Sizzling mixed grills, homemade Punjabi curries, a well-stocked bar and live sport. Tables and large groups welcome all December. Call 01902 352027."
            if X else "The Builder's Arms, Wolverhampton's Desi pub and grill. Sizzling mixed grills, homemade Punjabi curries, live sport, a beer garden and private parties. 36 Derry St, WV2 1EY. Call 01902 352027.")
    ld = {"@context": "https://schema.org", "@type": "Restaurant", "name": "The Builder's Arms", "image": "https://www.thebuildersarms.com/assets/og.jpg",
          "url": "https://www.thebuildersarms.com/", "telephone": "+441902352027", "alternateName": "The Builders Arms", "hasMap": MAPS, "hasMenu": "https://www.thebuildersarms.com/#menu", "priceRange": "££", "servesCuisine": ["Indian", "Punjabi", "Indo-Chinese", "Grill"],
          "address": {"@type": "PostalAddress", "streetAddress": "36 Derry St", "addressLocality": "Wolverhampton", "postalCode": "WV2 1EY", "addressCountry": "GB"},
          "sameAs": [FB, IG], "acceptsReservations": True,
          "openingHoursSpecification": [
              {"@type": "OpeningHoursSpecification", "dayOfWeek": ["Monday", "Tuesday", "Wednesday", "Thursday"], "opens": "16:00", "closes": "22:00"},
              {"@type": "OpeningHoursSpecification", "dayOfWeek": "Friday", "opens": "15:00", "closes": "22:30"},
              {"@type": "OpeningHoursSpecification", "dayOfWeek": "Saturday", "opens": "14:00", "closes": "22:30"},
              {"@type": "OpeningHoursSpecification", "dayOfWeek": "Sunday", "opens": "14:00", "closes": "22:00"}]}
    # only days with a confirmed closing time can be given to Google
    hm = lambda m: f'{m // 60:02d}:{m % 60:02d}'
    if X: ld["specialOpeningHoursSpecification"] = [{"@type": "OpeningHoursSpecification", "validFrom": k, "validThrough": k, "opens": hm(v['o']), "closes": hm(v['c'])} for *_, k, v in FESTIVE if 'c' in v]

    # ── header ──
    if X:
        bar_left = f'<a class="bar-status" href="#christmas">{ic("tree")}{ny("Book your Christmas table", "Book your New Year table")}</a>'
    else:
        bar_left = '<div class="bar-status"><i class="dot"></i><span data-status>Kitchen open 7 days a week</span></div>'
    nav_items = [('food', 'Food'), ('menu', 'Menu'), ('inside', "Inside The Builder's"), ('sport', 'Live Sport'), ('gallery', 'Gallery'), ('functions', 'Parties'), ('contact', 'Find Us')]
    if X: nav_items.insert(0, ('christmas', ny('Christmas', 'New Year')))
    nav = ''.join(f'<li><a href="#{k}">{v}</a></li>' for k, v in nav_items)
    drawer = ''.join(f'<a class="dl" href="#{k}">{v}<span>0{i + 1}</span></a>' for i, (k, v) in enumerate(nav_items))
    book_href = '#christmas' if X else '#contact'
    header = f'''
<header class="site-head">
  <div class="bar"><div class="wrap">{bar_left}
    <div class="bar-right"><a class="hide-m" href="{MAPS}" target="_blank" rel="noopener">{ic("pin")} 36 Derry St, WV2 1EY</a><a href="{TEL}">{ic("phone")} {PHONE}</a></div></div></div>
  {XP.garland(baubles=False) + XP.garland(cls='garland garland-m', width=800, swag=200, dip=40, seed=5, baubles=False) if X else ''}
  <nav class="nav" aria-label="Main"><div class="wrap">
    <a class="logo" href="#top" aria-label="The Builder's Arms, home"><img src="assets/logo_board.png" alt="The Builder's Arms" width="400" height="115"></a>
    <ul class="nav-links">{nav}<li><a class="btn btn-gold btn-sm" href="{book_href}">Book a Table</a></li></ul>
    <button class="burger" aria-label="Open menu" aria-expanded="false" aria-controls="drawer"><span></span></button>
  </div></nav>
</header>
<div class="drawer" id="drawer">{drawer}
  <div class="drawer-cta"><a class="btn btn-gold" href="{TEL}">{ic("phone")} Call</a><a class="btn btn-ghost" href="{MSG}" target="_blank" rel="noopener">{ic("msg")} Message</a></div>
</div>'''

    # ── hero ──
    if X:
        hero_copy = f'''<span class="eyebrow"><span class="eb-long">The Builder's Arms · </span>{ny("Christmas 2026", "New Year")}</span>
      <h1><span class="script" data-ny="Happy New Year">Merry Christmas</span><span class="h1-sub">Eat, Drink <em>&amp; Be Merry.</em></span></h1>
      <p class="lede">Sizzling grills, homemade curries and proper festive cheer in the heart of Wolverhampton. Tables of every size welcome, {ny("all December long", "right through the New Year")}.</p>
      <div class="hero-cta"><a class="btn btn-gold" href="#christmas"><span>Book a <span class="hm">{ny("Christmas", "New Year")} </span>Table</span> {ic("arrow")}</a><a class="btn btn-ghost" href="#festive-hours"><span>Festive <span class="hm">Opening </span>Hours</span></a></div>
      <div class="cd" id="countdown" role="timer" aria-live="off">
        <div class="cd-tiles"><div class="cd-t"><b data-u="d">·</b><small>Days</small></div><div class="cd-t"><b data-u="h">·</b><small>Hours</small></div><div class="cd-t"><b data-u="m">·</b><small>Mins</small></div><div class="cd-t"><b data-u="s">·</b><small>Secs</small></div></div>
        <span class="cd-l">until Christmas Day</span><span class="cd-msg"></span>
      </div>'''
    else:
        hero_copy = f'''<span class="eyebrow">Wolverhampton's Desi Pub &amp; Grill</span>
      <h1>Award-Worthy Food. <em>Great Drinks.</em> Unforgettable Atmosphere.</h1>
      <p class="lede">Authentic Punjabi and Indian flavours, sizzling grills and a proper pub atmosphere, in the heart of Wolverhampton.</p>
      <div class="hero-cta"><a class="btn btn-gold" href="#contact">Book a Table {ic("arrow")}</a><a class="btn btn-ghost" href="#menu">Explore the Menu</a></div>'''
    hero = f'''
<section class="hero" id="top">
  <div class="hero-media" aria-hidden="true">
    <div class="hero-slide on" data-bg="assets/hero1.webp" style="background-image:url(assets/hero1.webp)"></div>
    <div class="hero-slide" data-bg="assets/hero2.webp"></div>
    <div class="hero-slide" data-bg="assets/hero3.webp"></div>
  </div>
  {XP.bokeh() + XP.hanging_baubles() + XP.hanging_baubles(mobile=True) if X else ''}<div class="wrap hero-body">{hero_copy}</div>
  <div class="hero-facts"><div class="wrap" style="position:relative">
    <div class="hero-dots" aria-hidden="true"><i class="on"></i><i></i><i></i></div>
    <a class="fact" href="#contact">{ic("clock")}<span><small data-oplabel>Open today</small><b data-today>See opening hours</b></span></a>
    <a class="fact" href="{TEL}">{ic("phone")}<span><small>Book a table</small><b>{PHONE}</b></span></a>
    <a class="fact" href="{MAPS}" target="_blank" rel="noopener">{ic("pin")}<span><small>Find us</small><b>36 Derry St, <span class="hm">Wolverhampton </span>WV2 1EY</b></span></a>
  </div></div>
</section>'''

    mq_words = ([ny('Merry Christmas', 'Happy New Year'), 'Sizzling Mixed Grills', 'Festive Get-Togethers', 'Homemade Curries', 'Large Groups Welcome', 'Cold Pints &amp; Warm Welcomes', 'Live Sport']
                if X else ['Sizzling Mixed Grills', 'Homemade Curries', 'Live Sport', 'Beer Garden', 'Private Parties', 'Indo Chinese', 'Cold Pints', 'Family Friendly'])
    mq = ''.join(f'<span>{w}</span>' for w in mq_words)
    marquee = f'<div class="marquee" aria-hidden="true"><div class="marquee-track">{mq}{mq}</div></div>'

    # ── christmas section ──
    festive = ''
    if X:
        rows = ''.join(f'<div class="fh" data-date="{k}"><b>{e(n)}</b><i class="ld"></i><span>{e(t)}</span><small>{e(dt)}</small>' + (f'<em>{e(note)}</em>' if note else '') + '</div>' for n, dt, t, note, k, _ in FESTIVE)
        festive = f'''
<section class="festive on-dark" id="christmas">
  <div class="wrap festive-grid">
    <div class="rv">
      <span class="eyebrow">{ny("Christmas 2026", "New Year")}</span>
      <span class="fest-script" aria-hidden="true" data-ny="The New Year Table">The Christmas Table</span>
      <h2 class="title" data-ny="See In <em>the New Year</em> at The Builder's.">Gather Round. <em>It's Christmas</em> at The Builder's.</h2>
      <p class="lede">Sizzling grills, homemade curries, a well-stocked bar and a proper festive atmosphere. Whether it's a table for two, the whole family or the entire team from work, we'd love to have you {ny('this December', 'over the New Year')}.</p>
      <div class="wreath">
        <div>{ic("users")}<b>Tables of every size</b><span>From a cosy table for two to one long table for everyone. Large bookings are welcome any day.</span></div>
        <div>{ic("briefcase")}<b>Work dos &amp; team meals</b><span>Bring the whole team. Tell us your numbers and we'll get the tables ready.</span></div>
        <div>{ic("gift")}<b>Family &amp; friends</b><span>Sharing platters, mixed grills and a kids menu, so there's something for everyone.</span></div>
        <div>{ic("menu")}<b>Our full menu, all season</b><span>No set menu. Order exactly what you love, right through Christmas and New Year.</span></div>
      </div>
      <div class="fn-cta"><a class="btn btn-gold" href="{TEL}">{ic("phone")} Call to Book · {PHONE}</a><a class="btn btn-ghost" href="{MSG}" target="_blank" rel="noopener">{ic("msg")} Message Us</a></div>
    </div>
    <div class="invite rv d1" id="festive-hours">
      {XP.invite_corners()}
      <div class="wax"><img src="assets/logo_b.png" alt="" width="48" height="48" loading="lazy"></div>
      <h3>Festive Hours</h3>
      <p class="sub">Christmas &amp; New Year 2026</p>
      {rows}
      <p class="foot-note">All other days: normal opening hours. Pub and kitchen open together, except Christmas Day.</p>
    </div>
  </div>
</section>'''

    # ── food ──
    NEW = [('Salt and Pepper Chicken', 'new_salt_pepper_chicken', 'indo', 'Crispy chicken tossed with peppers, onion and spring onion. A massive hit.'),
           ('Shahi Bhuna', 'new_shahi_bhuna', 'recs', 'Chicken, lamb and prawns, slow-cooked together in one rich curry.'),
           ('Maharaja Mushrooms', 'new_maharaja_mushrooms', 'vegstarters', 'Golden mushroom kofta in a rich, creamy cheese sauce.'),
           ('Cheesy Chilli Chips', 'new_cheesy_chilli_chips', 'rice', 'Chips in chilli sauce with melted cheese and spring onion.')]
    new_cards = ''.join(f'<button class="dish rv" data-open="{tab}"><img src="assets/{img}.webp" alt="{e(n)}" loading="lazy" width="900" height="675"><span class="dish-b"><b>{e(n)}</b><i>£{price_of(n)}</i><span>{e(d)}</span></span></button>' for n, img, tab, d in NEW)
    food = f'''
<section class="food" id="food">
  <div class="wrap">
    <div class="food-head">
      <div class="rv"><span class="eyebrow">From Our Kitchen</span><h2 class="title">Food That Speaks <em>For Itself</em></h2></div>
      <p class="lede rv d1">Every dish is cooked fresh to order by chefs with generations of Punjabi tradition behind them. Clay oven grills, slow-cooked curries and fiery Indo Chinese, done the way it should be done.</p>
    </div>
    <div class="food-grid">
      <button class="card c-a rv" data-lb="food" aria-label="View photo: Mixed Grill Platter"><img src="assets/platter_hero.jpg" alt="Mixed grill platter piled with fish pakora, lamb chops, chicken tikka and wings" loading="lazy" width="1200" height="900"><span class="price">from £{GRILLS[0][3][1]}</span>
        <div class="card-body"><span class="tag">House Favourite</span><h3>Mixed Grill Platter</h3><p>Chicken tikka, chicken wings, lamb seekh kebab, fish and lamb chops, sizzling from the clay oven. Full Platter £{GRILLS[0][2][1]}.</p></div></button>
      <div class="card c-b rv d1">{vid("signature_lamb")}<span class="price">£{price_of("Lamb Sharabi")}</span>
        <div class="card-body"><span class="tag">Chef's Signature</span><h3>Lamb Sharabi</h3><p>Lamb cooked with Indian spices and a touch of whiskey.</p></div></div>
      <button class="card c-c rv d1" data-lb="food" aria-label="View photo: Lamb Chops"><img src="assets/chops_close.jpg" alt="Tandoori lamb chops with lemon and coriander" loading="lazy" width="719" height="959"><span class="price">£{price_of("Lamb Chops (5 pieces)")}</span>
        <div class="card-body"><span class="tag">Must Try</span><h3>Lamb Chops</h3><p>Marinated and char-grilled in the tandoor.</p></div></button>
      <div class="card c-d rv">{vid("professional", extra='data-start="2.5"')}
        <div class="card-body"><span class="tag">Authentic</span><h3>Homemade Curries</h3><p>Balti, karahi, masala, butter and more. Slow-cooked and deeply spiced.</p></div></div>
      <button class="card c-e rv d1" data-lb="food" aria-label="View photo: Pakoras and Starters"><img src="assets/fish_pakora.jpg" alt="Golden fish pakora" loading="lazy" width="1200" height="900">
        <div class="card-body"><span class="tag">Crispy &amp; Spiced</span><h3>Pakoras &amp; Starters</h3><p>Fish, chicken, paneer and prawn. Golden and crisp.</p></div></button>
      <div class="card c-f rv d2">{vid("fire2")}<span class="price">£{price_of("Tandoori Paneer Tikka")}</span>
        <div class="card-body"><span class="tag">From the Tandoor</span><h3>Tandoori Paneer</h3><p>Paneer flame-cooked fresh in the clay oven.</p></div></div>
      <button class="card c-g rv" data-lb="food" aria-label="View photo: Indo Chinese"><img src="assets/noodles.jpg" alt="Indo Chinese noodles with peppers and onion" loading="lazy" width="1278" height="959"><span class="price">from £{min((i[1] for i in INDO), key=float)}</span>
        <div class="card-body"><span class="tag">Fusion Favourites</span><h3>Indo Chinese</h3><p>Bold, fiery and utterly addictive.</p></div></button>
      <button class="card c-h rv d1" data-lb="food" aria-label="View photo: Feasts for the table"><img src="assets/spread_flat.jpg" alt="A full table of grills, curries, noodles, naan and masala chips" loading="lazy" width="1200" height="900">
        <div class="card-body"><span class="tag">For the Whole Table</span><h3>Feasts Made for Sharing</h3><p>Grills, curries, naan and sides. Order big and pass it round.</p></div></button>
    </div>
    <div class="new-head rv"><span class="eyebrow">New On The Menu</span><h3>You Asked. <em>We Cooked.</em></h3></div>
    <div class="dishes">{new_cards}</div>
    <div class="chips rv"><span>Jump to</span>
      <button class="chip" data-open="grills">Sizzling Grills</button><button class="chip" data-open="starters">Starters</button><button class="chip" data-open="mains">Curries</button>
      <button class="chip" data-open="recs">Builder's Recommendations</button><button class="chip" data-open="veg">Vegetarian</button><button class="chip" data-open="indo">Indo Chinese</button>
      <button class="chip" data-open="biryani">Biryani &amp; Wraps</button><button class="chip" data-open="naan">Naan &amp; Sides</button>
    </div>
  </div>
</section>'''

    menu = f'''
<section class="menu" id="menu">
  <div class="wrap">
    <div class="head-center rv"><span class="eyebrow">The Full Menu</span><h2 class="title">Everything <em>We Serve</em></h2>
      <p class="lede">All meals are cooked fresh to order. {"Our full menu is served right through the festive season, except Christmas Day when we're drinks only." if X else "Search for a dish or pick a section."}</p></div>
    {menu_html()}
    <div class="fn-cta rv" style="justify-content:center;margin-top:2.5rem"><a class="btn btn-gold" href="{TEL}">{ic("phone")} <span>Call to Book or Order<span class="hm"> · {PHONE}</span></span></a><a class="btn btn-line" href="{MSG}" target="_blank" rel="noopener">{ic("msg")} Message Us</a></div>
  </div>
</section>'''

    inside = f'''
<section class="inside on-dark" id="inside">
  <div class="wrap inside-grid">
    <div class="collage rv">
      <figure>{vid("bar_area")}</figure>
      <figure><img src="assets/bar_pic.jpg" alt="The well-stocked bar at The Builder's Arms" loading="lazy" width="1280" height="960"></figure>
      <figure>{vid("matchnight")}</figure>
    </div>
    <div class="rv d1">
      <span class="eyebrow">Inside The Builder's</span>
      <h2 class="title">More Than Just <em>Great Food</em></h2>
      <p class="lede">Great atmosphere, great drinks and great company. From a well-stocked bar and ice-cold pints to packed football nights, family dinners and private parties, The Builder's Arms is where Wolverhampton comes together.</p>
      <div class="feats">
        <div class="feat">{ic("ball")}<b>Football Nights</b><span>Packed atmosphere, big screens, incredible energy.</span></div>
        <div class="feat">{ic("glove")}<b>Boxing Events</b><span>Big fight nights with full food and drinks service.</span></div>
        <div class="feat">{ic("users")}<b>Family Dining</b><span>Welcoming for all ages, every day of the week.</span></div>
        <div class="feat">{ic("glass")}<b>Well-Stocked Bar</b><span>Draught beers, premium spirits and plenty more.</span></div>
      </div>
    </div>
  </div>
</section>'''

    sport = f'''
<section class="sport on-dark" id="sport">
  <div class="wrap">
    <div class="head-center rv"><span class="eyebrow">Live Sport</span><h2 class="title">The Best Seat <em>in Wolverhampton</em></h2>
      <p class="lede">Multiple big screens, great sound, and food and drink served throughout. Every major fixture, every time.</p></div>
    <div class="stage rv">
      <div class="stage-main">{pvid(["matchnight","venue3","secondroom"])}
        <div class="stage-cap"><div><h3>Match Night at The Builder's</h3><p>Big screens · Big atmosphere · Every game</p></div><span class="live">Live sport</span></div></div>
      <div class="stage-side">{pvid(["busymatch","sports1"])}</div>
      <div class="stage-side">{pvid(["matchday_busy","sports2"])}</div>
    </div>
    <div class="sport-cards">
      <div class="scard rv">{ic("ball")}<b>Football</b><span>Premier League, Champions League and the big international tournaments, on multiple screens with a proper pub atmosphere.</span></div>
      <div class="scard rv d1">{ic("glove")}<b>Boxing</b><span>World title fights shown live. These nights fill up fast, so book your table in advance.</span></div>
      <div class="scard rv d2">{ic("trophy")}<b>Major Events</b><span>Rugby, cricket, darts, tennis and every major sporting occasion on the calendar.</span></div>
    </div>
    <div class="pills rv"><span>Multiple big screens</span><span>Great sound</span><span>Food served throughout</span><span>Full bar</span><span>Table bookings available</span></div>
  </div>
</section>'''

    def gimg(cat, src, alt, feat=False):
        return f'<button class="tile" data-cat="{cat}"{FEAT if feat else ""} data-lb="gal" aria-label="View photo: {alt}"><img src="assets/{src}" alt="{alt}" loading="lazy"><span class="zoom">{ic("plus")}</span></button>'
    def gvid(cat, name, feat=False, cls='', vcls=''):
        cls = 'tall' if tall(name) else ''
        return f'<div class="tile vid {cls}" data-cat="{cat}"{FEAT if feat else ""}>{vid(name, vcls)}</div>'
    tiles = ''.join([
        gvid('food', 'signature_lamb', True), gvid('sport', 'busymatch', True), gvid('events', 'hall_dressed', True), gvid('vibe', 'bar_area', True),
        gimg('food', 'platter_hero.jpg', 'Mixed grill platter'), gimg('food', 'sizzler_boat.jpg', 'Mixed grill sizzler'), gvid('food', 'grills_sizzle'), gvid('food', 'curries_new'),
        gvid('food', 'paneer_wok'), gvid('food', 'tandoori_paneer'), gvid('food', 'food_paneer'), gvid('food', 'professional'), gimg('food', 'spread_flat.jpg', 'A full table of grills and curries'),
        gvid('food', 'wokfire'), gvid('food', 'fire1'), gvid('food', 'fire2'), gimg('food', 'spread_new_vert.jpg', 'Feast for the table'),
        gvid('sport', 'matchday_busy'), gvid('sport', 'sports1'), gvid('sport', 'sports2'),
        gimg('events', 'hall_top_table.jpg', 'The function room dressed for a wedding with a flower-covered top table'),
        gimg('vibe', 'bar_pic.jpg', "The bar at The Builder's Arms"), gvid('vibe', 'venue3'), gvid('vibe', 'big_room'),
        gvid('garden', 'garden1'), gvid('garden', 'garden2'),
    ])
    fl = [('all', 'Highlights'), ('food', 'Food'), ('sport', 'Match Day'), ('events', 'Private Events'), ('vibe', 'The Vibe'), ('garden', 'Beer Garden')]
    gallery = f'''
<section class="gallery" id="gallery">
  <div class="wrap">
    <div class="gal-head">
      <div class="rv"><span class="eyebrow">Gallery</span><h2 class="title" style="margin-bottom:0">Real People. <em>Real Moments.</em></h2></div>
      <div class="filters rv d1" role="group" aria-label="Filter gallery">{''.join(f'<button class="filter" data-cat="{k}" aria-pressed="{"true" if k == "all" else "false"}">{v}</button>' for k, v in fl)}</div>
    </div>
    <div class="masonry">{tiles}</div>
  </div>
</section>'''

    fn_note = ('<p class="fn-note">Over Christmas our focus is on table bookings, so the restaurant stays open to everyone. Planning a private party? Give us a call and we\'ll talk through dates.</p>' if X else '')
    functions = f'''
<section class="functions" id="functions">
  <div class="wrap fn-grid">
    <div class="fn-media rv">{vid("hall_dressed")}</div>
    <div class="rv d1">
      <span class="eyebrow">Private Parties &amp; Large Bookings</span>
      <h2 class="title">Make Your Next Event <em>Unforgettable</em></h2>
      <p class="lede">Weddings, birthdays, receptions and get-togethers of every size. Whether you'd like a private party or simply one big table for the whole group, we take large bookings any day of the week, with food tailored to your celebration.</p>
      <div class="fn-types">
        <div class="fn-type"><b>Weddings &amp; Receptions</b><span>Beautiful setups and a dedicated space for your special day.</span></div>
        <div class="fn-type"><b>Birthdays &amp; Family</b><span>Anniversaries, graduations, reunions. We host them all.</span></div>
        <div class="fn-type"><b>Work &amp; Team Events</b><span>Team meals and celebrations with food for everyone.</span></div>
        <div class="fn-type"><b>Large Table Bookings</b><span>Big group? We'll seat you together, any day of the week.</span></div>
      </div>
      <div class="fn-cta"><a class="btn btn-gold" href="{TEL}">{ic("phone")} Call to Discuss Your Event</a><a class="btn btn-line" href="{MSG}" target="_blank" rel="noopener">{ic("msg")} Message Us</a></div>
      {fn_note}
    </div>
  </div>
</section>'''

    hours = ''.join(f'<div data-dow="{d}"><span>{n}</span><span>{t}</span></div>' for d, n, t in HOURS_ROWS)
    festive_link = (f'<a class="info-card" href="#festive-hours">{ic("tree")}<span><small>Christmas &amp; New Year</small><b>See festive opening hours</b></span></a>' if X else '')
    contact = f'''
<section class="contact on-dark" id="contact">
  <div class="wrap">
    <div class="rv"><span class="eyebrow">Find Us</span><h2 class="title">We'd Love to <em>See You</em></h2>
      <p class="lede">Call or message us to book a table. Walk-ins are always welcome.</p></div>
    <div class="contact-grid">
      <div class="info rv">
        <a class="info-card" href="{TEL}">{ic("phone")}<span><small>Phone</small><b>{PHONE}</b></span></a>
        <a class="info-card" href="{MAPS}" target="_blank" rel="noopener">{ic("pin")}<span><small>Address</small><b>36 Derry St, Wolverhampton WV2 1EY</b></span></a>
        <div class="info-card">{ic("clock")}<div style="flex:1"><small>Opening Hours</small><div class="hours">{hours}</div><p class="hours-n" data-hoursnote hidden>Includes our festive hours for the coming week.</p></div></div>
        {festive_link}
        <a class="info-card" href="{REVIEW}" target="_blank" rel="noopener">{ic("star")}<span><small>Been in lately?</small><b>Leave us a Google review</b></span></a>
        <div class="contact-cta">
          <a class="btn btn-gold" href="{TEL}">{ic("phone")} Call Now</a>
          <a class="btn btn-ghost" href="{MAPS}" target="_blank" rel="noopener">{ic("pin")} Get Directions</a>
          <a class="soc" href="{FB}" target="_blank" rel="noopener" aria-label="Facebook">{ic("fb")}</a>
          <a class="soc" href="{IG}" target="_blank" rel="noopener" aria-label="Instagram">{ic("ig")}</a>
          <a class="soc" href="{MSG}" target="_blank" rel="noopener" aria-label="Facebook Messenger">{ic("msg")}</a>
        </div>
      </div>
      <div class="map rv d1"><iframe data-src="https://maps.google.com/maps?q=36+Derry+St+Wolverhampton+WV2+1EY&output=embed" loading="lazy" allowfullscreen referrerpolicy="no-referrer-when-downgrade" title="Map showing The Builder's Arms, 36 Derry St, Wolverhampton"></iframe></div>
    </div>
  </div>
</section>'''

    strip = (f'<div class="finale">{XP.garland(seed=11)}{XP.garland(cls="garland garland-m", width=800, swag=200, dip=40, seed=13)}<div class="wrap"><p class="finale-script" data-ny="Happy New Year">Merry Christmas</p><p class="finale-sub" data-ny="Wishing you a great year ahead">&amp; a Happy New Year</p><div class="flourish"></div><p class="finale-from">From all of us at The Builder\'s Arms. Thank you for your custom this year.</p></div></div>' if X else
             '<div class="season-strip"><h3>Good food. Cold pints. Proper company.</h3><p>See you at The Builder\'s</p></div>')
    foot_links = ''.join(f'<li><a href="#{k}">{v}</a></li>' for k, v in nav_items)
    footer = f'''
{strip}
<footer>
  <div class="wrap">
    <div class="foot">
      <div><img src="assets/logo_board.png" alt="The Builder's Arms" loading="lazy" width="400" height="115"><p>Wolverhampton's Desi pub and grill. Authentic Punjabi and Indian food, live sport, a beer garden and private parties.</p></div>
      <div><h4>Explore</h4><ul>{foot_links}</ul></div>
      <div><h4>Visit</h4><ul><li><a href="{MAPS}" target="_blank" rel="noopener">36 Derry St<br>Wolverhampton WV2 1EY</a></li><li><a href="{TEL}">{PHONE}</a></li></ul></div>
      <div><h4>Follow</h4><ul><li><a href="{FB}" target="_blank" rel="noopener">Facebook</a></li><li><a href="{IG}" target="_blank" rel="noopener">Instagram</a></li><li><a href="{MSG}" target="_blank" rel="noopener">Messenger</a></li><li><a href="{REVIEW}" target="_blank" rel="noopener">Google reviews</a></li></ul></div>
    </div>
    <div class="foot-bottom"><span>© <span id="yr">2026</span> The Builder's Arms, Wolverhampton. All rights reserved.</span>{'<button class="snow-toggle" id="snowToggle" type="button">❄ Snow: on</button>' if X else '<span>Punjabi &amp; Indian Cuisine · Live Sport · Beer Garden</span>'}</div>
  </div>
</footer>
<div class="fab"><a class="msg" href="{MSG}" target="_blank" rel="noopener" aria-label="Message us on Facebook Messenger">{ic("msg")}</a><a class="call" href="{TEL}" aria-label="Call us">{ic("phone")}</a></div>
<div class="mbar"><a class="primary" href="{TEL}">{ic("phone")} Call to Book</a><a href="{MSG}" target="_blank" rel="noopener">{ic("msg")} Message</a><a href="{MAPS}" target="_blank" rel="noopener">{ic("pin")} Directions</a></div>
<div class="lb" id="lb" role="dialog" aria-modal="true" aria-label="Photo viewer"><button class="x" aria-label="Close">×</button><button class="p" aria-label="Previous photo">‹</button><img id="lbImg" src="" alt=""><button class="n" aria-label="Next photo">›</button></div>'''

    css = rd('styles.css') + (XP.apply_css(rd('xmas.css')) if X else '')
    special = {k: v for *_, k, v in FESTIVE}  # both builds, so the everyday site is right on festive dates too
    js = rd('app.js').replace('/*HOURS*/{}', json.dumps(HOURS_JS)).replace('/*SPECIAL*/{}', json.dumps(special))
    if X: js += '\n' + rd('xmas.js')
    XHEAD = ('''
<link rel="preload" as="font" type="font/woff2" href="assets/fonts/pinyon-script-latin-400-normal.woff2" crossorigin>
<link rel="preload" as="font" type="font/woff2" href="assets/fonts/cinzel-latin-500-normal.woff2" crossorigin>
<script>try{if(!sessionStorage.getItem('ba-intro')&&!matchMedia('(prefers-reduced-motion: reduce)').matches)document.documentElement.classList.add('show-intro')}catch(e){}</script>''')
    return f'''<!DOCTYPE html>
<html lang="en-GB" class="no-js">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{e(title)}</title>
<meta name="description" content="{H.escape(desc)}">
<link rel="canonical" href="https://www.thebuildersarms.com/">
<meta name="theme-color" content="{'#6f0d1b' if X else '#060f24'}">
<meta property="og:type" content="restaurant">
<meta property="og:title" content="{H.escape(title)}">
<meta property="og:description" content="{H.escape(desc)}">
<meta property="og:url" content="https://www.thebuildersarms.com/">
<meta property="og:image" content="https://www.thebuildersarms.com/assets/og.jpg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="900">
<meta property="og:image:alt" content="Mixed grill platter at The Builder's Arms">
<meta property="og:site_name" content="The Builder's Arms">
<meta property="og:locale" content="en_GB">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="assets/favicon.ico" sizes="any">
<link rel="icon" type="image/png" sizes="32x32" href="assets/favicon-32.png">
<link rel="apple-touch-icon" sizes="180x180" href="assets/apple-touch-icon.png">
<link rel="preload" as="font" type="font/woff2" href="assets/fonts/fraunces-latin-wght-normal.woff2" crossorigin>
<link rel="preload" as="font" type="font/woff2" href="assets/fonts/inter-latin-wght-normal.woff2" crossorigin>
<link rel="preload" as="image" href="assets/hero1.webp" type="image/webp" fetchpriority="high">
<script>document.documentElement.classList.remove('no-js')</script>{XHEAD if X else ''}
<script type="application/ld+json">{json.dumps(ld)}</script>
<style>
{css}
</style>
</head>
<body class="{'xmas' if X else 'everyday'}">
{sprite(X)}
{XP.intro() + '<canvas id="snow" aria-hidden="true"></canvas>' if X else ''}
<a class="sr skip" href="#food">Skip to content</a>
{header}
<main>
{hero}
{marquee}
{festive}
{food}
{menu}
{inside}
{sport}
{gallery}
{functions}
{contact}
</main>
{footer}
<script>
{js}
</script>
</body>
</html>
'''

if __name__ == '__main__':
    for theme in ('everyday', 'christmas'):
        out = os.path.join(ROOT, 'dist', theme)
        os.makedirs(out, exist_ok=True)
        open(os.path.join(out, 'index.html'), 'w', encoding='utf-8').write(build(theme))
        dst = os.path.join(out, 'assets')
        if not os.path.islink(dst) and not os.path.exists(dst):
            try: os.symlink(os.path.join(ROOT, 'assets'), dst, target_is_directory=True)
            except (OSError, NotImplementedError): shutil.copytree(os.path.join(ROOT, 'assets'), dst)  # Windows without symlink rights
        elif not os.path.islink(dst):
            shutil.copytree(os.path.join(ROOT, 'assets'), dst, dirs_exist_ok=True)  # keep a copied folder up to date
        for f in ('netlify.toml', 'robots.txt', 'sitemap.xml'):
            if os.path.exists(os.path.join(ROOT, f)): shutil.copy(os.path.join(ROOT, f), out)
        print(theme, os.path.getsize(os.path.join(out, 'index.html')) // 1024, 'KB', '| menu items:', count_menu())
        if '--zip' in sys.argv:
            # ready to drop on Netlify: real files only, and only the photos and videos the page actually uses
            page = open(os.path.join(out, 'index.html'), encoding='utf-8').read()
            used = sorted(set(re.findall(r'assets/[\w./-]+\.\w+', page)))
            missing = [a for a in used if not os.path.exists(os.path.join(ROOT, a))]
            if missing: sys.exit(f'missing assets: {missing}')
            rel = os.path.join(ROOT, 'release'); os.makedirs(rel, exist_ok=True)
            name = f'builders-arms-{theme}'
            with zipfile.ZipFile(os.path.join(rel, name + '.zip'), 'w', zipfile.ZIP_DEFLATED) as z:
                for f in ('index.html', 'netlify.toml', 'robots.txt', 'sitemap.xml'): z.write(os.path.join(out, f), f'{name}/{f}')
                for a in used: z.write(os.path.join(ROOT, a), f'{name}/{a}')
            print('  release zip:', len(used), 'assets,', os.path.getsize(os.path.join(rel, name + '.zip')) // 1048576, 'MB')
