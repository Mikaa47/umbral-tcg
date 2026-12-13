from pathlib import Path
from PIL import Image, ImageOps, ImageDraw
import sys

carpeta = Path(__file__).resolve().parents[1] / (sys.argv[1] if len(sys.argv) > 1 else "revision_memoria_v4")
paginas = sorted(carpeta.glob("page*.png"))
for inicio in range(0, len(paginas), 8):
    hoja = Image.new("RGB", (1400, 4 * 930), "#dddddd")
    dibujar = ImageDraw.Draw(hoja)
    for pos, ruta in enumerate(paginas[inicio:inicio + 8]):
        imagen = Image.open(ruta).convert("RGB")
        imagen.thumbnail((650, 860))
        x = (pos % 2) * 700 + 25
        y = (pos // 2) * 930 + 45
        hoja.paste(imagen, (x, y))
        dibujar.text((x, y - 25), f"Página {inicio + pos + 1}", fill="#111111")
    destino = carpeta / f"contacto-{inicio // 8 + 1}.png"
    hoja.save(destino)
    print(destino)
