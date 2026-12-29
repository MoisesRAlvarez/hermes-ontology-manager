---
name: ontology
description: "Habilidad de consulta y gestión de ontologías para Hermes – cargar archivos RDF/OWL, ejecutar consultas SPARQL, respaldo local en Markdown para Obsidian."
version: 0.2.0
author: Hermes (personalizado)
category: mlops
metadata:
  hermes:
    tags: [ontología, rdf, owl, sparql, grafo-de-conocimiento, obsidian]
---
# Gestor de ontologías Hermes

Ejecuta los scripts desde la raíz del repositorio con el entorno virtual activo. Sigue la [guía de instalación](README.md#instalación) para instalar RDFLib y Tabulate.

## Consultar una ontología

Usa una ruta absoluta o una ruta relativa a `~/.hermes/ontology/`. Indica el archivo original en cada consulta. La primera consulta crea la caché si hace falta.

```bash
python scripts/load.py --file "$PWD/examples/habitos.ttl"
python scripts/query.py --file "$PWD/examples/habitos.ttl" --query 'PREFIX ex: <https://example.org/> SELECT ?nombre WHERE { ?h a ex:Habito ; ex:nombre ?nombre } ORDER BY ?nombre' --backup
python scripts/list.py
```

La opción `--backup` añade la consulta SPARQL y la tabla a `~/obsidian/ontology/AAAA-MM-DD.md`. Omítela para consultar sin registrar la sesión. La sincronización con Notion y la inferencia OWL están pendientes.

## Limpiar la caché

Usa `python scripts/clear.py` cuando quieras eliminar todos los archivos `.pkl` de `~/.hermes/ontology/cache/`.
