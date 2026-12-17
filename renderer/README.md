# Renderizador de Shorts del canal

Estética fija del canal: fondo azul marino con rayas diagonales, titulares amarillos (Poppins Bold) con
subrayado azul, pastilla azul arriba, tarjeta crema que se escribe letra a letra, partículas amarillas,
barra de progreso amarilla arriba y cinta amarilla con texto en movimiento abajo. Vertical 1080x1920, 30 fps.

## Uso

1. Genera una narración WAV por escena (Speko, voz `b4b8e2af-6139-466e-a93a-30c20d2e1fc5`, es-MX,
   proveedor `cartesia:sonic-3.5`).
2. Escribe `spec.json` (formato en la cabecera de `build_short.py`).
3. `python3 build_short.py spec.json` → crea el vídeo y `<nombre>_control.png` con un fotograma por escena.

Iconos disponibles (`icons.py`): door, door_eyes, key, footsteps, campfire, eyes, porthole, warning,
torii, headphones, trophy, bubble.

Fotos: `"size": 1.0` (1000x750) solo para la foto estrella del vídeo; el resto `0.75` (por defecto).
Requisitos: Python 3 con Pillow y ffmpeg.
