from pathlib import Path
import sys, subprocess, textwrap
from PIL import Image, ImageDraw, ImageFont
R=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(R/'tmp/video-deps'))
import imageio_ffmpeg
out=R/'tmp/video';out.mkdir(exist_ok=True)
font=lambda n,b=False:ImageFont.truetype('C:/Windows/Fonts/'+('segoeuib.ttf' if b else 'segoeui.ttf'),n)
scenes=[
('01-catalogo.png','1. Umbral TCG: una tienda local','Proyecto de Pablo Vázquez Uría. Este vídeo presenta un recorrido mediante capturas reales de la aplicación. La compra es simulada: no hay pagos ni envíos.',15),
('06-tarjetas.png','2. Buscar y filtrar el catálogo','El catálogo muestra productos, idiomas, precios y stock. El buscador permite localizar una expansión y los filtros permiten elegir entre aniversario, cajas y sobres japoneses.',15),
('02-producto.png','3. Consultar la ficha y elegir unidades','La ficha permite consultar precio y existencias, elegir una cantidad y añadirla al carrito. Comprar ahora confirma directamente ese producto. El servidor valida las unidades disponibles.',18),
('03-carrito.png','4. Revisar una compra con dos productos','En esta prueba añadimos dos lotes españoles de 34,90 euros y una caja MEGA Dream de 89,90 euros. Son tres unidades, dos productos distintos y un total de 159,70 euros.',18),
('03-carrito.png','5. Ajustar el carrito y confirmar','Los botones + y − cambian las unidades. Eliminar retira una línea. Al pulsar Confirmar pedido, Python comprueba el stock de todas las líneas y registra la compra en SQLite.',15),
('04-pedido.png','6. Un pedido, dos líneas, tres unidades','La confirmación muestra el pedido número 1 y el total de 159,70 euros. Se guarda un único pedido con dos líneas. El stock se descuenta dentro de la misma transacción; si falta stock, se revierte la compra.',20),
('05-contacto.png','7. Contacto y alcance del proyecto','El correo es ficticio y se indica en la página. Umbral TCG es una demostración académica local. Para convertirse en una tienda real necesitaría pagos, envíos, administración y seguridad de producción.',17),
]
listing=[]
for i,(file,title,caption,duration) in enumerate(scenes):
    im=Image.new('RGB',(1920,1080),'#eee8da'); d=ImageDraw.Draw(im)
    d.rectangle((0,0,1920,100),fill='#063d31')
    d.text((70,22),title,font=font(40,True),fill='#f8f3e8')
    shot=Image.open(R/'capturas_memoria'/file).convert('RGB');shot.thumbnail((1740,740))
    im.paste(shot,((1920-shot.width)//2,115+(740-shot.height)//2))
    d.rectangle((0,875,1920,1080),fill='#063d31')
    y=900
    for line in textwrap.wrap(caption,105):
        d.text((70,y),line,font=font(30),fill='#f8f3e8');y+=43
    d.text((1750,1035),f'{i+1} / {len(scenes)}',font=font(22),fill='#e8cc8b')
    frame=out/f'{i:02}.png';im.save(frame)
    listing.extend([f"file '{frame.as_posix()}'",f'duration {duration}'])
listing.append(f"file '{frame.as_posix()}'")
(out/'escenas.txt').write_text('\n'.join(listing),encoding='utf-8')
dest=R/'Paquete de entrega Umbral TCG/Documentación/Demo Umbral TCG.mp4'
subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(),'-y','-f','concat','-safe','0','-i',str(out/'escenas.txt'),'-vf','fps=10','-c:v','libx264','-preset','fast','-crf','20','-pix_fmt','yuv420p','-movflags','+faststart',str(dest)],check=True)
print(dest)
