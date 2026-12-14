import csv,glob,os,json,sys,io
D=sys.argv[1]
out={}
for f in sorted(glob.glob(D+'/*.csv')):
    lines=open(f,encoding='utf-8').read().splitlines()
    i=next(i for i,l in enumerate(lines) if l.startswith('Title,Note,URL'))
    desc=' '.join(lines[:i]).strip()
    lst=os.path.basename(f)[:-4]
    for r in csv.DictReader(io.StringIO('\n'.join(lines[i:]))):
        if not r['URL']: continue
        p=out.setdefault(r['URL'],{'name':r['Title'],'url':r['URL'],'lists':[],'notes':[]})
        p['lists'].append(lst)
        for k in('Note','Comment'):
            if r.get(k): p['notes'].append(r[k])
    if desc: print('desc',lst,desc,file=sys.stderr)
json.dump(list(out.values()),open(sys.argv[2],'w'),ensure_ascii=False,indent=0)
print(len(out),'unique places',file=sys.stderr)
