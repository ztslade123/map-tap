import json,sys,collections
places=json.load(open(sys.argv[1]))
coords=json.load(open(sys.argv[2])) if len(sys.argv)>3 else {}
E={'Restaurants':'🍴','Bars':'🍺','Coffee':'☕','Cocktail Bars':'🍸','Default list':'📍','Pizza':'🍕','Bakeries':'🥐','Wine bar':'🍷','Ramen':'🍜','Sandos':'🥪','Dive Bars':'🎯','Mexican':'🌮','Diners':'🥞','Shops':'🛍️','Dancing':'🪩','Italian':'🍝','Chinese':'🥡','Thrift_Vintage':'👕','Pool Tables':'🎱','Burgers':'🍔','Book stores':'📚','Bagels':'🥯','Listening Bars':'🎧','Cozy szn':'🧣','Movies':'🎥','Jazz':'🎷','Outdoor Drinks':'⛱️','Sushi':'🍣','Sushi(1)':'🍣','Dessert':'🍰','Record stores':'💿','Breakfast burrito':'🌯','Takeout':'🥡','Museums':'🖼️','Darts':'🎯','Grocery':'🛒','Dispensary':'🌿','Wings':'🍗','Indian':'🍛','Theater':'🎭','Want to go':'⭐'}
NAME={'Default list':'Saved','Thrift_Vintage':'Thrift & vintage','Sushi(1)':'Sushi'}
size=collections.Counter(l for p in places for l in p['lists'])
generic={'Default list','Want to go','Restaurants','Bars'}
out=[]
for i,p in enumerate(places):
    lists=sorted({NAME.get(l,l) for l in p['lists']})
    raw=sorted(p['lists'],key=lambda l:(l in generic,size[l]))[0]
    c=coords.get(p['url'],{})
    out.append({'id':i,'name':p['name'],'cat':NAME.get(raw,raw),'lists':lists,'url':p['url'],
                'lat':c.get('lat'),'lng':c.get('lng'),'address':c.get('address','')})
cats={}
for l,n in size.most_common():
    k=NAME.get(l,l); cats.setdefault(k,{'emoji':E.get(l,'📍'),'count':0}); cats[k]['count']+=n
json.dump({'cats':cats,'places':out},open(sys.argv[-1],'w'),ensure_ascii=False,separators=(',',':'))
print(len(out),sum(1 for x in out if x['lat']),'located')
