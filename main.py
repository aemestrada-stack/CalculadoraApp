import ast
import json
import operator
import os

from kivy.core.window import Window
from kivy.metrics import dp
from kivy.uix.gridlayout import GridLayout
from kivy.uix.screenmanager import ScreenManager, SlideTransition
from kivy.uix.scrollview import ScrollView
from kivy.utils import platform
from kivymd.app import MDApp
from kivymd.uix.boxlayout import MDBoxLayout
from kivymd.uix.button import MDRaisedButton
from kivymd.uix.label import MDLabel
from kivymd.uix.list import MDList, TwoLineListItem
from kivymd.uix.screen import MDScreen
from kivymd.uix.toolbar import MDTopAppBar

if platform not in ("android", "ios"):
    Window.size = (380, 720)  # solo para probar en la PC

OPERADORES = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.USub: operator.neg,
    ast.UAdd: operator.pos,
}


def evaluar(expresion):
    """Evalua una expresion matematica de forma segura (sin eval)."""

    def _ev(nodo):
        if isinstance(nodo, ast.Expression):
            return _ev(nodo.body)
        if isinstance(nodo, ast.Constant) and isinstance(nodo.value, (int, float)):
            return nodo.value
        if isinstance(nodo, ast.BinOp) and type(nodo.op) in OPERADORES:
            return OPERADORES[type(nodo.op)](_ev(nodo.left), _ev(nodo.right))
        if isinstance(nodo, ast.UnaryOp) and type(nodo.op) in OPERADORES:
            return OPERADORES[type(nodo.op)](_ev(nodo.operand))
        raise ValueError("Expresion no valida")

    limpia = (
        expresion.replace("×", "*")
        .replace("÷", "/")
        .replace("−", "-")
        .replace("%", "/100")
    )
    return _ev(ast.parse(limpia, mode="eval"))


def formatear(valor):
    if isinstance(valor, float) and valor.is_integer():
        valor = int(valor)
    if isinstance(valor, float):
        return f"{valor:.10g}"
    return str(valor)


class Calculadora(MDApp):
    MAX_HISTORIAL = 100

    def build(self):
        self.title = "Calculadora"
        self.theme_cls.theme_style = "Dark"
        self.theme_cls.primary_palette = "Orange"

        self.expr = ""
        self.recien_calculado = False
        self.historial = self.cargar_historial()

        self.sm = ScreenManager(transition=SlideTransition())
        self.sm.add_widget(self.pantalla_calculadora())
        self.sm.add_widget(self.pantalla_historial())
        return self.sm

    # ---------- Pantalla calculadora ----------
    def pantalla_calculadora(self):
        pantalla = MDScreen(name="calc")
        raiz = MDBoxLayout(orientation="vertical")

        barra = MDTopAppBar(
            title="Calculadora",
            right_action_items=[["history", lambda x: self.mostrar_historial()]],
        )
        raiz.add_widget(barra)

        visor = MDBoxLayout(
            orientation="vertical", size_hint_y=0.25, padding=dp(16), spacing=dp(4)
        )
        self.lbl_previo = MDLabel(
            text="", halign="right", font_style="Subtitle1", theme_text_color="Hint"
        )
        self.lbl_display = MDLabel(text="0", halign="right", font_style="H3")
        visor.add_widget(self.lbl_previo)
        visor.add_widget(self.lbl_display)
        raiz.add_widget(visor)

        teclas = [
            ["C", "⌫", "%", "÷"],
            ["7", "8", "9", "×"],
            ["4", "5", "6", "−"],
            ["1", "2", "3", "+"],
            ["00", "0", ".", "="],
        ]
        rejilla = GridLayout(
            cols=4, spacing=dp(8), padding=dp(12), size_hint_y=0.65
        )
        for fila in teclas:
            for t in fila:
                boton = MDRaisedButton(
                    text=t,
                    font_size="26sp",
                    size_hint=(1, 1),
                    md_bg_color=self.color_tecla(t),
                    on_release=lambda b, t=t: self.presionar(t),
                )
                rejilla.add_widget(boton)
        raiz.add_widget(rejilla)

        pantalla.add_widget(raiz)
        return pantalla

    def color_tecla(self, t):
        if t == "=":
            return (1, 0.6, 0, 1)
        if t in ("÷", "×", "−", "+", "%"):
            return (0.35, 0.25, 0.1, 1)
        if t in ("C", "⌫"):
            return (0.5, 0.15, 0.15, 1)
        return (0.2, 0.2, 0.2, 1)

    def presionar(self, t):
        operadores = ("÷", "×", "−", "+", "%")

        if t == "C":
            self.expr = ""
            self.lbl_previo.text = ""
        elif t == "⌫":
            self.expr = self.expr[:-1]
        elif t == "=":
            self.calcular()
            return
        else:
            # Si acaba de calcular y escribe un numero, empieza de nuevo
            if self.recien_calculado and t not in operadores:
                self.expr = ""
            self.recien_calculado = False
            # Evita dos operadores seguidos: reemplaza el anterior
            if t in operadores and self.expr and self.expr[-1] in operadores:
                self.expr = self.expr[:-1]
            if t in operadores and not self.expr and t != "−":
                return
            self.expr += t

        self.lbl_display.text = self.expr or "0"

    def calcular(self):
        if not self.expr:
            return
        try:
            resultado = formatear(evaluar(self.expr))
        except ZeroDivisionError:
            self.lbl_previo.text = self.expr
            self.lbl_display.text = "No se puede dividir entre 0"
            self.expr = ""
            return
        except Exception:
            self.lbl_previo.text = self.expr
            self.lbl_display.text = "Error"
            self.expr = ""
            return

        self.historial.insert(0, {"expr": self.expr, "res": resultado})
        del self.historial[self.MAX_HISTORIAL:]
        self.guardar_historial()

        self.lbl_previo.text = f"{self.expr} ="
        self.lbl_display.text = resultado
        self.expr = resultado
        self.recien_calculado = True

    # ---------- Pantalla historial ----------
    def pantalla_historial(self):
        pantalla = MDScreen(name="historial")
        raiz = MDBoxLayout(orientation="vertical")

        barra = MDTopAppBar(
            title="Historial",
            left_action_items=[["arrow-left", lambda x: self.volver()]],
            right_action_items=[["delete", lambda x: self.borrar_historial()]],
        )
        raiz.add_widget(barra)

        scroll = ScrollView()
        self.lista = MDList()
        scroll.add_widget(self.lista)
        raiz.add_widget(scroll)

        pantalla.add_widget(raiz)
        return pantalla

    def refrescar_lista(self):
        self.lista.clear_widgets()
        if not self.historial:
            self.lista.add_widget(
                TwoLineListItem(text="Sin operaciones todavia", secondary_text="")
            )
            return
        for item in self.historial:
            self.lista.add_widget(
                TwoLineListItem(
                    text=item["res"],
                    secondary_text=f'{item["expr"]} =',
                    on_release=lambda x, r=item["res"]: self.usar_resultado(r),
                )
            )

    def mostrar_historial(self):
        self.refrescar_lista()
        self.sm.transition.direction = "left"
        self.sm.current = "historial"

    def volver(self):
        self.sm.transition.direction = "right"
        self.sm.current = "calc"

    def usar_resultado(self, resultado):
        self.expr = resultado
        self.recien_calculado = True
        self.lbl_display.text = resultado
        self.volver()

    def borrar_historial(self):
        self.historial = []
        self.guardar_historial()
        self.refrescar_lista()

    # ---------- Guardado ----------
    def ruta_historial(self):
        return os.path.join(self.user_data_dir, "historial.json")

    def cargar_historial(self):
        try:
            with open(self.ruta_historial(), "r", encoding="utf-8") as f:
                datos = json.load(f)
            return datos if isinstance(datos, list) else []
        except Exception:
            return []

    def guardar_historial(self):
        try:
            os.makedirs(self.user_data_dir, exist_ok=True)
            with open(self.ruta_historial(), "w", encoding="utf-8") as f:
                json.dump(self.historial, f, ensure_ascii=False)
        except Exception:
            pass


if __name__ == "__main__":
    Calculadora().run()
