# doasq

Juego *bullet-hell* desarrollado en Python con `pygame-ce` en el que controlas un lápiz que dispara dígitos.

## Requisitos

- Python 3.11+
- `pygame-ce==2.5.8` (incluido en `requirements.txt`)

## Instalación y ejecución

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python src/main.py
```

## Estructura del proyecto

```text
src/
├── main.py              # Punto de entrada
├── assets/
│   ├── audios/          # Música y efectos
│   └── images/          # Sprites
├── behaviors/
│   ├── move_types/      # Patrones de movimiento
│   └── shot_types/      # Patrones de disparo
├── core/                # Bucle principal, estados, contexto/reloj, carga de assets, renderizado, audio, controles, configuración y spawns
└── entities/            # Entidades (jugador, enemigos, jefes y balas)
```

## Créditos

Algunos recursos gráficos y de audio proceden de terceros y, por tanto, mantienen sus propias licencias y no entran bajo la licencia del código:

- **Gráficos y sprites** (`src/assets/images/`):
  - `pencil.png` — [Lápiz de grafito](https://es.vecteezy.com/png/24097984-lapiz-de-grafito) por *Andres Ramos* en Vecteezy
  - `eraser.png` — [Borrador](https://es.vecteezy.com/png/89511987-rosado-azul-borrador-para-colegio-trabajar-caucho-borrador-herramienta-para-escritorio-oficina-lapiz-borrador-suministrar) por *Siam Ahmad* en Vecteezy
  - `pencil_sharpener.png` — [Black Pencil Sharpener](https://purepng.com/photo/671/objects-black-pencil-sharpener) por *Momo* en PurePNG
  - `background.png` — [Papel cuadrícula](https://es.vecteezy.com/png/76802473-blanco-blanco-sabana-de-grafico-papel-presentando-un-sutil-cuadricula-modelo-y-texturizado-superficie-ideal-para-diseno-educacion-o-creativo-proyectos) por *Khairil Alvin Gaffar* en Vecteezy
- **Música y efectos de sonido** (`src/assets/audios/`):
  - `bgm.mp3` — [クイズの部屋](https://opentracks.com/bgm/detail/15270) por *shimtone* en OpenTracks
  - Efectos de sonido (`shoot.mp3`, `enemy_hit.mp3`, `enemy_death.mp3`, `player_hurt.mp3`, `button_click.mp3`, `pause.mp3`, `victory.mp3`, `defeat.mp3`) — [OpenTracks](https://opentracks.com)
