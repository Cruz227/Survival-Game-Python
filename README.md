# Archer's Adventures

Un juego de accion y defensa desarrollado en Python con la libreria Pygame. Controla a un arquero en un bosque mistico, elimina hordas de esqueletos que vienen de ambos lados y sobrevive a oleadas cada vez mas intensas dentro de un coliseo limitado.

## Caracteristicas Principales
* Mundo Dinamico (Survival Arena): Una camara inteligente persigue al jugador a traves de una arena que mide multiples pantallas de longitud, con limites fisicos para mantener la sensacion de supervivencia acorralada.
* Sistema de Municion Limitada: Tu carcaj empieza con un numero finito de flechas. Debes recuperar las flechas caidas que queden en el suelo o las que suelten los enemigos derrotados.
* Combos y Dinamismo Visual: Enlaza eliminaciones consecutivas para acumular tu contador de combo, acompañado de efectos visuales como animaciones de particulas al destruir esqueletos y vibracion de pantalla (Screen Shake) para dar impacto.
* Mejoras y Objetos: Algunos enemigos pueden soltar mejoras raras para incrementar la capacidad total de tu carcaj temporalmente o aparecer con auras rojas, denotando mas peligro y recompensas extra.
* Deteccion de Precision: Colisiones pixel a pixel mediante mascaras para una experiencia justa.
* Dificultad Dinamica: Cada 10 enemigos derrotados el nivel aumenta y la frecuencia de generacion de los monstruos se acelera.

## Estructura del Proyecto
```
Proyecto_Python/
|-- assets/                  # Recursos graficos y de audio
|   |-- img/
|   |   |-- Arrow/           # Sprites de las flechas y sus fisicas
|   |   |-- Enemy/           # Sprites de Esqueletos
|   |   |-- Menu/            # Botones de la Interfaz
|   |   |-- parallax/        # Capas de fondo con paralaje y terreno interactivo
|   |   |-- sprites_player/  # Sprites completos del Arquero
|-- src/                     # Codigo Fuente
|   |-- main.py              # Bucle principal, camara, generacion procedural del terreno y control de colisiones
|   |-- sprites.py           # Clases Player, SkeletonEnemy, Arrow, Particulas y Mejoras
|   |-- background.py        # Gestion de desplazamiento del fondo y generacion de suelos
|   |-- ui.py                # Componentes interactivos del Menu
|   |-- game_functions.py    # Logica de dibujo de textos y carga de spritesheets
|   |-- settings.py          # Variables globales
|-- README.md
```

## Como Jugar
1. Ejecuta el archivo principal desde tu consola de comandos:
   ```bash
   python src/main.py
   ```
2. Controles de Juego:
   * Flechas Izquierda / Derecha: Caminar hacia adelante o atras en la arena.
   * Espacio / Flecha Arriba: Saltar sobre la plataforma.
   * V: Disparar Flecha (Si tienes en el inventario).
   * P: Pausar el juego.
   * ESC: Salir.

## Mecanicas de Derrota y Puntuacion
* Puntaje: Se basa puramente en enemigos derrotados, combos acumulados y el tiempo resistido.
* Progresion: Al subir de nivel, los enemigos seran mas abrumadores. Ten cuidado de no quedarte arrinconado contra los limites geograficos del mundo.
* Danio: Recibiras golpes de los esqueletos por contacto (con diferentes grados de afectacion segun el rango del enemigo). Una barra sobre ti evaluara tu vitalidad restante.
* Estadisticas Finales: Al no resistir el asedio y morir, veras tu tiempo aguantado en segundos y tus eliminaciones totales.
