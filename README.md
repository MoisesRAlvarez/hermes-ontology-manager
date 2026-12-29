# Hermes Ontology Manager

Herramientas de línea de comandos para explorar ontologías RDF/OWL con Python y RDFLib. Puedes cargar un grafo, consultarlo con SPARQL `SELECT` y guardar la consulta con sus resultados en una nota Markdown compatible con Obsidian.

## Instalación

Necesitas Git y Python 3.10 o posterior con `venv` y `pip`. Ejecuta estos comandos en Bash desde el directorio donde quieras clonar el proyecto.

```bash
git clone https://github.com/MoisesRAlvarez/hermes-ontology-manager.git
cd hermes-ontology-manager
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

RDFLib procesa los grafos y las consultas. Tabulate da formato a las tablas de la terminal y de las notas Markdown.

## Ejemplo con datos incluidos

Ejecuta los comandos desde la raíz del repositorio con el entorno virtual activo. El archivo Turtle de ejemplo describe dos hábitos con cuatro triples en total.

### Cargar y listar

```bash
python scripts/load.py --file "$PWD/examples/habitos.ttl"
python scripts/list.py
```

La carga muestra `Ontología 'habitos.ttl' cargada en grafo con 4 triples.` y la ruta del archivo de caché. El listado muestra `habitos.pkl`, el número de triples y la fecha de modificación.

### Consultar y guardar resultados

Esta consulta devuelve los nombres de los hábitos en orden alfabético.

```bash
python scripts/query.py --file "$PWD/examples/habitos.ttl" --query 'PREFIX ex: <https://example.org/> SELECT ?nombre WHERE { ?h a ex:Habito ; ex:nombre ?nombre } ORDER BY ?nombre' --backup
```

```text
| nombre   |
|----------|
| Caminata |
| Lectura  |
```

Con `--backup`, cada ejecución añade la consulta y su resultado a `~/obsidian/ontology/AAAA-MM-DD.md`. Para ver la tabla solo en la terminal, omite esa opción.

### Usar otros archivos

- `--file` acepta rutas absolutas y resuelve las relativas desde `~/.hermes/ontology/`. El archivo original debe estar disponible al consultar.
- RDFLib detecta el formato por la extensión. Para indicar la serialización al cargar, usa `--format turtle`, `--format xml` (RDF/XML) o `--format json-ld`. Al consultar con `--format`, el script siempre vuelve a leer el archivo y actualiza la caché. Si el archivo carece de extensión, indica también el formato al consultar para poder reconstruir la caché tras modificarlo.
- Puedes consultar directamente un archivo de formato reconocible. Si falta la caché o el archivo original es más reciente, el script vuelve a leer el grafo.
- La caché usa el nombre del archivo sin extensión. Usa nombres distintos para evitar que dos ontologías compartan el mismo `.pkl`. Conserva únicamente archivos de caché de confianza, ya que se leen con `pickle`.

El proyecto aún no implementa la sincronización con Notion ni la inferencia OWL. La opción `--reasoner` muestra una advertencia y carga los triples explícitos.

### Limpiar la caché

**Este comando elimina todos los archivos `.pkl` de `~/.hermes/ontology/cache/`**, incluidos los de otras ontologías. Conserva los archivos originales y las notas Markdown.

```bash
python scripts/clear.py
```

## Estructura del repositorio

| Ruta | Contenido |
| --- | --- |
| `scripts/load.py` | Lectura y almacenamiento del grafo en caché |
| `scripts/query.py` | Consultas SPARQL y escritura de notas |
| `scripts/list.py` | Inventario de grafos en caché |
| `scripts/clear.py` | Limpieza de la caché |
| `examples/habitos.ttl` | Datos del ejemplo |
| `tests/test_cli.py` | Pruebas de los cuatro comandos en directorios temporales |
| `requirements.txt` | Dependencias de Python |
| `SKILL.md` | Guía de uso para Hermes |
| `CHANGELOG.md` | Historial de versiones |
| `LICENSE` | Licencia MIT |

## Verificación

```bash
python -m pip check
python -m compileall scripts tests
python -m unittest discover -s tests -v
```
