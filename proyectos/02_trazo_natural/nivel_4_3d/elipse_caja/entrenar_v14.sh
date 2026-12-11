#!/bin/sh
# T15 intento 3: dos corridas de ~5 min de la mano v14 en el PROCESADOR, por el vigilante (tope de RAM 8 GB).
# Uso (desde la raíz): sh proyectos/02_trazo_natural/nivel_4_3d/elipse_caja/entrenar_v14.sh
D=proyectos/02_trazo_natural/nivel_4_3d/elipse_caja
for c in 1 2; do
  timeout 420 python -I herramientas/trazo_vigilante.py --max-ram-gb 8 --csv $D/cpu_entreno_v14_c$c.csv -- \
    python -I proyectos/02_trazo_natural/nivel_2_figuras/cpu.py herramientas/trazo_mano_v14.py entrenar --minutos 4.3 \
    > $D/salida_entreno_v14_c$c.txt 2>&1
  cp $D/mano_v14.pt $D/mano_v14_c$c.pt
  tail -4 $D/salida_entreno_v14_c$c.txt
done
