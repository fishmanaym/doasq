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
  - Efectos de sonido:
    - `shoot.mp3` — [Sonido de Disparo SF (SE2) / Título original SF系射撃音(SE2)](https://opentracks.com/es/se/detail/25) por *Greenfield* en OpenTracks
    - `enemy_hit.mp3` — [Parálisis, Entumecimiento / Título original 麻痺・しびれ](https://opentracks.com/es/se/detail/23) por *MATSU* en OpenTracks
    - `enemy_death.mp3` — [Sonido de Nave del Jugador Destruida / Título original 自機ロスト音](https://opentracks.com/es/se/detail/295) por *MATSU* en OpenTracks
    - `player_hurt.mp3` — [Retumbo / Título original 地響き](https://opentracks.com/es/se/detail/246) por *ミルアージュ* en OpenTracks
    - `button_click.mp3` — [Sonido de toque / Título original タップ音](https://opentracks.com/es/se/detail/1457) por *NaruIDEA* en OpenTracks
    - `pause.mp3` — [Sonido de botón de juego / Título original ゲームのボタン音](https://opentracks.com/es/se/detail/1384) por *NaruIDEA* en OpenTracks
    - `victory.mp3` — [¡Descubrimiento! ¡Éxito! Sonido Alegre / Título original 発見！成功！な嬉しい音](https://opentracks.com/es/se/detail/1463) por *NaruIDEA* en OpenTracks
    - `defeat.mp3` — [Cuando Estás Abatido / Título original しょんぼりした時](https://opentracks.com/es/se/detail/9) por *MATSU* en OpenTracks
