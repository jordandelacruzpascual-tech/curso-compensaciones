# Ejecuta los laboratorios y escribe los resultados reales en el módulo
import pandas as pd,duckdb,json,re,os
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../..'))
d=pd.read_csv('datos/empleados.csv');empleados=d;FC=14.18+7/6+1.08
f=lambda x,k=0:f"{x:,.{k}f}"
def codigo(n,i):
    s=open(f'src/modulo-{n}.js').read();return re.findall(r"code:`(.*?)`",s,re.S)[i]
def sql(n,i): return duckdb.sql(codigo(n,i)).df()
def pon(n,**k):
    p=f'src/modulo-{n}.js';s=open(p).read()
    for a,b in k.items():
        t=f'__{a}__';assert t in s,t
        s=s.replace(t,b if isinstance(b,str) else json.dumps(b,ensure_ascii=False))
    open(p,'w').write(s)
