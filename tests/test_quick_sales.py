"""Exercise the real Streamlit sales flow with an entirely simulated database."""
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch
import unittest

import streamlit as st
from streamlit.testing.v1 import AppTest

from quick_sales import companion_label, families, options, shortcuts


APP = Path(__file__).resolve().parents[1] / "app.py"
PRODUCTS = {
    "Café grande": {"tipo":"unidades","rinde":1,"precios":{"Unidad":2700},"ingredientes":{"Harina (kg)":0.01}},
    "Budín de naranja": {"tipo":"porciones","rinde":8,"precios":{"Porción":1000,"Entero":12000},"ingredientes":{"Harina (kg)":0.8}},
    "Brownie": {"tipo":"porciones","rinde":8,"precios":{"Porción":2100},"ingredientes":{"Harina (kg)":0.8}},
}

class FakeDB:
    def __init__(self):
        self.writes = []
        self.reads = 0
        self.preferences = None
    def table(self, name):
        if name == "caja_atajos":
            if self.preferences is None:
                raise RuntimeError("Tabla ausente")
            return self.preferences
        assert name == "ventas", name
        return self
    def insert(self, row):
        self.writes.append(row)
        return self
    def select(self, *args, **kwargs):
        self.reads += 1
        return self
    def execute(self):
        return SimpleNamespace(data=[], count=0)

class QuickSalesTests(unittest.TestCase):
    def test_options(self):
        prices = options(PRODUCTS | {"Inactivo":{"precios":{"Unidad":0, "Otro":"NaN"}}})
        self.assertEqual(shortcuts(prices), [("Café grande","Unidad"),("Budín de naranja","Entero")])
        self.assertEqual(list(families(prices)), ["Entero","Porción"])
        self.assertEqual(families(prices)["Porción"], {"Budín de naranja":"Porción"})
        self.assertEqual(companion_label("Unidad",2,"Budín de naranja","Porción").split(" + ")[0], "Unidad")

    def test_private_sales_form_with_fake_data(self):
        fake = FakeDB()
        auth = SimpleNamespace(is_logged_in=True,email="test@example.invalid")
        src = APP.read_text(encoding="utf-8").replace("email_usuario not in usuarios_autorizados_normalizados", 'email_usuario != "test@example.invalid"')
        def rows(_,table,*args):
            if table == "insumos":
                return [{"nombre":"Harina (kg)","precio":1000}]
            if table == "productos":
                catalog = PRODUCTS | {
                    "Café chico": PRODUCTS["Café grande"],
                    "Budín de limón": PRODUCTS["Brownie"],
                }
                return [{"nombre":n,**v} for n,v in catalog.items()]
            raise AssertionError(table)
        with patch.object(st, "user", auth), patch.object(st, "secrets", {"SUPABASE_URL":"mock","SUPABASE_KEY":"mock"}), patch("supabase.create_client", return_value=fake), patch("data_access.fetch_all_rows",side_effect=rows):
            at = AppTest.from_string(src,default_timeout=30).run()
            self.assertFalse(at.exception, at.exception)
            def button(label):
                return next(b for b in at.button if b.label == label)
            def widget(widgets,label):
                return next(w for w in widgets if w.label == label)
            self.assertEqual(fake.reads,0)
            widget(at.toggle,"Mostrar historial de ventas").set_value(True).run()
            self.assertEqual(fake.reads,1)
            widget(at.toggle,"Mostrar historial de ventas").set_value(False).run()
            def fast_save():
                return next(b for b in at.button if b.label.startswith("Guardar venta ·"))
            widget(at.toggle, "Administrar atajos").set_value(True).run()
            self.assertTrue(any("configuración compartida" in w.value for w in at.warning))
            self.assertFalse(any(b.label == "Guardar atajos compartidos" for b in at.button))
            widget(at.toggle, "Administrar atajos").set_value(False).run()
            tiles = [b.label for b in at.button if (b.key or "").startswith(("caja_frecuente_", "caja_familia_"))]
            self.assertEqual(tiles, ["Café grande", "Café chico", "Budines"])
            button("Budines").click().run()
            widget(at.selectbox, "Gusto del budín").select("Budín de naranja").run()
            self.assertEqual(widget(at.radio, "Presentación").value, "Entero")
            widget(at.radio, "Presentación").set_value("Porción").run()
            button("+").click().run()
            self.assertIn("2.000", fast_save().label)
            widget(at.selectbox, "Gusto del budín").select("Budín de limón").run()
            self.assertEqual(widget(at.radio, "Presentación").options, ["Porción"])
            self.assertIn("2.100", fast_save().label)
            fast_save().click().run()
            self.assertEqual((fake.writes[-1]["producto"], fake.writes[-1]["tipo_venta"]),
                             ("Budín de limón", "Porción"))
            self.assertFalse(any(b.key == "caja_movil_guardar" for b in at.button))
            button("Café grande").click().run()
            self.assertFalse(at.exception, at.exception)
            one_cafe = fast_save().label
            self.assertTrue(button("−").proto.disabled)
            self.assertIn("2.700", one_cafe)
            button("+").click().run()
            self.assertIn("5.400",fast_save().label)
            button("−").click().run()
            self.assertEqual(fast_save().label,one_cafe)
            fast_save().click().run()
            self.assertFalse(at.exception, at.exception)
            self.assertEqual(len(fake.writes),2)
            self.assertEqual(fake.writes[-1]["monto_total"],2700)
            self.assertEqual(fake.writes[-1]["costo_total"],10)
            self.assertFalse(any(b.label.startswith("Guardar venta ·") for b in at.button))
            widget(at.toggle,"Buscar o ver todos los productos").set_value(True).run()
            widget(at.text_input,"Buscar producto por nombre").set_value("BUDIN naranja").run()
            button("Budín de naranja · Entero").click().run()
            self.assertIn("12.000",fast_save().label)
            button("Cambiar a porción").click().run()
            self.assertIn("1.000",fast_save().label)
            fast_save().click().run()
            self.assertEqual(fake.writes[-1]["tipo_venta"],"Porción")
            widget(at.toggle,"Venta con más opciones (gustos, fecha, descuento o promo)").set_value(True).run()
            widget(at.radio,"Cómo elegir el producto").set_value("Budines por gusto").run()
            self.assertEqual(widget(at.radio,"Presentación del budín").value,"Entero")
            widget(at.selectbox,"Gusto").select("Budín de naranja").run()
            self.assertIn("12.000",widget(at.metric,"Total cobrado").value)
            widget(at.radio,"Presentación del budín").set_value("Porción").run()
            self.assertIn("1.000",widget(at.metric,"Total cobrado").value)
            widget(at.radio,"Cómo elegir el producto").set_value("Buscar producto").run()
            widget(at.selectbox,"Buscar en todo el catálogo").select("Brownie").run()
            self.assertIn("2.100",widget(at.metric,"Total cobrado").value)
            widget(at.checkbox,"Sumar otro producto al cobro").check().run()
            self.assertTrue(button("Guardar venta").proto.disabled)
            widget(at.selectbox,"Producto adicional").select("Café grande").run()
            widget(at.checkbox,"Editar total (descuento o precio de promo)").check().run()
            widget(at.number_input,"Precio total cobrado ($)").set_value(4300.0).run()
            self.assertIn("4.300",widget(at.metric,"Total cobrado").value)
            button("Guardar venta").click().run()
            self.assertFalse(at.exception, at.exception)
            self.assertEqual(len(fake.writes),4)
            row = fake.writes[-1]
            self.assertEqual(row["monto_total"],4300)
            self.assertEqual(row["costo_total"],110)
            self.assertIn("Café grande",row["tipo_venta"])
            self.assertFalse(widget(at.checkbox,"Sumar otro producto al cobro").value)
            self.assertEqual(fake.reads,1)

            from unittest.mock import MagicMock
            prefs = fake.preferences = MagicMock()
            read = prefs.select.return_value.eq.return_value.execute
            read.return_value = SimpleNamespace(data=[])
            desired = ["familia:budines", "producto:Café chico"]
            def insert_pref(row):
                self.assertEqual(row, {"id": 1, "revision": 1, "atajos": desired})
                read.return_value = SimpleNamespace(data=[row])
                return SimpleNamespace(execute=lambda: SimpleNamespace(data=[row]))
            prefs.insert.side_effect = insert_pref
            widget(at.toggle, "Administrar atajos").set_value(True).run()
            at.multiselect(key="caja_editor_lista").set_value(desired).run()
            button("Guardar atajos compartidos").click().run()
            self.assertFalse(at.exception, at.exception)
            self.assertEqual([b.label for b in at.button if (b.key or "").startswith(
                ("caja_familia_", "caja_frecuente_"))], ["Budines", "Café chico"])
            read.return_value = SimpleNamespace(data=[{"revision": 2, "atajos": []}])
            at.run()
            self.assertTrue(button("Guardar atajos compartidos").proto.disabled)
            read.return_value = SimpleNamespace(data=[{"revision": 3, "atajos": desired * 2}])
            at.run()
            self.assertTrue(any("configuración compartida" in w.value for w in at.warning))
            self.assertTrue(any(b.label == "Café grande" for b in at.button))

if __name__ == "__main__":
    unittest.main()
