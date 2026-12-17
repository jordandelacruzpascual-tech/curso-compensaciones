# uso: agrega(n, "corto:'X'", título, texto) añade un bloque de teoría antes del diagrama
import os
def agrega(n,t,h,b):
    p=os.path.join(os.path.dirname(os.path.abspath(__file__)),f'../../src/modulo-{n}.js');s=open(p).read()
    i=s.index("\ndia:",s.index(t));assert s[i-2:i]=="],";open(p,'w').write(s[:i-2]+f",['{h}','{b}']],"+s[i:])
