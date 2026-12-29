import os
import subprocess
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[1]
EXAMPLE = ROOT / "examples" / "habitos.ttl"
QUERY = "PREFIX ex: <https://example.org/> SELECT ?nombre WHERE { ?h ex:nombre ?nombre } ORDER BY ?nombre"


class OntologyCLI(unittest.TestCase):
    def setUp(self):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.home = Path(directory.name)
        self.cache = self.home / ".hermes" / "ontology" / "cache" / "habitos.pkl"

    def cli(self, script, *args):
        result = subprocess.run(
            [sys.executable, ROOT / "scripts" / script, *args],
            env={**os.environ, "HOME": str(self.home), "USERPROFILE": str(self.home)},
            capture_output=True,
            text=True,
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        return result.stdout

    def test_load_list_query_and_clear(self):
        output = self.cli("load.py", "--file", EXAMPLE, "--reasoner")
        self.assertIn("sin inferencias", output)
        self.assertIn("4 triples", output)
        self.assertIn("habitos.pkl", self.cli("list.py"))
        modified = self.cache.stat().st_mtime_ns
        result = self.cli("query.py", "--file", EXAMPLE, "--query", QUERY)
        self.assertLess(result.index("Caminata"), result.index("Lectura"))
        self.assertEqual(self.cache.stat().st_mtime_ns, modified)
        self.cli("clear.py")
        self.assertFalse(self.cache.exists())

    def test_query_without_cache_and_markdown_backup(self):
        self.cli("query.py", "--file", EXAMPLE, "--query", QUERY, "--backup")
        self.assertTrue(self.cache.is_file())
        note, = (self.home / "obsidian" / "ontology").glob("*.md")
        content = note.read_text(encoding="utf-8")
        self.assertIn(QUERY, content)
        self.assertIn("Caminata", content)
        self.assertIn("Lectura", content)

    def test_refresh_xml_without_extension(self):
        source = self.home / "datos"
        source.write_text('<rdf:RDF xmlns:rdf="http://www.w3.org/1999/02/22-rdf-syntax-ns#"/>')
        self.cli("load.py", "--file", source, "--format", "xml")
        source.write_text("""<rdf:RDF xmlns:rdf="http://www.w3.org/1999/02/22-rdf-syntax-ns#"
            xmlns:ex="https://example.org/">
            <rdf:Description rdf:about="urn:habit"><ex:nombre>Lectura</ex:nombre></rdf:Description>
        </rdf:RDF>""")
        os.utime(source, (source.stat().st_mtime + 5,) * 2)
        output = self.cli("query.py", "--file", source, "--format", "xml", "--query", QUERY)
        self.assertIn("Lectura", output)

    def test_keep_rows_with_unbound_optional_column(self):
        query = "SELECT ?x WHERE { ?s a ?type OPTIONAL { ?s <urn:missing> ?x } }"
        output = self.cli("query.py", "--file", EXAMPLE, "--query", query)
        self.assertEqual([line.strip("| ") for line in output.splitlines()[2:]], ["", ""])

    def test_preserve_numeric_text(self):
        query = 'SELECT ("1.00" AS ?texto) WHERE {}'
        output = self.cli("query.py", "--file", EXAMPLE, "--query", query, "--backup")
        note, = (self.home / "obsidian" / "ontology").glob("*.md")
        self.assertIn("| 1.00", output)
        self.assertIn("| 1.00", note.read_text(encoding="utf-8"))
