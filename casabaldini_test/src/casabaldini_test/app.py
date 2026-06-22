"""
Test: networking + immagine singola da rete su Android con Toga/Briefcase
"""

import httpx
import toga
from toga.style import Pack
from toga.style.pack import COLUMN

API_SLIDER = "https://json.casabaldini.eu/api/v1/slider"
IMG_BASE = "https://json.casabaldini.eu/static/img"


class CasaBaldiniTest(toga.App):
    def startup(self):
        main_box = toga.Box(style=Pack(direction=COLUMN, margin=20))

        self.status_label = toga.Label(
            "CARICAMENTO IN CORSO...",
            style=Pack(margin_bottom=10, font_size=16, color="orange"),
        )
        main_box.add(self.status_label)

        self.image_view = toga.ImageView(style=Pack(width=300, height=200, margin_bottom=10))
        main_box.add(self.image_view)

        self.results_box = toga.Box(style=Pack(direction=COLUMN))
        main_box.add(self.results_box)

        scroll_container = toga.ScrollContainer(content=main_box)

        self.main_window = toga.MainWindow(title=self.formal_name)
        self.main_window.content = scroll_container
        self.main_window.show()

    async def on_running(self):
        print("ON_RUNNING CHIAMATO!")
        self.status_label.text = "on_running chiamato"
        await self.carica_dati()

    async def carica_dati(self):
        print("CARICA_DATI INIZIATO!")
        try:
            self.status_label.text = "Scarico lista dati..."
            async with httpx.AsyncClient(timeout=15.0) as client:
                response = await client.get(API_SLIDER)
                response.raise_for_status()
                data = response.json()

            self.status_label.text = f"DATI OK: {len(data)} elementi. Carico immagine..."

            primo = data[0]
            img_name = primo.get("img")
            img_url = f"{IMG_BASE}/index/{img_name}"

            self.status_label.text = f"Scarico immagine da: {img_url}"

            async with httpx.AsyncClient(timeout=15.0) as client:
                img_response = await client.get(img_url)
                img_response.raise_for_status()
                img_bytes = img_response.content

            self.status_label.text = f"Immagine scaricata: {len(img_bytes)} bytes. Creo widget..."

            self.image_view.image = toga.Image(data=img_bytes)

            self.status_label.text = f"SUCCESSO TOTALE! Dati: {len(data)} - Immagine: {img_name}"
            self.status_label.style.color = "green"

            for item in data:
                titolo = item.get("titolo", "???")
                label = toga.Label(titolo, style=Pack(margin_bottom=5))
                self.results_box.add(label)

        except Exception as e:
            self.status_label.text = f"ERRORE: {type(e).__name__}: {e}"
            self.status_label.style.color = "red"


def main():
    return CasaBaldiniTest()