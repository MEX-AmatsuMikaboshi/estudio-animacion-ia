# T08 · Nivel 3, intento 3: mano v8 con el trazo suavizado — FALLIDO (el juez la reconoce MEJOR)

Fecha: 2026-11-28, 13:03–13:15 (Claude). Todo es propuesta; nada aprobado.

## Qué se probó

1. **Diagnóstico en el procesador** (`giro.py` → `giro.json`): la mano cambia de dirección entre un punto y el siguiente
   más que la persona (giro mediano 0,169 contra 0,123 rad) [MEDIDO]. Al suavizar los trazos de la mano, el juez
   **viejo** del examen 2 bajaba de 74,0 % a 60,7 % (redondeando a píxel) o a 50 % (sin redondear). Suavizar a las
   personas no cambiaba nada (control).
2. **Examen de verdad** (`preparar.py`, `examen.py`): la misma mano v8 c3 con las mismas personas del intento 2, pero
   cada trazo suavizado (filtro [1,2,1]/4 dos veces) antes de pasarlo a píxeles; juez **nuevo** desde cero.

## Resultado (examen, `medicion.json`)

| Medida | Intento 2 | **Intento 3** | Meta | Estado |
|---|---|---|---|---|
| Juez reentrenado (exactitud balanceada) | 74,2 % | **94,2 %** (IC 93,5–94,8) | ≤ 60 % | FALLIDA |
| Naturalidad (`trazo_naturalidad.py`) | 94,2 | 93,6 | ≥ 80 | APROBADA |
| Error de forma | 1,57 % | 1,42 % | ≤ 5 % | APROBADA |

**Conclusión:** suavizar solo engañaba al juez que no la conocía. Un juez reentrenado la reconoce mucho mejor: el
suavizado deja una huella nueva. Ejemplo claro de lo que pide la metodología: *un modelo que engaña a un juez malo no
es natural*. Camino descartado.

## Lo que sí se descubrió (`diagnostico.py`, `distancia_minima.py`) [MEDIDO]

En las personas de Quick, Draw! casi **no hay pasos de 1 a 4 píxeles** entre punto y punto (1,0 % de todos; el 0,9 %
de 0–1 px es casi todo el punto quieto del final); el paso más común es de 5–6 px (21 %). En la mano, los pasos de
menos de 5 px son el **30 %**. Eso parece una costumbre del **aparato que grabó** (no guarda un punto nuevo hasta que
la punta avanzó unos 5 px) [SIN VERIFICAR en la documentación de Quick, Draw!; es lo que se ve en los datos], no de la
mano humana. Quitar los puntos muy juntos de la mano bajaba el juez viejo a 65,8 %. Eso se prueba en el intento 4.

## Archivos y comandos (desde la raíz)

- `giro.py`, `diagnostico.py`, `distancia_minima.py` (CPU): `python -I proyectos/02_trazo_natural/nivel_2_figuras/cpu.py <script>`
  (`diagnostico.py` corre con `python -I` directo).
- `preparar.py`, `examen.py entrenar [--continuar]` (GPU con el vigilante), `examen.py evaluar` (CPU).
- Salidas: `giro.json`, `diagnostico.json`, `distancia_minima.json`, `medicion.json`, `salida_*.txt`, `gpu_juez*.csv`
  (64 °C y 147 W máx.), hojas PNG. El juez se cerró con 0xC0000409 después de guardar (normal).
