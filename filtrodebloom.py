import math
import hashlib
import random
import string
from typing import Iterable

class BloomFilter:
    """Filtro de bloom con k óptimo calculado automáticamente"""

    def __init__(self, n: int, p: float = 0.01):
        """
        Parámetrosw
        n : int    Número esperado de elementos a insertar
        p : float  Tasa deseada de falsos positivos (0 < p < 1)
        """
        if not (0 < p < 1):
            raise ValueError("La probabilidad p debe estar en 0-1")
        if n <=0:
            raise ValueError("n debe ser un entero positivo")

        self.n = n
        self.p =p

        self.m = self._calcular_m(n, p)
        self.k = self._calcular_k(self.m, n)

        self.bit_array = bytearray(math.ceil(self.m / 8))
        self.count = 0

    @staticmethod
    def _calcular_m(n: int, p: float) -> int:
        """m = ⌈ -n · ln(p) / (ln 2)² ⌉"""
        m = -(n * math.log(p)) / (math.log(2) ** 2)
        return math.ceil(m)

    @staticmethod
    def _calcular_k(m: int, n: int) -> int:
        """k = ⌈(m/n) · ln 2 ⌉  (mínimo 1)"""
        k = (m / n) * math.log(2)
        return max(1, round(k))

    def fp_rate_teorica(self, insertados: int | None = None) -> float:
        """p_real = (1 - e^(-k·n/m))^k"""
        n = insertados if insertados is not None else self.count
        expo = -self.k * n / self.m
        return (1 - math.exp(expo)) ** self.k

    def _hashes(self, item: str) -> list[int]:
        """
        Genera k índkces en [0, m) usando doble hashing:
            h_i(x) = (h1(x) + i·h2(x)) mod m
        h1 y h2 se derivan de SHA-256 y MD5 respectivamente
        """
        encoded = item.encode("utf-8")
        h1 = int(hashlib.sha256(encoded).hexdigest(), 16)
        h2 = int(hashlib.md5(encoded).hexdigest(), 16)
        return [(h1 + i * h2) % self.m for i in range(self.k)]


    def _set_bit(self, pos: int) -> None:
        byte_idx, bit_idx = divmod(pos, 8)
        self.bit_array[byte_idx] |= (1 << bit_idx)

    def _get_bit(self, pos: int) -> bool:
        byte_idx, bit_idx = divmod(pos, 8)
        return bool(self.bit_array[byte_idx] & (1 << bit_idx))

    def add(self, item: str) -> None:
        """Inserta un elemento en el filtro"""
        for pos in self._hashes(item):
            self._set_bit(pos)
        self.count += 1

    def contains(self, item: str) -> bool:
        """
        Consulta si el elemento podría estar en el conjunto
        False → definitivamente NO está
        True  → probablemente SÍ (puede ser falso positivo)
        """
        return all(self._get_bit(pos) for pos in self._hashes(item))

    def info(self) -> str:
        bits_usados = sum(bin(b).count("1") for b in self.bit_array)
        ocupacion = bits_usados / self.m * 100
        return (
            f"\n{'='*50}\n"
            f"  PARÁMETROS DEL FILTRO DE BLOOM\n"
            f"{'='*50}\n"
            f"  n  (capacidad esperada)     : {self.n:>10,}\n"
            f"  p  (FP rate objetivo)       : {self.p:>10.4%}\n"
            f"  m  (bits del arreglo)       : {self.m:>10,}\n"
            f"  k  (funciones hash óptimas) : {self.k:>10}\n"
            f" Memoria usada                : {self.m/8/1024:>9.2f} KB\n"
            f"  Elementos insertados        : {self.count:>10,}\n"
            f"  Bits en 1                   : {bits_usados:>10,} ({ocupacion:.1f}%)\n"
            f"  FP rate teórica actual      : {self.fp_rate_teorica():>10.4%}\n"
            f"{'='*50}"
        )


def generar_palabras(cantidad: int, semilla: int = 42) -> list[str]:
    """Genera strings aleatorios únicos de longitud variable"""
    rng = random.Random(semilla)
    palabras = set()
    chars = string.ascii_lowercase + string.digits
    while len(palabras) < cantidad:
        largo = rng.randint(5, 15)
        palabras.add("".join(rng.choices(chars, k=largo)))
    return list(palabras)

def simular_falsos_positivos(
    n: int = 10_000,
    p_objetivo: float = 0.01,
    consultas_negativas: int = 50_000,
    pasos: int = 5,
) -> None:
    """
    Inserta elementos en distintas cargas (fracciones de n) y mide
    empíricamente la tasa de falsos positivos en cada punto

    Parámetros
    ----------
    n                  : capacidad esperada del filtro
    p_objetivo         : FP rate con la que se dimensiona el filtro
    consultas_negativas: cuántos elementos NO insertados se consultan
    pasos              : niveles de carga a evaluar
    """
    print("\n" + "="*70)
    print("  SIMULACIÓN DE FALSOS POSITIVOS - FILTRO DE BLOOM")
    print("="*70)

    bf = BloomFilter(n=n, p=p_objetivo)
    print(bf.info())

    total_palabras = n + consultas_negativas
    universo = generar_palabras(total_palabras, semilla=7)

    palabras_a_insertar = universo[:n]
    palabras_negativas  = universo[n: n + consultas_negativas]

    cargas = [int(n * (i + 1) / pasos) for i in range(pasos)]


    print(f"\n{'Carga':>8} | {'n insertados':>13} | {'FP teórica':>11} | "
        f"{'FP empírica':>11} | {'Diferencia':>11}")
    print("-" * 65)

    insertados_hasta_ahora = 0

    for carga_objetivo in cargas:

        while insertados_hasta_ahora < carga_objetivo:
            bf.add(palabras_a_insertar[insertados_hasta_ahora])
            insertados_hasta_ahora += 1

        fp_count = sum(1 for w in palabras_negativas if bf.contains(w))
        fp_empirica = fp_count / consultas_negativas
        fp_teorica  = bf.fp_rate_teorica(insertados_hasta_ahora)
        diferencia  = fp_empirica - fp_teorica
        pct_carga   = insertados_hasta_ahora / n * 100

        print(f"{pct_carga:>7.0f}% | {insertados_hasta_ahora:>13,} | "
            f"{fp_teorica:>10.4%} | {fp_empirica:>10.4%} | "
            f"{diferencia:>+10.4%}")

    print("="*70)
    print("\nVerificación de corrección (sin falsos negativos):")
    falsos_negativos = sum(
        1 for w in palabras_a_insertar[:insertados_hasta_ahora]
        if not bf.contains(w)
    )
    print(f"  Falsos negativos encontrados: {falsos_negativos}  "
        f"({'Correcto' if falsos_negativos == 0 else 'Error'})")

def comparar_configuraciones(n: int = 10_000) -> None:
    """
    Muestra cómo varían m, k y la memoria según la tasa de FP deseada
    """
    print("\n" + "="*70)
    print("  COMPARATIVA DE CONFIGURACIONES  (n = {:,})".format(n))
    print("="*70)
    print(f"{'p objetivo':>11} | {'m (bits)':>10} | {'k (hashes)':>11} | "
        f"{'Memoria':>10} | {'Ratio m/n':>10}")
    print("-" * 60)

    for p in [0.10, 0.05, 0.01, 0.001, 0.0001]:
        m = BloomFilter._calcular_m(n, p)
        k = BloomFilter._calcular_k(m, n)
        kb = m / 8 / 1024
        print(f"{p:>10.4%} | {m:>10,} | {k:>11} | {kb:>9.2f} KB | {m/n:>9.2f}")

    print("="*70)

if __name__ == "__main__":

    print("\n>>> Demo: insertar y consultar elementos")
    bf_demo = BloomFilter(n=100, p=0.05)
    for fruta in ["manzana", "pera", "uva", "mango", "kiwi"]:
        bf_demo.add(fruta)

    for item in ["manzana", "sandía", "perea", "melón"]:
        resultado = bf_demo.contains(item)
        etiqueta  = "POSIBLEMENTE SÍ" if resultado else "DEFINITIVAMENTE NO"
        print(f"  ¿'{item}'? → {etiqueta}")

    comparar_configuraciones(n=10_000)

    simular_falsos_positivos(
        n=10_000,
        p_objetivo=0.01,
        consultas_negativas=50_000,
        pasos=5,
    )