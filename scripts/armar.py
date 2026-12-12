#!/usr/bin/env python3
"""Arma el repositorio de fuentes de Panel solo.

Lo corre la acción de GitHub en cada push (también lo podés correr vos: python scripts/armar.py).

1. Revisa cada fuente de la carpeta fuentes/ (que el JSON se entienda, que tenga lo obligatorio,
   que los selectores CSS sean válidos). Si algo está mal, lo dice y termina con error (el push queda en rojo).
2. Si una fuente cambió desde la última vez, le sube el número de versión (así Panel ofrece actualizarla).
3. Escribe index.json con la lista de fuentes.

Los archivos que empiezan con "_" (como _plantilla.json) no se publican.
"""
import hashlib
import json
import os
import re
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
CARPETA = RAIZ / "fuentes"
TEMAS = RAIZ / "temas"
INDICE = RAIZ / "index.json"
HUELLAS = RAIZ / ".versiones.json"
ESQUEMA = RAIZ / "fuente.schema.json"

try:
    import jsonschema  # opcional: si está, revisa todo contra fuente.schema.json
except ImportError:
    jsonschema = None
try:
    import cssselect  # opcional: si está, revisa que los selectores CSS sean válidos
except ImportError:
    cssselect = None

errores: list[str] = []


def error(archivo: str, msg: str) -> None:
    errores.append(f"{archivo}: {msg}")
    # en GitHub aparece marcado en el archivo
    print(f"::error file=fuentes/{archivo}::{msg}")


def selectores(regla: str) -> list[str]:
    """Los selectores CSS de una regla ("a.titulo@href | last:span" → ["a.titulo", "span"])."""
    out = []
    for alt in regla.split(" | "):
        r = alt.strip()
        if r.startswith("last:"):
            r = r[5:]
        if "@" in r:
            r = r.rsplit("@", 1)[0]
        r = r.strip()
        if r:
            out.append(r)
    return out


def revisar_css(archivo: str, donde: str, regla: str) -> None:
    if not cssselect or not regla:
        return
    for s in selectores(regla):
        try:
            cssselect.GenericTranslator().css_to_xpath(s)
        except Exception as e:  # noqa: BLE001
            error(archivo, f"{donde}: el selector «{s}» no es válido ({e})")


def mezclar(base: dict, encima: dict) -> dict:
    """Como hace Panel con "extends": los objetos se juntan campo por campo; lo demás, gana `encima`."""
    out = dict(base)
    for k, v in encima.items():
        if isinstance(v, dict) and isinstance(out.get(k), dict):
            out[k] = mezclar(out[k], v)
        else:
            out[k] = v
    return out


def con_tema(archivo: str, f: dict) -> tuple[dict, str]:
    """La fuente completa (si usa "extends", con su tema) y el texto del tema (para la huella)."""
    nombre = f.get("extends")
    if not nombre:
        return f, ""
    ruta = TEMAS / f"{nombre}.json"
    if not ruta.exists():
        # puede estar solo en la plantilla pública: Panel lo baja al instalar; acá no se puede revisar entera
        print(f"{archivo}: el tema «{nombre}» no está en temas/ (Panel lo va a buscar en la plantilla pública)")
        return f, ""
    texto = ruta.read_text(encoding="utf-8")
    tema = json.loads(texto)
    tema.pop("$schema", None)
    tema.pop("version", None)
    sin = {k: v for k, v in f.items() if k not in ("extends", "$schema")}
    return mezclar(tema, sin), texto


def revisar(archivo: str, f: dict) -> None:
    if f.get("extends") and not (TEMAS / f"{f['extends']}.json").exists():
        # sin el tema a mano solo se revisa lo propio
        for campo in ("id", "name", "base"):
            if campo not in f:
                error(archivo, f"falta «{campo}»")
        return
    for campo in ("id", "name", "base", "browse", "chapters", "pages"):
        if campo not in f:
            error(archivo, f"falta «{campo}»")
    if errores and errores[-1].startswith(archivo):
        return
    if not re.fullmatch(r"[A-Za-z0-9_-]+", f["id"]):
        error(archivo, "el id tiene que ser letras, números, - o _")
    if not str(f["base"]).startswith("http"):
        error(archivo, "base tiene que empezar con http:// o https://")
    # url e item no pueden estar vacíos; title y name sí ("" = el texto del elemento mismo)
    for parte, campos in (("browse", ("url", "item", "title")), ("chapters", ("url", "item", "name")), ("pages", ("url",))):
        for c in campos:
            v = f.get(parte, {}).get(c)
            if v is None or (c in ("url", "item") and not v):
                error(archivo, f"falta «{parte}.{c}»")
    if jsonschema and ESQUEMA.exists():
        esquema = json.loads(ESQUEMA.read_text(encoding="utf-8"))
        for e in jsonschema.Draft7Validator(esquema).iter_errors(f):
            camino = ".".join(str(p) for p in e.absolute_path) or "(raíz)"
            error(archivo, f"{camino}: {e.message}")
    if f.get("format", "html") != "json":
        b, c, p = f.get("browse", {}), f.get("chapters", {}), f.get("pages", {})
        revisar_css(archivo, "browse.item", b.get("item", ""))
        for k in ("title", "link", "cover"):
            revisar_css(archivo, f"browse.{k}", b.get(k, ""))
        revisar_css(archivo, "chapters.item", c.get("item", ""))
        for k in ("name", "link", "date", "next_page"):
            revisar_css(archivo, f"chapters.{k}", c.get(k, ""))
        for i, s in enumerate(p.get("images", [])):
            revisar_css(archivo, f"pages.images[{i}]", s)
        revisar_css(archivo, "pages.json_attr", p.get("json_attr", ""))
        for k, v in (f.get("details") or {}).items():
            if k not in ("url", "id_after", "anilist", "labeled") and isinstance(v, str):
                revisar_css(archivo, f"details.{k}", v)


def huella(f: dict, tema: str = "") -> str:
    """Lo que importa de la fuente (sin el número de versión). Si usa un tema, el tema también cuenta:
    cuando se arregla el tema, las fuentes que lo usan suben de versión y Panel ofrece actualizarlas."""
    sin = {k: v for k, v in f.items() if k not in ("version", "$schema")}
    return hashlib.sha256((json.dumps(sin, sort_keys=True, ensure_ascii=False) + tema).encode()).hexdigest()


def main() -> int:
    if not CARPETA.is_dir():
        print("No hay carpeta fuentes/")
        return 1
    huellas = json.loads(HUELLAS.read_text(encoding="utf-8")) if HUELLAS.exists() else {}
    viejo = json.loads(INDICE.read_text(encoding="utf-8")) if INDICE.exists() else {}
    nombre = viejo.get("name") or os.environ.get("NOMBRE_REPO") or "Mis fuentes de Panel"
    entradas, ids = [], {}
    for ruta in sorted(CARPETA.glob("*.json")):
        if ruta.name.startswith("_"):
            continue
        try:
            f = json.loads(ruta.read_text(encoding="utf-8"))
        except json.JSONDecodeError as e:
            error(ruta.name, f"el JSON no se entiende (renglón {e.lineno}, columna {e.colno}): {e.msg}")
            continue
        n = len(errores)
        completa, tema = con_tema(ruta.name, f)
        if tema:
            revisar(ruta.name, completa)
        else:
            revisar(ruta.name, f)
        if len(errores) > n:
            continue
        if f["id"] in ids:
            error(ruta.name, f"el id «{f['id']}» ya lo usa {ids[f['id']]}")
            continue
        ids[f["id"]] = ruta.name
        h = huella(f, tema)
        ver = int(f.get("version") or 0)
        antes = huellas.get(f["id"], {})
        if antes.get("huella") != h:
            # cambió (o es nueva): una versión más que la última publicada
            ver = max(ver, int(antes.get("version", 0)) + 1)
            if f.get("version") != ver:
                f["version"] = ver
                ruta.write_text(json.dumps(f, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
                print(f"{ruta.name}: versión {ver}")
        huellas[f["id"]] = {"huella": h, "version": ver}
        entradas.append({
            "id": f["id"],
            "name": f["name"],
            "lang": f.get("lang", ""),
            "version": ver,
            "file": f"fuentes/{ruta.name}",
            "nsfw": bool(f.get("nsfw", False)),
        })
    if TEMAS.is_dir():
        for ruta in sorted(TEMAS.glob("*.json")):
            try:
                revisar(f"../temas/{ruta.name}", json.loads(ruta.read_text(encoding="utf-8")))
            except json.JSONDecodeError as e:
                error(f"../temas/{ruta.name}", f"el JSON no se entiende (renglón {e.lineno}): {e.msg}")
    if errores:
        print(f"\n{len(errores)} problema(s):")
        for e in errores:
            print(" ·", e)
        return 1
    INDICE.write_text(json.dumps({"name": nombre, "sources": entradas}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    HUELLAS.write_text(json.dumps(huellas, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(f"index.json listo: {len(entradas)} fuente(s).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
