##  Creadores

* **Santiago Gallego Lopez** - *santiagogallego457@gmail.com* - *2463142*
* **Mauricio Jimenez David** - *maurojimenes821@gmail.com* - *2651031*

# Filtro de Bloom: Optimización Matemática y Simulación

Una implementación funcional y optimizada de un Filtro de Bloom en Python. Este proyecto aplica criterios matemáticos para la configuración automática de sus parámetros y evalúa su rendimiento mediante simulaciones de falsos positivos.

## Características Principales

* **Cálculo Automático de Parámetros óptimos:** El sistema determina el tamaño ideal del arreglo de bits (`m`) y el número óptimo de funciones hash (`k`) basándose en la capacidad esperada (`n`) y la probabilidad de error deseada (`p`).
* **Implementación Eficiente:** Utiliza un `bytearray` con manipulación de bits nativa y emplea la técnica de "doble hashing" (combinando SHA-256 y MD5) para generar múltiples índices independientes de forma rápida.
* **Entorno de Simulación:** Incluye herramientas de diagnóstico que insertan datos a diferentes niveles de carga y comparan la tasa de falsos positivos teórica con la empírica real.

## Fundamento Matemático

El núcleo del filtro se dimensiona utilizando los siguientes criterios vistos en clase:

* **Tamaño del arreglo de bits (m):** `m = ⌈ -n · ln(p) / (ln 2)² ⌉`
* **Número óptimo de funciones hash (k):** `k = ⌈ (m / n) · ln 2 ⌉`
* **Probabilidad real teórica (P):** `P = (1 - e^(-k · n / m))^k`

## Requisitos

* **Python 3.7+**
* No requiere instalación de dependencias de terceros. 

## Uso y Ejecución

Para ejecutar la demostración interactiva, la comparativa de configuraciones y la simulación de falsos positivos, simplemente ejecuta el script desde tu terminal:

bash
python filtrodebloom.py


Al ejecutarlo, la consola mostrará:
1. Pruebas de inserción y consulta básicas.
2. Una tabla comparando cómo varía la memoria y las funciones hash al cambiar la tasa de error esperada (`p`).
3. Una simulación de carga progresiva validando la precisión del filtro en tiempo real.