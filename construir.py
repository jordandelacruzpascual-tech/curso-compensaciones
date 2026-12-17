"""Une los archivos de src/ y datos/ en un solo index.html.  Uso: python construir.py"""
from pathlib import Path

RAIZ = Path(__file__).parent
lee = lambda ruta: (RAIZ / ruta).read_text(encoding="utf-8")

app = (lee("src/app.js")
       .replace("/*BASE*/[]", lee("datos/base.json"))
       .replace("/*LAB*/{}", lee("datos/lab.json"))
       .replace("'data/users/'+id+'/avance/modulos'.replace('/avance/modulos','/avance')",
                "'data/users/'+id+'/avance'"))
modulos = sorted((RAIZ / "src").glob("modulo-*.js"), key=lambda p: int(p.stem.split("-")[1]))
orden = modulos[:2] + [RAIZ / "src/teoria.js", RAIZ / "src/registro.js"] + modulos[2:]
contenido = "".join(lee(p.relative_to(RAIZ)) for p in orden)
html = (lee("src/pagina.html")
        .replace("/*ESTILO*/", lee("src/estilo.css"))
        .replace("/*CONTENIDO*/", contenido)
        .replace("/*APP*/", app))
(RAIZ / "index.html").write_text(html, encoding="utf-8")
print(f"index.html listo: {len(html):,} caracteres")
# Revisión rápida: nombres repetidos entre módulos detienen la página
import shutil, subprocess
if shutil.which("node"):
    subprocess.run(["node", "-e", "const h=require('fs').readFileSync(process.argv[1],'utf8');new Function(h.match(/<script>\\{([\\s\\S]*)\\}<\\/script>/)[1])", str(RAIZ / "index.html")], check=True)
