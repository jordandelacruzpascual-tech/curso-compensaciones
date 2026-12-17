# Cómo continuar el curso

Guía para quien siga construyendo los módulos. Público: un analista de People Analytics en Perú, con estadística básica, que aprende mejor con gráficos.

## Reglas
- Español simple, sin relleno. Teoría y práctica en cada lección.
- Solo datos ficticios (Grupo Illariq). Nunca datos reales de una empresa.
- Las tablas de puntos de Korn Ferry, Mercer y WTW tienen dueño: se explica la lógica con una escala didáctica propia, y se dice que lo es.
- Cifras legales: verificar en fuente antes de escribir y poner la fuente en `fu`.

## Pasos por módulo
1. Crear `src/modulo-N.js` con `M({...})`. El módulo 3 sirve de modelo.
2. `python3 construir.py`
3. `python3 pruebas/revisar.py N` (debe decir MAL 0 y ERR []).
4. Ejecutar el código del laboratorio y copiar el resultado real.
5. Actualizar la tabla del README, commit y push a `main`. GitHub Pages publica solo.

## Formato
`M({n,t,d,ct,reto,ent:[[pregunta,ejemplo]],glo:[[término,en corto,definición]],lab:[{n,t,q,h,code,res|out,fin}],lecciones:[{t,corto,preg,figT,fig,con,teo,dia,for,err,no,min,fu,casos,quiz}]})`
- `casos`: tres `C(título,[3 variantes],pregunta,unidad,respuesta,pasos,conclusión,{trap,d,bar,pct,u})`
- `quiz`: `[pregunta, índice correcto, explicación, opción × 4]`, mínimo 4 por lección
- `dia`: `['f',pasos]`, `['m',eje x,eje y,4 cuadros]` o `['t',encabezados,filas]`

El orden de los módulos está en `BLOQUES`, en `src/modulo-1.js`. El siguiente pendiente es el primero sin archivo.
