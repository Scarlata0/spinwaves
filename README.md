# Simulación de la relación de dispersión para ondas de spín ferromagnéticas y antiferromagnéticas

[![Abrir en Binder](https://mybinder.org/badge_logo.svg)](https://mybinder.org/v2/gh/Scarla0/spinwaves/main?labpath=SpinWave-1D.ipynb)

## Script de línea de comandos

Además del notebook, el repositorio incluye `spinwaves.py`, un pequeño script en
Python para obtener curvas de dispersión y magnetización desde la terminal.
El backend gráfico se configura automáticamente en modo "Agg" para que pueda
usarse en entornos sin servidor gráfico.

Para crear gráficos se necesita tener instalada la dependencia opcional
`matplotlib`. Si no está disponible, los comandos seguirán imprimiendo los
valores numéricos pero no podrán guardar imágenes.

### Uso básico

```bash
# Dispersión ferromagnética completa
python spinwaves.py ferro --J 0.5 --S 0.5 --a 1.0 --q-max 4 --output ferro.png

# Aproximación de onda larga antiferromagnética
python spinwaves.py antiferro-aprox --J 0.5 --S 0.5 --a 1.0 --q-max 4

# Ley de Bloch (opcionalmente guarda la figura)
python spinwaves.py bloch --Q 1 --S 0.5 --J 0.5 --t-max 1.5 --output bloch.png
```

Cada comando imprime un muestreo representativo de los valores calculados y, si
se indica `--output`, genera un fichero de imagen con la gráfica.
