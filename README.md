# Plantilla de fuentes para Panel

Con esta plantilla armás tu propio repositorio de fuentes para [Panel](https://github.com/LoyOnDust/panel), el lector de mangas y cómics. Una **fuente** es un archivo `.json` que le explica a Panel cómo leer un sitio: dónde está el catálogo, cómo sacar la lista de capítulos y de dónde salen las imágenes. No hace falta programar: alcanza con saber mirar el código de una página con el navegador.

Si el sitio está hecho con una plataforma conocida (como Madara o MangaThemesia, que usan cientos de sitios), tu fuente son **tres líneas**: ver [Temas](#temas-sitios-en-tres-líneas).

Vos solo escribís las fuentes. Lo demás lo hace GitHub solo en cada cambio:

- **revisa** que cada fuente esté bien escrita (si algo falla, te dice qué y dónde);
- **sube el número de versión** de las fuentes que cambiaron, así Panel ofrece actualizarlas;
- **arma el `index.json`**, la lista que lee Panel.

---

## 1. Crear tu repositorio (2 minutos)

1. Arriba de esta página tocá **Use this template › Create a new repository**.
2. Ponele un nombre (por ejemplo `mis-fuentes-panel`), dejalo **Public** y tocá **Create repository**.
3. En tu repo nuevo andá a **Settings › Actions › General**, bajá hasta **Workflow permissions**, elegí **Read and write permissions** y tocá **Save**. Así la acción puede guardar el `index.json` sola.
4. Abrí `index.json` y cambiá `"Mis fuentes de Panel"` por el nombre que quieras mostrar. Es lo único que se edita a mano en ese archivo.

## 2. Escribir tu fuente

**Primero fijate si el sitio usa un tema** (ver [Temas](#temas-sitios-en-tres-líneas) más abajo): si es así, tu fuente son tres líneas y podés saltar al paso 3.

Si no:

1. Entrá a la carpeta `fuentes/`, abrí `_plantilla.json` y copiá todo su contenido.
2. Creá un archivo nuevo en `fuentes/` con el nombre del sitio, por ejemplo `fuentes/misitio.json`, y pegá el contenido.
3. Completá los campos (ver **Cómo se completa** más abajo).

Los archivos que empiezan con `_` no se publican: `_plantilla.json` y `_ejemplo-madara.json` quedan siempre como modelo.

En `fuentes/ejemplo-mangapluscreators.json` tenés una fuente completa que funciona, de un sitio real (MANGA Plus Creators, de Shueisha). Si te trabás, mirá cómo está hecha esa.

> **Tip:** si editás con [VS Code](https://code.visualstudio.com/), la primera línea de cada fuente (`"$schema": "../fuente.schema.json"`) hace que te sugiera los campos con su explicación en español y te marque en rojo lo que esté mal mientras escribís.

## 3. Probarla en Panel antes de publicarla

1. Abrí Panel en la compu y andá a **F3 › Fuentes**.
2. Tocá **PROBAR UNA FUENTE…** y elegí tu archivo `.json`.
3. Panel la usa como si fuera de verdad y te muestra cada paso:

   ```
   ✓ Formato    Mi Sitio · https://misitio.com · se entiende bien
   ✓ Catálogo   30 series (30 con portada) · Uno · Dos · Tres
   ✓ Búsqueda   «Uno» trajo 12 resultados
   ✓ Ficha      sinopsis de 240 letras · géneros: Acción, Comedia
   ✓ Capítulos  «Uno»: 64 capítulos · del «#001» al «#064»
   ✗ Páginas    «#001»: no encontré páginas
   ```

4. Si un paso sale con ✗, te dice qué campo revisar. Lo que mandó el sitio queda guardado en `%APPDATA%\Panel\prueba_<paso>.html`: abrilo con el navegador o con un editor y buscá cómo se llama de verdad lo que no encontró.
5. Cambiá el archivo y tocá **PROBAR DE NUEVO**. Cuando todo dé ✓, con **INSTALAR ESTA FUENTE** la podés usar ya en tu Panel.

## 4. Publicarla

Subí el archivo a tu repo: arrastralo a la carpeta `fuentes/` en la página de GitHub (**Add file › Upload files**) o usá GitHub Desktop (Commit + Push).

En la pestaña **Actions** vas a ver **Armar fuentes** corriendo:

- **verde ✓**: está todo bien. En unos segundos aparece un commit del bot con el `index.json` y la versión al día;
- **rojo ✗**: tocalo y vas a ver qué archivo y qué campo tienen el problema, por ejemplo `misitio.json: falta «chapters.item»`. Lo corregís, lo subís de nuevo y listo.

## 5. Usarla (y compartirla)

En Panel, en **F3 › Fuentes** (o en el teléfono, **Ajustes › Otro repositorio**), pegá la dirección de tu repo, por ejemplo `https://github.com/tu-usuario/mis-fuentes-panel`, y tocá **AGREGAR**. Aparecen tus fuentes con el botón **INSTALAR**.

Para compartirla, pasá esa misma dirección. Cada vez que cambies una fuente, a quien la tenga instalada le aparece **ACTUALIZAR**.

---

## Temas: sitios en tres líneas

Muchísimos sitios de mangas están hechos con las mismas plataformas de WordPress, y por dentro son iguales. Para esos hay **temas** en la carpeta `temas/`, con todo lo difícil ya resuelto (catálogo, búsqueda, filtros, capítulos y páginas). Tu fuente solo dice qué tema usa y dónde está el sitio:

```json
{
  "$schema": "../fuente.schema.json",
  "id": "misitio",
  "name": "Mi Sitio",
  "lang": "es",
  "extends": "madara",
  "base": "https://misitio.com"
}
```

Tenés este modelo en `fuentes/_ejemplo-madara.json`.

| Tema | Cómo reconocerlo |
|---|---|
| `madara` | Las direcciones de las series son `/manga/nombre/` y los capítulos aparecen en una lista con la clase `wp-manga-chapter`. En el código de la página suele decir `madara` o `wp-manga`. |
| `mangathemesia` | El catálogo está en `/manga/?order=popular`, las series se ven como tarjetas con la clase `bs` y el lector tiene `readerarea`. En el código suele decir `ts_reader` o `themesia`. |

Si el sitio tiene algo distinto, agregás solo eso y pisa lo del tema. Por ejemplo, si las portadas están en otro lado:

```json
{
  "id": "misitio",
  "name": "Mi Sitio",
  "extends": "madara",
  "base": "https://misitio.com",
  "browse": { "cover": "img.portada@src" }
}
```

Los objetos se juntan campo por campo: en el ejemplo, del `browse` del tema cambia solo la portada.

**¿Dónde busca Panel el tema?** Primero en la carpeta `temas/` de tu repo y, si no está, en la [plantilla pública](https://github.com/LoyOnDust/panel-fuentes-plantilla/tree/main/temas). Si un tema se mejora en tu repo, la acción de GitHub sube sola la versión de todas tus fuentes que lo usan, y a quien las tenga instaladas le aparece **ACTUALIZAR**.

**¿Querés sumar un tema?** Si encontrás otra plataforma que usan muchos sitios, armá su fuente completa en `temas/` (igual que una fuente común), probala en Panel con un par de sitios y mandá un *pull request* a la plantilla.

Probá siempre tu fuente con **PROBAR UNA FUENTE…** aunque use un tema: algunos sitios cambian cosas chicas y ahí ves cuáles.

---

## Cómo se completa una fuente

Para encontrar los selectores, abrí el sitio en el navegador, tocá con el botón derecho lo que querés (un título, una portada) y elegí **Inspeccionar**. Ahí ves cómo se llama cada cosa en el código de la página.

### Lo básico

| Campo | Qué es |
|---|---|
| `id` | Identificador único, solo letras, números, `-` o `_`. No lo cambies después de publicar. |
| `name` | El nombre que se ve en Panel. |
| `lang` | `es`, `en`… o `multi` si se elige el idioma en las opciones. |
| `base` | La dirección del sitio, sin barra al final: `https://misitio.com`. |
| `delay_ms` | Cuánto espera entre pedidos, en milisegundos. Sé amable con el sitio: entre 500 y 2000. |
| `headers` | Encabezados que manda en cada pedido. Muchos sitios piden `Referer`; podés escribir `"{base}/"` y se completa con la dirección del sitio. |
| `extends` | El tema del que sale todo lo demás (ver [Temas](#temas-sitios-en-tres-líneas)). |

### Reglas para leer datos

Casi todos los campos que leen algo de la página usan **reglas**:

| Regla | Qué toma |
|---|---|
| `.titulo` | el texto del primer elemento que cumpla el selector CSS |
| `img@src` | el atributo `src` de ese elemento |
| `@href` | el atributo `href` del elemento mismo |
| `""` (vacía) | el texto del elemento mismo |
| `last:span` | el último que cumpla, en lugar del primero |
| `.a | .b` | prueba `.a`; si no encuentra nada, prueba `.b` |

### El catálogo: `browse`

| Campo | Qué es |
|---|---|
| `url` | La página del catálogo. Puede llevar variables: `{base}`, `{query}` (lo que se busca), `{sort}` (el orden), `{page}` (número de página), `{offset}`. |
| `search_url` | Opcional: si el sitio busca en otra página, su dirección. |
| `tag_url` | Opcional: si el género va en la dirección y no como parámetro (como `/genres/romance`), la página a usar cuando se elige un género. `{tag}` es el género elegido. |
| `page_size` | Cuántas series trae cada página. Si llega esa cantidad, Panel pide la siguiente. Si el sitio no tiene más páginas, poné uno más de lo que trae. |
| `item` | El selector de **cada serie** de la lista (por ejemplo `div.serie`). |
| `title`, `link`, `cover` | Reglas, dentro de cada serie, para el título, el enlace y la portada. |
| `link_between` + `link_template` | Para cuando el enlace de la lista no va a la serie (ver el ejemplo de MANGA Plus Creators). |

En `filters.sorts` van los órdenes que se ven en Explorar: `["Nombre visible", "valor para {sort}"]`. El primero es el de **Populares**.

Los géneros van en `filters.tags`: `param` es el nombre del parámetro que se agrega en `{filters}` (por ejemplo `genre`) y `options` la lista `["Nombre visible", "valor"]`. Si el sitio pide el parámetro siempre, aunque no elijas ningún género, poné `"default"` con el valor de "todos" (WEBTOON, por ejemplo, necesita `"default": "ALL"`).

En `rows` van las filas del inicio. Usá `"RECIÉN SALIDOS"` (series con capítulos nuevos) y `"NUEVOS"` (series nuevas) como nombres: así se mezclan con las de las otras fuentes que tenga instaladas quien use Panel.

### Los capítulos: `chapters`

| Campo | Qué es |
|---|---|
| `url` | Dónde está la lista. `{series}` es la dirección de la serie; si la lista está en esa misma página, poné `"{series}"`. |
| `item` | El selector de cada capítulo. |
| `name`, `link`, `date` | Reglas para el nombre, el enlace y la fecha. |
| `newest_first` | `true` si el sitio los muestra del último al primero. |
| `next_page` | Si la lista viene en varias páginas: regla para el enlace a la siguiente (`a.next@href`). |
| `post_url` | Si en `url` no aparece ningún capítulo, Panel pide esta dirección por POST. Es para sitios que cargan la lista aparte, como los de WordPress con `"{series}/ajax/chapters/"`. |

### Las páginas: `pages`

| Campo | Qué es |
|---|---|
| `url` | La página del capítulo; casi siempre `"{chapter}"`. |
| `images` | Selectores de las imágenes; se prueban en orden y gana el primero que encuentre 2 o más. |
| `json_attr`, `item`, `image` | Para sitios que guardan la lista de imágenes como JSON adentro de un atributo (ver el ejemplo). |
| `script_after` | Para sitios que arman la lista de imágenes con un script: el texto que va justo antes de la lista, por ejemplo `"\"images\""`. |

### La ficha: `details` (opcional)

Reglas para `synopsis` (sinopsis), `genres` (cada género), `status` y `title`.

### Opciones para quien la usa: `options`

Por ejemplo, para elegir el idioma:

```json
"options": [
  { "id": "lang", "name": "Idioma", "choices": [
    { "name": "Español", "vars": { "lang": "es" } },
    { "name": "English", "vars": { "lang": "en" } }
  ] }
]
```

Después usás `{lang}` en cualquier dirección.

Si el sitio no tiene "todos los idiomas" pero querés ofrecer ver dos a la vez, sumá una elección con `each`: Panel pide el catálogo y la búsqueda una vez por cada juego de variables y mezcla los resultados. Dejá también `vars` (por ejemplo el primer idioma), que es lo que usan las versiones viejas de Panel:

```json
{ "name": "Ambos", "vars": { "lang": "es" }, "each": [{ "lang": "es" }, { "lang": "en" }] }
```

Todos los campos posibles, con su explicación, están en `fuente.schema.json`.

---

## Correrlo en tu compu (opcional)

Si querés revisar antes de subir:

```
pip install jsonschema cssselect
python scripts/armar.py
```

Hace exactamente lo mismo que la acción de GitHub.

## Una cosa importante

Armá fuentes de sitios que tengan permiso para mostrar lo que publican, como los oficiales de las editoriales o los de autores que suben su propia obra. Panel solo lee lo que la fuente le indica: lo que se publica en cada repo es responsabilidad de quien lo publica.
