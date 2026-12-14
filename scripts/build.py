"""Build data/places.json from parsed Takeout lists + looked-up coordinates.

Usage: python3 scripts/build.py work/places.json work/coords.json data/places.json
Keeps each place's first-seen date in data/added.json so "New" works across updates.
A place's Google Maps note becomes its "take". Any list whose name contains
"pick" (e.g. "Zach's picks") marks its places as top picks.
"""
import json, sys, re, os, datetime, collections

places = json.load(open(sys.argv[1]))
coords = json.load(open(sys.argv[2]))
out_path = sys.argv[3]
added_path = os.path.join(os.path.dirname(out_path), 'added.json')
added = json.load(open(added_path)) if os.path.exists(added_path) else {}
today = datetime.date.today().isoformat()

EMOJI = {'Restaurants':'🍴','Bars':'🍺','Coffee':'☕','Cocktail Bars':'🍸','Default list':'📍','Pizza':'🍕','Bakeries':'🥐','Wine bar':'🍷','Ramen':'🍜','Sandos':'🥪','Dive Bars':'🎯','Mexican':'🌮','Diners':'🥞','Shops':'🛍️','Dancing':'🪩','Italian':'🍝','Chinese':'🥟','Thrift_Vintage':'👕','Pool Tables':'🎱','Burgers':'🍔','Book stores':'📚','Bagels':'🥯','Listening Bars':'🎧','Cozy szn':'🧣','Movies':'🎬','Jazz':'🎷','Outdoor Drinks':'⛱️','Sushi':'🍣','Sushi(1)':'🍣','Dessert':'🍰','Record stores':'💿','Breakfast burrito':'🌯','Takeout':'🥡','Museums':'🖼️','Darts':'🎯','Grocery':'🛒','Dispensary':'🌿','Wings':'🍗','Indian':'🍛','Theater':'🎭','Want to go':'⭐'}
NAME = {'Default list':'Saved','Thrift_Vintage':'Thrift & vintage','Sushi(1)':'Sushi','Want to go':'Want to go'}
GROUP = {
 'Eat':['Restaurants','Pizza','Ramen','Sandos','Mexican','Diners','Italian','Chinese','Burgers','Bagels','Sushi','Breakfast burrito','Takeout','Wings','Indian'],
 'Drink':['Bars','Cocktail Bars','Wine bar','Dive Bars','Listening Bars','Outdoor Drinks','Pool Tables','Darts'],
 'Coffee & sweets':['Coffee','Bakeries','Dessert'],
 'Do':['Dancing','Jazz','Movies','Museums','Theater','Cozy szn'],
 'Shop':['Shops','Thrift & vintage','Book stores','Record stores','Grocery','Dispensary'],
 'More':['Saved','Want to go'],
}
HOOD = {'10002':'Lower East Side','10003':'East Village','10009':'East Village','10014':'West Village','10012':'SoHo & Nolita',
 '10011':'Chelsea','10001':'Chelsea','10013':'Tribeca & Chinatown','10007':'Tribeca','10010':'Flatiron & Gramercy','10016':'Murray Hill',
 '10019':'Midtown West','10036':'Midtown West','10018':'Midtown','10022':'Midtown East','10017':'Midtown East',
 '10021':'Upper East Side','10028':'Upper East Side','10075':'Upper East Side','10128':'Upper East Side',
 '10023':'Upper West Side','10024':'Upper West Side','10025':'Upper West Side','10004':'Financial District','10006':'Financial District','10038':'Financial District',
 '11211':'Williamsburg','11249':'Williamsburg','11206':'East Williamsburg','11222':'Greenpoint','11237':'Bushwick','11221':'Bushwick & Bed-Stuy',
 '11216':'Bed-Stuy','11238':'Prospect Heights','11205':'Clinton Hill & Fort Greene','11201':'Brooklyn Heights & DUMBO','11217':'Park Slope & Boerum Hill',
 '11215':'Park Slope','11231':'Carroll Gardens','11225':'Crown Heights','11213':'Crown Heights','11385':'Ridgewood','11372':'Jackson Heights',
 '11101':'Long Island City','11109':'Long Island City','11102':'Astoria','11103':'Astoria','11106':'Astoria'}

def city(lat, lng):
    if lat is None: return 'Unplaced'
    if 40.4 < lat < 41.2 and -74.4 < lng < -73.3: return 'New York'
    if 38.7 < lat < 39.1 and -77.2 < lng < -76.9: return 'Washington, DC'
    if 39.8 < lat < 40.15 and -75.3 < lng < -75.0: return 'Philadelphia'
    return 'Elsewhere'

def hood(addr):
    m = re.search(r', ([^,]+), [A-Z]{2} (\d{5})', addr or '')
    if not m: return ''
    loc, z = m.groups()
    return HOOD.get(z) or ('' if loc == 'New York' else loc)

size = collections.Counter(l for p in places for l in p['lists'])
generic = {'Default list','Want to go','Restaurants','Bars'}
out = []
for p in places:
    lists = sorted({NAME.get(l, l) for l in p['lists']})
    raw = sorted(p['lists'], key=lambda l: (l in generic, size[l]))[0]
    c = coords.get(p['url'], {})
    added.setdefault(p['url'], today)
    out.append({'id': len(out), 'name': p['name'], 'cat': NAME.get(raw, raw), 'lists': lists, 'url': p['url'],
                'lat': c.get('lat'), 'lng': c.get('lng'), 'address': c.get('address', ''),
                'hood': hood(c.get('address')), 'city': city(c.get('lat'), c.get('lng')),
                'take': ' '.join(p.get('notes', [])).strip(), 'top': any('pick' in l.lower() for l in p['lists']),
                'added': added[p['url']]})
cats = {}
for l, n in size.most_common():
    k = NAME.get(l, l)
    cats.setdefault(k, {'emoji': EMOJI.get(l, '📍'), 'count': 0})
    cats[k]['count'] += n
groups = {g: [c for c in v if c in cats] for g, v in GROUP.items()}
grouped = {c for v in groups.values() for c in v}
groups['More'] += [c for c in cats if c not in grouped]
json.dump({'cats': cats, 'groups': groups, 'places': out}, open(out_path, 'w'), ensure_ascii=False, separators=(',', ':'))
json.dump(added, open(added_path, 'w'), indent=0)
print(len(out), 'places,', sum(1 for x in out if x['lat'] is not None), 'located,', collections.Counter(x['city'] for x in out))
