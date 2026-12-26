# Herramientas de traducción — Maka Maka (Super Famicom)

ROM base: `Maka Maka (Japan).sfc` (1 MB, LoROM, sin cabecera).

## Cómo se construye
    python3 tools/mmbuild.py "Maka Maka (Japan).sfc" es salida.sfc salida.ips

## Lo que hacen los parches (tools/mmpatch.py)
- ROM ampliada a 2 MB (cabecera $7FD7 = $0B) y suma de comprobación recalculada.
- Fuente: el juego descomprimía la fuente (en $19:D91B) a $7F:0014. Ahora se copia sin comprimir desde
  $20:8000 con una rutina propia en $20:FF00 (llamada JSL en $04:A85C).
- Guion: 23 bloques de 64 mensajes. Mensaje = ID-0x65 → bloque = n>>6, índice = n&63. Antes bloques 0-9
  en el banco $0C y 10-22 en $0D; ahora cada bloque va en su banco ($21+bloque, desde $8000).
  Parche en $01:872C. El índice se busca contando terminadores (00, y los códigos de diccionario 15 y DB).
- Diccionario original en $04:B35F (código, puntero16; entradas longitud+bytes). Se deja tal cual; el texto
  castellano no lo usa (no hace falta comprimir).

## Codificación (tools/mmfont.py → CMAP)
- 0x00 fin, 0x0D salto de línea (3 líneas por caja; al llenarse pasa de caja), 0x03/0x0C dakuten/handakuten.
- Controles: 0x04 elección sí/no, 0x05/0x06, 0x07 nombre protagonista, 0x08 novia, 0x09 nombre de grupo,
  0x10 XX retrato, 0x12 0x14. 0x01…0x02 = fuente pequeña (0x40-0x5A = A-Z pequeñas).
- Glifo de 8x16: código 0x20-0x3F → glifo c-0x20; 0x60-0x92 → c-0x3B; 0xA0-0xD5 → c-0x48.
  Glifo g = tiles 2g (arriba) y 2g+1 (abajo) de la fuente; tinta en el plano 2, fondo en el plano 3.
- Castellano: a-z = 0x60-0x79, áéíóúñü¿¡()";º = 0x7A..., A-Z = 0xA0-0xB9, ÁÉÍÓÚÑÜ = 0xBA-0xC0,
  « = 0x24, » = 0x25, … = 0x31, . = 0x2C, - = 0x2E.

## Formato de es/cNN.txt
`cNNmMM|texto` — ajuste automático a 26 columnas; `⏎` = salto forzado; `|` = caja nueva;
`<07>` etc. = controles; `<10:0C>` = retrato. Si el mensaje lleva « o empieza por espacio, las líneas
siguientes llevan 1 espacio de sangría.

## Textos del sistema (banco $06 → bancos $38-$3E)
Tablas por índice (mismo método de contar terminadores), cargadas en:
- $01:A184 → $06:C6E2 (menús, sí/no, estado, tiendas, lugares)
- $01:9ABA → $06:BDF2 (objetos, índice desde 1)
- $01:AC30 → $06:88F5 (técnicas/hechizos)
- $01:8EA4 → $06:CB46 ;  $05:8DC1 → $06:DE62 ;  $01:E4B2 → $06:9418 ;  $01:E52B → $06:905B
Se reconstruyen con tools/mmsysbuild.py desde es/sys_<tabla>.txt ('=' = dejar el original) y se parchean
banco y base de cada cargador. Tablas: skills, names (raw: solo 00), battle (raw), items, sys, field, entry.
Anchos: tools/mmwidth.py (caja de diálogo 26, combate ~22).

## Título
tools/mmtitle.py: el bloque del título (gráficos+mapa, 8 KB, title_blob.bin) se copia sin comprimir desde
$20:C000 (rutina $20:FF40, llamada en $05:809C) y se añaden letras y el crédito «TRADUCCIÓN: GLUTENKILL».

## Pruebas
tools/mmtest.py arranca desde cero (los estados guardados de snes9x no son fiables con este juego) y
detecta la caja de texto. Núcleo snes9x libretro con tools/snes9x-rastreo.patch (rastreo de lecturas de
ROM con PC, ppu_info).

## Notas de la beta 3
- Objetos, técnicas y nombres de enemigos: máximo 8 letras (las listas de tiendas y combate usan columnas de 9).
- Textos en amarillo (<01>…<02>) usan una fuente pequeña de 8x8 con solo mayúsculas (0x40-0x5A); mmsysbuild las convierte solas.
- Títulos de las cajas superiores (posada, bazar…): rellenos a 13 columnas y centrados; la caja no se borra al cambiar de texto.
- Opciones dobles (Comp/Vender, Acta/Revivir, Deja/Saca): la 2ª se pinta en la columna 5, así que la 1ª tiene como mucho 4 letras.
- Menú de acciones del combate: se concatena desde la columna 10 de la fila 24; cada opción, 4 letras + espacio.
- Nombres por defecto de los personajes: es/nombres_iniciales.txt (datos en ROM 0x30000+$80*n).
- Entrada de nombre: la primera página ahora es la de mayúsculas.
