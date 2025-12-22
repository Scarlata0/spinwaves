"""Herramientas sencillas para representar la dispersión de ondas de espín.

El archivo ofrece funciones reutilizables para calcular las curvas de
magnones en cadenas unidimensionales ferromagnéticas y antiferromagnéticas,
así como una implementación de la ley de Bloch para la magnetización
espontánea. Incluye una interfaz de línea de comandos que permite generar y
almacenar gráficos rápidamente.
"""

from __future__ import annotations

import argparse
from dataclasses import dataclass
from math import cos, sin
from typing import Iterable, Sequence


def _get_matplotlib():
    import matplotlib

    matplotlib.use("Agg")

    import matplotlib.pyplot as plt

    return plt


def linspace(start: float, stop: float, num: int) -> list[float]:
    if num < 1:
        return []
    if num == 1:
        return [start]
    step = (stop - start) / (num - 1)
    return [start + step * i for i in range(num)]


@dataclass
class DispersionCurve:
    """Par de vectores con el número de onda y la energía de magnón."""

    q: Sequence[float]
    omega: Sequence[float]

    def plot(self, title: str, output: str | None = None, show: bool = False) -> None:
        plt = _get_matplotlib()
        fig, ax = plt.subplots()
        ax.plot(self.q, self.omega)
        ax.set_xlabel("q")
        ax.set_ylabel("ω(q)")
        ax.set_title(title)
        ax.grid(True)
        if output:
            fig.savefig(output, bbox_inches="tight")
        if show:
            plt.show()
        plt.close(fig)

    def preview(self, samples: int = 5) -> list[tuple[float, float]]:
        if not self.q:
            return []
        indices = [int(i) for i in linspace(0, len(self.q) - 1, min(samples, len(self.q)))]
        return [(float(self.q[i]), float(self.omega[i])) for i in indices]


def dispersion_ferromagnetic(J: float, S: float, a: float, q_max: float, samples: int = 1000) -> DispersionCurve:
    q = linspace(0.0, q_max, samples)
    omega = [(4 * J * S) * (1 - cos(value * a)) for value in q]
    return DispersionCurve(q=q, omega=omega)


def dispersion_ferromagnetic_long_wavelength(J: float, S: float, a: float, q_max: float, samples: int = 1000) -> DispersionCurve:
    q = linspace(0.0, q_max, samples)
    omega = [2 * J * S * a**2 * value**2 for value in q]
    return DispersionCurve(q=q, omega=omega)


def dispersion_antiferromagnetic(J: float, S: float, a: float, q_max: float, samples: int = 1000) -> DispersionCurve:
    q = linspace(0.0, q_max, samples)
    omega = [-4 * J * S * sin(value * a) for value in q]
    return DispersionCurve(q=q, omega=omega)


def dispersion_antiferromagnetic_long_wavelength(J: float, S: float, a: float, q_max: float, samples: int = 1000) -> DispersionCurve:
    q = linspace(0.0, q_max, samples)
    omega = [-4 * J * S * (value * a) for value in q]
    return DispersionCurve(q=q, omega=omega)


@dataclass
class MagnetizationCurve:
    """Relación M/Ms frente a T/Tc generada por la ley de Bloch."""

    reduced_temperature: Sequence[float]
    reduced_magnetization: Sequence[float]

    def plot(self, title: str, output: str | None = None, show: bool = False) -> None:
        plt = _get_matplotlib()
        fig, ax = plt.subplots()
        ax.plot(self.reduced_temperature, self.reduced_magnetization)
        ax.set_xlabel("T/Tc")
        ax.set_ylabel("M/Ms")
        ax.set_title(title)
        ax.grid(True)
        if output:
            fig.savefig(output, bbox_inches="tight")
        if show:
            plt.show()
        plt.close(fig)

    def preview(self, samples: int = 5) -> list[tuple[float, float]]:
        if not self.reduced_temperature:
            return []
        indices = [
            int(i) for i in linspace(0, len(self.reduced_temperature) - 1, min(samples, len(self.reduced_temperature)))
        ]
        return [(float(self.reduced_temperature[i]), float(self.reduced_magnetization[i])) for i in indices]


def bloch_law(Q: float, S: float, J: float, reduced_temperature_max: float, samples: int = 1000) -> MagnetizationCurve:
    reduced_temperature = linspace(0.0, reduced_temperature_max, samples)
    prefactor = 0.19 / (Q * S * (2 * J * S) ** (2 / 3))
    reduced_magnetization = [max(0.0, 1 - prefactor * value ** 1.5) for value in reduced_temperature]
    return MagnetizationCurve(
        reduced_temperature=reduced_temperature,
        reduced_magnetization=reduced_magnetization,
    )


def _add_dispersion_arguments(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("--J", type=float, default=0.5, help="Interacción de intercambio (J)")
    parser.add_argument("--S", type=float, default=0.5, help="Momento de espín (S)")
    parser.add_argument("--a", type=float, default=1.0, help="Constante de red (a)")
    parser.add_argument("--q-max", type=float, default=4.0, help="Valor máximo del número de onda")
    parser.add_argument("--samples", type=int, default=1000, help="Número de puntos en la curva")


def _add_plot_arguments(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("--output", type=str, help="Ruta para guardar la figura (PNG, PDF, etc.)")
    parser.add_argument("--show", action="store_true", help="Mostrar la figura en pantalla")


def _print_preview(title: str, rows: Iterable[tuple[float, float]]) -> None:
    print(title)
    for x, y in rows:
        print(f"  {x: .4f}\t{y: .4f}")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description=(
            "Calcula curvas de dispersión para magnones ferromagnéticos o "
            "antiferromagnéticos y la ley de Bloch de magnetización."
        )
    )
    subparsers = parser.add_subparsers(dest="mode", required=True)

    ferromag = subparsers.add_parser("ferro", help="Curva completa ferromagnética")
    _add_dispersion_arguments(ferromag)
    _add_plot_arguments(ferromag)

    ferro_aprox = subparsers.add_parser("ferro-aprox", help="Aproximación de onda larga ferromagnética")
    _add_dispersion_arguments(ferro_aprox)
    _add_plot_arguments(ferro_aprox)

    antiferro = subparsers.add_parser("antiferro", help="Curva completa antiferromagnética")
    _add_dispersion_arguments(antiferro)
    _add_plot_arguments(antiferro)

    antiferro_aprox = subparsers.add_parser("antiferro-aprox", help="Aproximación de onda larga antiferromagnética")
    _add_dispersion_arguments(antiferro_aprox)
    _add_plot_arguments(antiferro_aprox)

    bloch = subparsers.add_parser("bloch", help="Ley de Bloch para la magnetización")
    bloch.add_argument("--Q", type=float, default=1.0, help="Número de vecinos por celda (Q)")
    bloch.add_argument("--S", type=float, default=0.5, help="Momento de espín (S)")
    bloch.add_argument("--J", type=float, default=0.5, help="Interacción de intercambio (J)")
    bloch.add_argument("--t-max", type=float, default=1.5, help="Máximo de T/Tc")
    bloch.add_argument("--samples", type=int, default=1000, help="Número de puntos en la curva")
    _add_plot_arguments(bloch)

    return parser


def main(args: list[str] | None = None) -> None:
    parser = build_parser()
    parsed = parser.parse_args(args=args)

    if parsed.mode == "ferro":
        curve = dispersion_ferromagnetic(parsed.J, parsed.S, parsed.a, parsed.q_max, parsed.samples)
        title = "Dispersión ferromagnética"
    elif parsed.mode == "ferro-aprox":
        curve = dispersion_ferromagnetic_long_wavelength(parsed.J, parsed.S, parsed.a, parsed.q_max, parsed.samples)
        title = "Dispersión ferromagnética (onda larga)"
    elif parsed.mode == "antiferro":
        curve = dispersion_antiferromagnetic(parsed.J, parsed.S, parsed.a, parsed.q_max, parsed.samples)
        title = "Dispersión antiferromagnética"
    elif parsed.mode == "antiferro-aprox":
        curve = dispersion_antiferromagnetic_long_wavelength(parsed.J, parsed.S, parsed.a, parsed.q_max, parsed.samples)
        title = "Dispersión antiferromagnética (onda larga)"
    elif parsed.mode == "bloch":
        curve = bloch_law(parsed.Q, parsed.S, parsed.J, parsed.t_max, parsed.samples)
        title = "Ley de Bloch"
    else:
        raise ValueError(f"Modo desconocido: {parsed.mode}")

    output = getattr(parsed, "output", None)
    show = getattr(parsed, "show", False)
    if output or show:
        curve.plot(title=title, output=output, show=show)

    preview_title = f"Muestreo rápido: {title}"
    _print_preview(preview_title, curve.preview())


if __name__ == "__main__":
    main()
