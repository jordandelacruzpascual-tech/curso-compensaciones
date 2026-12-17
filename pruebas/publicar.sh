#!/bin/bash
# uso: pruebas/publicar.sh N [hasta]   revisa los módulos desde N y, si todo está bien, los publica
set -e; cd "$(dirname "$0")/.."; python3 construir.py
python3 pruebas/revisar.py $1 2>/dev/null | tee /tmp/rev.txt
grep -q "^MAL 0" /tmp/rev.txt && grep -q "^ERR \[\]" /tmp/rev.txt || { echo "NO PUBLICADO"; exit 1; }
python3 - <<'P'
import re,glob
m1=open('src/modulo-1.js').read();T=re.findall(r"'([^']+)'",re.search(r'const BLOQUES=\[(.*?)\]\];',m1,re.S).group(1))
B=[x for x in T if x not in('Bases','Puestos y equidad interna','Sueldo fijo y mercado','Compensación variable','Beneficios y experiencia','Casos especiales','Analítica y control')]
f=['| Módulo | Estado |','| --- | --- |'];n=len(glob.glob('src/modulo-*.js'));L={1:5,2:7}
for i,t in enumerate(B,1):
    if i<=n:
        k=L.get(i) or len(re.findall(r'\bcorto:',open(f'src/modulo-{i}.js').read())); f.append(f'| {i}. {t} | Listo: {k} lecciones, {k*3} casos |')
if n<len(B): f.append(f'| {n+1} a {len(B)} | En construcción |')
r=open('README.md').read();r=re.sub(r'\| Módulo \| Estado \|\n(\|.*\n)+','\n'.join(f)+'\n',r)
r=re.sub(r'Para agregar un módulo, .*','Para agregar un módulo, sigue `CONTINUAR.md`.',r);open('README.md','w').write(r)
P
git add -A; git commit -qm "${2:-Módulo $1}

Co-Authored-By: Claude <noreply@anthropic.com>"; git push -q origin main; git status -sb | head -1; git log --oneline -1
