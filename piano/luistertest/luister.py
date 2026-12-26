"""Luistertest voor de Oefenpiano: neemt de app op met haar eigen klank en meet per maat.
python3 luister.py lied noten.js [vorige-noten.js] [vanMaat-totMaat]
Grenzen: geijkt op liedjes en versies waar Nikolaas iets over zei, zie LEES-MIJ.txt. Dit is een hulpmiddel, geen oordeel over mooi."""
import sys,os,json,re,wave,subprocess,tempfile,numpy as np
from collections import Counter
nt='do do# re re# mi fa fa# sol sol# la la# si'.split()
def laad(f):return json.loads(re.sub(r'^export default ','',open(f).read()).strip().rstrip(';'))
def ruw(fr,am):  # Sethares: zwevingen tussen alle deeltonen die je op dat moment hoort
    o=np.argsort(fr);fr,am=fr[o],am[o];d=fr[None]-fr[:,None];s=.24/(.0207*np.minimum(fr[None],fr[:,None])+18.96)
    x=s*d;w=np.minimum(am[None],am[:,None]);return np.triu(w*(np.exp(-3.51*x)-np.exp(-5.75*x)),1).sum()/am.sum()
def meet(wav,noten,lied):
    d=laad(noten)[lied];lv=d['lv'].get('3') or d['lv']['2'];b=d.get('bar') or 4;bs=d.get('bs') or list(range(0,int(d['len']),b))
    bs=bs+[d['len']];w=wave.open(wav);sr=w.getframerate();x=np.frombuffer(w.readframes(w.getnframes()),np.int16)/32768.;sb=60/d['bpm']
    NF=8192;win=np.hanning(NF);hz=np.arange(NF//2+1)*sr/NF;out=[];cache=[]
    sus=[]  # pedaal zoals in de app
    for t,du,p,h,*_ in lv:
        k=np.searchsorted(bs,t+1e-4,'right')-1;sus.append((t,max(t+du,bs[k+1]+.06),p,h,.62 if h else .44))
    for k in range(len(bs)-1):
        a,z=bs[k]*sb,bs[k+1]*sb;seg=x[int(a*sr):int(z*sr)]
        if len(seg)<2000:continue
        R=[];C=[]
        for s in np.arange(a+.03,max(a+.04,z-NF/sr*.6),.19):
            f=x[int(s*sr):int(s*sr)+NF]
            if len(f)<NF:break
            S=np.abs(np.fft.rfft(f*win));m=(S[1:-1]>S[:-2])&(S[1:-1]>=S[2:])&(hz[1:-1]>60)&(hz[1:-1]<5000);i=np.where(m)[0]+1
            if not len(i):continue
            i=i[S[i]>S.max()*.02];i=i[np.argsort(-S[i])][:28];R.append(ruw(hz[i],S[i]));C.append((hz*S).sum()/S.sum())
        N=[n for n in sus if n[0]>=bs[k]-1e-4 and n[0]<bs[k+1]-1e-4];rh=[n for n in N if n[3]]
        # botsing: halve toon of kleine none die samen blijft klinken, gewogen naar hoe luid beide nog zijn
        bo=[]
        for n in N:
            for m in sus:
                if m is n or m[0]>n[0] or m[1]<=n[0]+.1 or m[2]==n[2]:continue
                iv=abs(m[2]-n[2])
                if iv in(1,13):
                    q=np.exp(-(n[0]-m[0])*sb/1.6)*min(1,(min(m[1],n[1])-n[0])*sb/.6)*(1 if iv==1 else .5)
                    if m[0]==n[0]:q*=.5
                    bo.append((q,m[2],n[2]))
        # heen en weer: a b a b in de rechterhand, sneller dan 0,45 s per stap
        g={}
        for n in rh:g.setdefault(round(n[0],2),[]).append(n[2])
        T=sorted(g);top=[max(g[t]) for t in T];hw=sum(1 for i in range(len(T)-3) if top[i]==top[i+2]!=top[i+1]==top[i+3] and (T[i+3]-T[i])*sb<1.35)
        out.append(dict(maat=k+1,t=bs[k],ruw=float(np.mean(R)) if R else 0,rmax=float(np.max(R)) if R else 0,helder=float(np.mean(C)) if C else 0,db=20*np.log10(np.sqrt((seg**2).mean())+1e-5),
            bots=sum(q for q,*_ in bo),bw=max(bo)[1:] if bo else None,heen=hw,n=len(T),dicht=len(set(round(n[0],2) for n in N))/((z-a)),grepen=[tuple(sorted({p%12 for p in g[t]})) for t in T if len(g[t])>1],
            fig=tuple(sorted((round(n[0]-bs[k],2),n[2]) for n in N)),rf=tuple(sorted((round(n[0]-bs[k],2),n[2]) for n in rh))))
    return out

HIER=os.path.dirname(os.path.abspath(__file__))
def neem_op(lied,noten):
    f=tempfile.mktemp(suffix='.wav');subprocess.run(['node',HIER+'/opneem.js',f,lied,os.path.abspath(noten)],check=True,stdout=subprocess.DEVNULL,timeout=110);return f
def vreemd(noten,lied):
    """tonen die in hun omgeving zeldzaam zijn en vlak bij een halve-toon-buur klinken"""
    d=laad(noten)[lied];lv=sorted(d['lv'].get('3') or d['lv']['2']);sb=60/d['bpm'];T=np.array([n[0] for n in lv]);r=[]
    for n in lv:
        h=np.zeros(12)
        for j in np.where(np.abs(T-n[0])*sb<10)[0]:h[lv[j][2]%12]+=min(lv[j][1],2)
        if h[n[2]%12]<.04*h.sum() and sum((m[2]-n[2])%12 in(1,11) and -1.2<(m[0]-n[0])*sb<.8 for m in lv)>=2:r.append((n[0],n[2]))
    return r
def reeks(m):  # 3,4,5,9 -> 3-5, 9
    m=sorted(set(m));o=[]
    for x in m:
        if o and x==o[-1][1]+1:o[-1][1]=x
        else:o.append([x,x])
    return ', '.join(f'{a}-{b}' if a<b else str(a) for a,b in o)
def verslag(lied,noten,van=1,tot=10**6,w=None):
    w=w or neem_op(lied,noten);L=meet(w,noten,lied);laatste=L[-1]['maat'];L=[m for m in L if van<=m['maat']<=tot];A=[]
    h=[m['maat'] for m in L if m['heen']];hs=sum(m['heen'] for m in L)/len(L)
    if hs>.5:A.append(f"SIRENE: rechts gaat snel heen en weer ({hs:.1f}x per maat) in maat {reeks(h)}")
    g=Counter(tuple(q) for m in L for q in m['grepen']);n=sum(g.values())
    if n>20:
        k,c=g.most_common(1)[0]
        if c/n>.4:A.append(f"TE VAAK DEZELFDE GREEP: {'-'.join(nt[p] for p in k)} is {100*c/n:.0f}% van alle grepen")
    db=[m['db'] for m in L];sp=[(L[i+1]['maat'],db[i+1]-db[i]) for i in range(len(L)-1) if L[i+1]['maat']<laatste and abs(db[i+1]-db[i])>6]
    if sp:A.append('PLOTSE SPRONG in luidheid bij maat '+', '.join(f'{m} ({d:+.0f} dB)' for m,d in sp))
    b=sorted((m for m in L if m['bw']),key=lambda m:-m['bots'])[:5]
    H=['schuurt het meest: '+', '.join(f"maat {m['maat']} ({nt[m['bw'][0]%12]} tegen {nt[m['bw'][1]%12]})" for m in b)] if b else []
    return A,H,L
def nieuw(lied,a,b,La,Lb):
    """wat is er anders tegenover de goedgekeurde versie a"""
    o=[];ma={m['maat']:m for m in La};bars=[m for m in Lb if m['maat'] in ma]
    o.append('andere noten in maat '+(reeks([m['maat'] for m in bars if m['fig']!=ma[m['maat']]['fig']]) or 'geen'))
    van,tot=Lb[0]['t'],Lb[-1]['t']+8;V=[Counter(nt[p%12] for t,p in vreemd(f,lied) if van<=t<tot) for f in(a,b)]
    for k,c in V[1].items():
        if c>V[0][k]+2:o.append(f"LET OP, vreemde toon {k}: nu {c}x, vroeger {V[0][k]}x. Eerst zacht of apart laten beoordelen")
    return o
if __name__=='__main__':
    a=sys.argv[1:];van,tot=1,10**6
    if re.fullmatch(r'\d+-\d+',a[-1]):van,tot=map(int,a.pop().split('-'))
    A,H,L=verslag(a[0],a[1],van,tot);print('\n'.join(A) or 'geen alarm');print('\n'.join(H))
    if len(a)>2:_,_,M=verslag(a[0],a[2],van,tot);print('\n'.join(nieuw(a[0],a[2],a[1],M,L)))
