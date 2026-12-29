# Propuestas — Lorena Garay, asesora inmobiliaria

El sitio se arma solo a partir de los datos. **No se editan páginas HTML a mano.**

## Qué hay en el repo
- `datos/proyectos.json` → la lista de desarrollos (una entrada por proyecto)
- `fotos/<slug>/` → las fotos de cada proyecto. Si una se llama `portada.jpg` (o .webp/.png), es la tapa; si no, se usa la primera
- `assets/` → estilos, script y logos de la marca
- `scripts/generar.py` → arma las páginas
- `.github/workflows/publicar.yml` → cada cambio en `main` arma y publica el sitio

## Sumar un desarrollo (desde el celular o la tablet)
1. En `datos/proyectos.json`, copiar una entrada parecida, cambiar los datos y guardar (Commit)
2. Crear la carpeta `fotos/<slug>/` y subir las fotos tal como salen del teléfono: el workflow las achica y las optimiza solo
3. En un par de minutos aparece en `https://lorenagaray.github.io/<slug>/` y en el catálogo

Para sacar uno sin borrarlo: `"activo": false`.

## Fichas, listado y zonas
- `proyectos` → desarrollos con ficha propia (descripción, características, fotos).
- `listado` → loteamientos sin ficha: solo suman a la página de su zona (`nombre`, `zona`, `agencia`, `cuota_desde`).
- `zonas` → a qué departamento pertenece cada zona. Si aparece una zona nueva, agregarla acá.

Cada zona tiene su página en `/zonas/<zona>/` con la cantidad de loteamientos y la cuota más baja, calculadas solas.
Cuando un loteamiento del listado se agota, borrar su línea.

## Campos de cada proyecto
Obligatorios: `slug`, `nombre`, `tipo`, `zona`.
Opcionales: `departamento`, `agencia` (va en el mensaje de WhatsApp para que Lorena sepa a quién consultar), `mostrar_agencia` (true muestra "Comercializa junto a…"), `cuota_desde` o `precio_desde` (número en guaraníes), `lotes_desde`, `resumen`, `descripcion`, `caracteristicas` (pares título/texto), `ubicacion` ([lat, lng]), `rotulo` (reemplaza la ficha automática), `galeria` ("flyers" para piezas verticales).

Los precios se muestran como referenciales. Repasarlos una vez por mes.

## Configuración (una sola vez, desde la cuenta de Lorena)
Settings → Pages → Source: **GitHub Actions**.

## Probar en una computadora (opcional)
`python3 scripts/generar.py` y abrir `_site/index.html`.
