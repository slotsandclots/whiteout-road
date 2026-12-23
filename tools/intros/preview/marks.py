import re
def lines(I,out):
    """(shot,id) -> start, end, from the printed subtitles, which come in the order they are spoken"""
    subs=[(float(a),float(b)) for a,b in re.findall(r"#sub ([\d.]+)-([\d.]+)",out)]; r={}; n=0
    for s in I['shots']:
        for e in s.get('talk',[])+s.get('then',[]):
            if 'id' in e: r[s['id'],e['id']]=subs[n]
            n+=1
    assert n==len(subs),(n,len(subs)); return r
