import re,json,sys,glob
from playwright.sync_api import sync_playwright
R='/home/claude/curso-compensaciones/'; U='file://'+R+'index.html'
A0=int(sys.argv[1]) if len(sys.argv)>1 else 1
mods=sorted(glob.glob(R+'src/modulo-*.js'),key=lambda f:int(re.search(r'-(\d+)',f.split('/')[-1]).group(1)))
src=''.join(open(f).read() for f in mods[:2]+[R+'src/teoria.js',R+'src/registro.js']+mods[2:])
with sync_playwright() as p:
    b=p.chromium.launch(); c=b.new_context(viewport={'width':1280,'height':860},reduced_motion='reduce'); c.route('**/fonts.g*',lambda r:r.abort()); g=c.new_page(); err=[]
    g.on('pageerror',lambda e:err.append(g.url.split('#')[-1]+': '+str(e)[:200]))
    g.goto(U); g.wait_for_selector('.hero')
    D=g.evaluate("""s=>{const [L,Z,Mo]=new Function(s+';return [LECCIONES,QUIZ,MODS]')();return {m:Mo.map(m=>({n:m.n,L:m.L,t:m.t,ent:(m.ent||[]).length,lab:(m.lab||[]).length})),z:Z,c:L.map(l=>({t:l.t,teo:(l.con||[]).map(x=>[x]).concat(l.teo||[]).map(x=>x.join(' ')).join(' ').replace(/<[^>]+>/g,'').split(/\\s+/).length,dia:!!l.dia,k:l.casos.map(k=>k.vars.map(p=>{try{const bar=k.bar?JSON.stringify(k.bar(p)):'';return{a:k.ans(p),pct:!!k.pct,u:k.u||'',st:k.st(p).map(x=>x.join(' ')).join(' | '),n:k.st(p).length,tr:k.trap(p).map(t=>t[0]),q:k.q(p)+k.fin(p)+JSON.stringify(k.d(p))+bar}}catch(e){return{e:String(e)}}}))}))}}""",src)
    bad=[];ok=0
    def rd(x): 
        import math; return math.floor(x+.5+1e-6)
    for mo in D['m']:
        if mo['n']<A0: continue
        for l in mo['L']:
            i=D['c'][l-1]
            if i['teo']<235 or not i['dia']: bad.append((l,'teoria corta',i['teo']))
            qs=[q for q in D['z'] if q['l']==l]
            if len(qs)<4: bad.append((l,'pocas preguntas',len(qs)))
            for q in qs:
                if len(q['o'])!=4 or not 0<=q['a']<4: bad.append((l,'pregunta',q['q'][:50]))
            if len(i['k'])!=3: bad.append((l,'casos',len(i['k'])))
            g.goto(U+f'#leccion-{l}'); g.wait_for_selector(f'#c{l}0')
            for k,vs in enumerate(i['k']):
                for v,d in enumerate(vs):
                    id=f'c{l}{k}'
                    if 'e' in d: bad.append((id,v,d['e'])); continue
                    a=d['a']; tol=.0151 if d['u']=='n' else .11 if d['pct'] else max(1.01,abs(a)*.002)
                    s=[f"{rd(a*10)/10:.1f}",f"{a:.2f}",f"{a:,.2f}",f"{a:.1f}",f"{a:,.1f}",f"{rd(a):,}",f"{a:g}",f"{rd(a)}"]
                    if a==0 and d['pct']: pass
                    elif not any(x in d['st'].replace('−','-') or x.replace('-','') in d['st'] for x in (s[:5] if d['pct'] else s)): bad.append((id,v,'no en pasos',s[:5],d['st'][-110:]))
                    if re.search('NaN|undefined|null|Infinity|\\[object',d['st']+d['q']): bad.append((id,v,'NaN',re.search('.{30}(NaN|undefined|null|Infinity|\\[object)',d['st']+d['q']).group(0)))
                    for t in d['tr']:
                        if t is None or abs(t-a)<=tol: bad.append((id,v,'trampa=resp',t,a))
                    g.fill(f'#i-{id}',f'{a:.2f}'); g.click(f'#{id} .resp button')
                    m=g.inner_text(f'#{id} .msg')
                    if 'Correcto' in m: ok+=1
                    else: bad.append((id,v,a,m))
                    g.click(f'#{id} [data-ver]'); g.query_selector(f'#{id} [data-todo]') and g.click(f'#{id} [data-todo]'); g.click(f'#{id} [data-otro]')
            for j,q in enumerate(qs): g.click(f'#quiz [data-op="{j}-{q["a"]}"]')
            if '100 de 100' not in g.inner_text('#quiz .saca'): bad.append((l,'quiz'))
            for r in g.query_selector_all('#fig input[type=range]'):
                for w in ('min','max'):
                    r.evaluate("(e,w)=>{e.value=e[w];e.dispatchEvent(new Event('input',{bubbles:true}))}",w)
                    t=g.inner_text('#fig')+g.evaluate("(document.querySelector('#fig svg')||{}).innerHTML||''")
                    if re.search('NaN|undefined|Infinity',t): bad.append((l,'fig',w,re.search('.{40}(NaN|undefined|Infinity)',t,re.S) and re.search('.{40}(NaN|undefined|Infinity)',t,re.S).group(0)))
            for n in range(len(g.query_selector_all('#fig button'))): g.query_selector_all('#fig button')[n].click()
            t=g.inner_text('#vista')
            if re.search('NaN|undefined|Infinity|\\[object|\\$\\{',t): bad.append((l,'texto raro',re.search('.{30}(NaN|undefined|Infinity|\\[object|\\$\\{).{20}',t) and re.search('.{30}(NaN|undefined|Infinity|\\[object|\\$\\{).{20}',t).group(0)))
            g.evaluate("k=>{document.querySelectorAll('#fig input').forEach(()=>0)}",0); g.goto(U+f'#modulo-{mo["n"]}'); g.goto(U+f'#leccion-{l}'); g.reload(); g.wait_for_selector('#fig'); g.evaluate('scrollTo(0,0)'); g.screenshot(path=f'/home/claude/web/L{l}.png',full_page=True)
        n=mo['n']
        if n>2:
            if mo['ent']<3 or mo['lab']<1: bad.append((n,'ent/lab',mo))
            g.goto(U+f'#cierre-{n}'); g.wait_for_selector('.ent'); [t.fill('respuesta de prueba larga') for t in g.query_selector_all('.ent textarea')]; g.click('[data-ejem]')
            if not g.is_visible('#ejem'): bad.append((n,'ejemplo'))
            for s in g.query_selector_all('select[data-rub]'): s.select_option('25')
            for s in g.query_selector_all('[data-exp]'): s.check()
            g.goto(U+'#cuestionarios'); g.wait_for_selector('#sm'); g.select_option('#sm',str(n)); g.click(f'[data-q=ex{n}]')
            k=len(g.query_selector_all('.qq')); [g.click(f'[data-op="{j}-0"]') for j in range(k)]; g.click('[data-calif]'); t=g.inner_text('#quiz')
            if k!=10 or re.search('NaN|undefined',t): bad.append((n,'examen',k))
            g.goto(U+'#laboratorio'); g.wait_for_selector('#sm'); g.select_option('#sm',str(n)); t=g.inner_text('#vista'); 
            if re.search('NaN|undefined',t): bad.append((n,'lab'))
        g.goto(U+f'#teoria-{n}'); g.wait_for_selector('.teo')
    print('modulos',len(D['m']),'lecciones',len(D['c']),'preguntas',len(D['z']),'| casos ok',ok)
    print('palabras de teoria',[(l+1,x['teo']) for l,x in enumerate(D['c'])][-12:])
    g.goto(U+'#inicio'); g.wait_for_selector('.hero'); g.screenshot(path='/home/claude/web/inicio.png')
    m=b.new_context(viewport={'width':375,'height':800},device_scale_factor=2,color_scheme='dark'); m.route('**/fonts.g*',lambda r:r.abort()); m=m.new_page(); m.on('pageerror',lambda e:err.append('M '+str(e)[:200]))
    vs=['inicio','modulos','casos','cuestionarios','laboratorio','calculadora','glosario','avance','tarjetas']+[f'leccion-{l}' for mo in D['m'] if mo['n']>=A0 for l in mo['L']]+[f'modulo-{mo["n"]}' for mo in D['m'] if mo['n']>=A0]+(['cierre-%d'%D['m'][-1]['n']] if len(D['m'])>2 else [])
    for r in vs:
        m.goto(U+'#'+r); m.wait_for_timeout(60); w=m.evaluate('document.documentElement.scrollWidth')
        if w>375: bad.append(('desborda',r,w))
    m.goto(U+f'#leccion-{D["m"][-1]["L"][0]}'); m.wait_for_timeout(200); m.screenshot(path='/home/claude/web/movil.png',full_page=True)
    print('MAL',len(bad)); [print('  ',x) for x in bad[:40]]; print('ERR',err[:8]); b.close()
