#!/usr/bin/env python3
"""Comprobaciones de entrega para la tarjeta SOSMIN."""
from pathlib import Path
import re
import unittest
import xml.etree.ElementTree as ET

from PIL import Image


HERE = Path(__file__).resolve().parent
SVG = ("tarjeta-frente.svg", "tarjeta-reverso.svg", "tarjeta-frente-vertical.svg")
NS = {"svg": "http://www.w3.org/2000/svg"}
EXPECTED_MM = {
    "tarjeta-frente.svg": (96.0, 56.0),
    "tarjeta-reverso.svg": (96.0, 56.0),
    "tarjeta-frente-vertical.svg": (56.0, 96.0),
}


class TarjetaFinalTests(unittest.TestCase):
    def test_entregables_vectoriales_son_seguros_y_editables(self):
        for name in SVG:
            source = (HERE / name).read_text(encoding="utf-8")
            ET.fromstring(source)
            lower = source.lower()
            for forbidden in ("base64", "<image", "<filter", "fegaussianblur"):
                self.assertNotIn(forbidden, lower, f"{name} contiene {forbidden}")

    def test_png_4k_y_300ppp_tienen_dimensiones_y_metadatos_correctos(self):
        for name in ("tarjeta-frente", "tarjeta-reverso", "tarjeta-frente-vertical"):
            with Image.open(HERE / "png" / f"{name}-4k.png") as image:
                self.assertEqual(max(image.size), 4096)
                expected = 96 / 56 if image.width > image.height else 56 / 96
                self.assertAlmostEqual(image.width / image.height, expected, delta=0.001)
            with Image.open(HERE / "png" / f"{name}-300ppp.png") as image:
                # PNG almacena ppp como píxeles por metro enteros: 300 ppp se
                # lee normalmente como 299.7962 ppp al volver a abrirlo.
                self.assertAlmostEqual(image.info["dpi"][0], 300, delta=0.3)
                self.assertAlmostEqual(image.info["dpi"][1], 300, delta=0.3)

    def test_svg_declaran_lienzos_fisicos_y_viewbox_correctos(self):
        for name, (width, height) in EXPECTED_MM.items():
            root = ET.parse(HERE / name).getroot()
            self.assertEqual(root.attrib["width"], f"{width}mm")
            self.assertEqual(root.attrib["height"], f"{height}mm")
            self.assertEqual(root.attrib["viewBox"], f"0 0 {width} {height}")

    def test_contactos_del_frente_tienen_cajas_dentro_del_margen_seguro(self):
        root = ET.parse(HERE / "tarjeta-frente.svg").getroot()
        contacts = root.findall(".//svg:text[@data-contact-box]", NS)
        self.assertEqual(len(contacts), 4)
        for contact in contacts:
            left, right, top, bottom = map(float, contact.attrib["data-contact-box"].split(","))
            self.assertGreaterEqual(left, 7.5)
            self.assertLessEqual(right, 87.5)
            self.assertGreaterEqual(top, 7.5)
            self.assertLessEqual(bottom, 48.5)
        email = next(item for item in contacts if "emanuelcalle1@gmail.com" in "".join(item.itertext()))
        self.assertLessEqual(float(email.attrib["data-contact-box"].split(",")[1]), 87.5)

    def test_grabado_conserva_tres_grosores_efectivos_por_pieza(self):
        expected = (0.12, 0.18, 0.28)
        for name in SVG:
            root = ET.parse(HERE / name).getroot()
            group = root.find(".//svg:g[@id='grabado']", NS)
            self.assertIsNotNone(group, name)
            scale = float(re.search(r"scale\(([0-9.]+)\)", group.attrib["transform"]).group(1))
            paths = group.findall("svg:path", NS)
            effective = tuple(round(float(path.attrib["stroke-width"]) * scale, 3) for path in paths)
            self.assertEqual(effective, expected, name)
            self.assertEqual(tuple(path.attrib["data-effective-stroke"] for path in paths),
                             tuple(f"{value:.2f}" for value in expected), name)

    def test_lineas_estructurales_tienen_minimos_de_impresion(self):
        for name in SVG:
            root = ET.parse(HERE / name).getroot()
            contours = root.findall(".//svg:g[@data-role='curvas']", NS)
            self.assertEqual(len(contours), 2, name)
            self.assertGreaterEqual(float(contours[0].attrib["stroke-width"]), 0.16)
            self.assertGreaterEqual(float(contours[0].attrib["stroke-opacity"]), 0.35)
            self.assertGreaterEqual(float(contours[1].attrib["stroke-width"]), 0.30)
            self.assertGreaterEqual(float(contours[1].attrib["stroke-opacity"]), 0.60)
            frame = root.find(".//svg:rect[@data-role='marco']", NS)
            self.assertGreaterEqual(float(frame.attrib["stroke-width"]), 0.20)
            self.assertGreaterEqual(float(frame.attrib["stroke-opacity"]), 0.60)

    def test_paneles_de_reserva_cubren_texto_secundario_y_elevan_contraste(self):
        requirements = {
            "tarjeta-frente.svg": ("panel-contactos", (39.2, 49.0), 0.92, 4),
            "tarjeta-frente-vertical.svg": ("panel-contactos", (76.0, 89.5), 0.92, 3),
            "tarjeta-reverso.svg": ("panel-secundario", (28.0, 42.5), 0.94, 4),
        }
        for name, (panel_id, y_range, opacity, text_count) in requirements.items():
            root = ET.parse(HERE / name).getroot()
            panel = root.find(f".//svg:rect[@id='{panel_id}']", NS)
            self.assertIsNotNone(panel, name)
            self.assertEqual(panel.attrib["fill"], "#0B0C0D")
            self.assertGreaterEqual(float(panel.attrib["fill-opacity"]), opacity)
            panel_top = float(panel.attrib["y"])
            panel_bottom = panel_top + float(panel.attrib["height"])
            self.assertLessEqual(panel_top, y_range[0], name)
            self.assertGreaterEqual(panel_bottom, y_range[1], name)
            texts = root.findall(".//svg:text[@data-role='texto-secundario']", NS)
            self.assertGreaterEqual(len(texts), text_count, name)
            for text in texts:
                self.assertGreaterEqual(float(text.attrib.get("fill-opacity", "1")), 0.94, name)

    def test_tablero_de_revision_existe_y_referencia_las_tres_piezas(self):
        review = (HERE / "revision.html").read_text(encoding="utf-8")
        for name in SVG:
            self.assertIn(name, review)


if __name__ == "__main__":
    unittest.main()
