# Transporte de gases calientes en sala ISO 9705

**Informe de avance de la fase 1 · 19 de diciembre de 2026 · Corte a las 13:28, hora de Madrid.**

El proyecto busca reducir el coste de predecir la temperatura, el movimiento de los gases, el hollín y las especies químicas en un incendio de recinto. Hemos construido un prototipo tridimensional de densidad variable y una serie de simulaciones de referencia con Fire Dynamics Simulator (FDS) 6.11.2. Esta fase aísla el transporte térmico con una fuente de potencia conocida.

## Estado de las simulaciones de referencia

| Caso | Celdas totales | Tiempo físico | Estado al corte |
|---|---|---|---|
| Prueba de 20 cm | 9 600 | 3 s | Diagnóstico de arranque |
| Malla de 20 cm | 9 600 | 120 s | Auditoría superada |
| Malla de 10 cm | 76 800 | 120 s | Auditoría superada |
| Malla de 5 cm | 614 400 | 120 s | Auditoría superada |

**Hallazgo principal.** Entre 90 y 120 s, al pasar de 20 a 10 cm la temperatura media de la sala disminuye 8,07 °C. Al pasar de 10 a 5 cm disminuye otros 4,65 °C. La diferencia se reduce, pero sigue siendo relevante. La velocidad en la parte alta de la puerta cambia de forma no monótona.

## Qué respalda la evidencia

Los ensayos independientes reproducen el orden de precisión esperado en dos problemas sencillos. La presión converge con orden próximo a dos y el transporte de cantidad de movimiento con orden próximo a uno. En la prueba térmica de 3 s, el prototipo presenta un error de 1,72 °C en la temperatura media de la sala respecto a FDS, calculado como raíz del error cuadrático medio (RMS).

## Qué queda por demostrar

La comparación de 3 s solo caracteriza el arranque. Falta comparar la evolución completa del prototipo y el intercambio por la puerta, medir el rendimiento en condiciones equivalentes y contrastar los resultados con experimentos. Todavía no hay evidencia de precisión para concentraciones reales de hollín o gases tóxicos.

**Decisión de fase.** Las tres mallas superan la auditoría de la fuente. La sensibilidad de las velocidades impide afirmar convergencia global. El modelo sigue en investigación y no debe utilizarse para dimensionar medidas de seguridad contra incendios.

---
# Hipótesis físicas y numéricas

## Geometría y condiciones de contorno

La sala idealizada mide 3,6 × 2,4 × 2,4 m y contiene 20,736 m³ de aire. Los muros tienen 0,20 m de espesor. La única puerta mide 0,8 × 2 m y está centrada en la pared x = 3,6 m, entre y = 0,8 y 1,6 m. El techo permanece cerrado. El aire parte de 20 °C, sin ventilación mecánica ni viento impuesto.

FDS incluye un dominio de 6 × 4 × 3,2 m con aire exterior y caras laterales y superior abiertas. Las mallas contienen 2 592, 20 736 y 165 888 celdas interiores. Las paredes son adiabáticas y la radiación está desactivada. No se representa el almacenamiento térmico de paredes ni las pérdidas radiativas. La geometría se comprobó en los ficheros de entrada. Queda pendiente su inspección visual en Smokeview.

## Fuente térmica

Una superficie de 0,4 × 0,4 m en el centro del suelo ocupa x = 1,6–2,0 m e y = 1,0–1,4 m. El flujo convectivo prescrito sube linealmente de cero a 625 kW/m² en 1 s y se mantiene constante. La potencia es 100 kW y la energía teórica a 120 s es 100 × (120 − 0,5) = 11 950 kJ. El parche ocupa 2 × 2, 4 × 4 y 8 × 8 caras según la malla.

Los casos térmicos carecen de combustión, generación de hollín y consumo de oxígeno. El generador permite estudiar propano y una abertura en el techo de 0,4 × 0,4 m. Son variantes sin ejecutar. Los rendimientos ilustrativos de hollín y CO, 0,01 y 0,005 kg/kg de combustible, requieren justificación experimental.

## Hipótesis del prototipo

El prototipo utiliza solo las 18 × 12 × 12 celdas interiores de 20 cm. Impone velocidad normal nula en los sólidos, presión de perturbación nula en la puerta y aire ambiente con cantidad de movimiento de entrada prescrita nula. El calor se reparte en las cuatro celdas inferiores centrales. Estas aproximaciones pueden modificar el arrastre de aire y el intercambio exterior.

Se supone flujo de bajo Mach, presión termodinámica constante y gas de composición fija. Se toman T₀ = 293,15 K, ρ₀ = 1,204 kg/m³, cₚ = 1 005 J/(kg K) y g = 9,81 m/s². El hollín y el CO se transportan como trazadores pasivos. Se omiten difusión molecular, cierre turbulento explícito, reacciones, radiación, sedimentación y deposición de partículas.

## Hipótesis de trabajo que deben contrastarse

Se investiga si una malla gruesa reproduce la estratificación y el intercambio por la puerta con suficiente precisión para ahorrar tiempo de cálculo. También se evaluará si el transporte pasivo describe el movimiento de especies diluidas una vez especificada su emisión. Las pruebas actuales no determinan el error admisible para cada aplicación.

---
# Resultados de FDS y sensibilidad a la malla

## Temperatura media de la sala · 120 s

![Temperatura media de la sala para las tres mallas](temperaturas.svg)

El gráfico usa los registros de temperatura media volumétrica interpolados cada 0,25 s. Se limita al tramo común. Para la tabla se han integrado por trapecios las series originales entre 90 y 120 s con interpolación en los extremos. La ventana permite comparar datos disponibles sin presuponer un régimen estacionario.

| Malla | Sala, °C | Eje a 2,2 m, °C | u a 0,3 m, m/s | u a 1,8 m, m/s |
|---|---|---|---|---|
| 20 cm | 132,07 | 164,69 | −1,271 | +1,464 |
| 10 cm | 124,01 | 162,51 | −1,249 | +0,916 |
| 5 cm | 119,36 | 164,89 | −1,169 | +1,189 |

Las velocidades se miden en x = 3,5 m e y = 1,2 m, a 10 cm de la puerta. El signo negativo indica entrada por la parte baja y el positivo, salida por la alta. Los sensores puntuales no permiten calcular el caudal másico integrado. La temperatura del eje a 2,2 m tampoco cambia de forma monótona.

## Resultados finales disponibles y coste

| Malla | Pasos | T media a 120 s | Tiempo de pared | CPU según FDS |
|---|---|---|---|---|
| 20 cm | 3 282 | 132,54 °C | 21 min 07 s | 223 s |
| 10 cm | 8 651 | 124,11 °C | 3 h 44 min 51 s | 2 860 s |
| 5 cm | 24 867 | 118,78 °C | 13 h 02 min 05 s | 46 126 s |

Las ejecuciones usaron un hilo en sim1. La de 20 cm tenía un límite del 20 % de un núcleo. Se retiró ese límite durante la de 10 cm. La de 5 cm pasó de prioridad ociosa a prioridad normal con nice 19 a los 14,43 s simulados. La carga ajena y estos cambios impiden inferir una aceleración fiable a partir del tiempo de pared.

---
# Cómo se verificó el prototipo

## Ecuaciones y discretización

La relación ρT = ρ₀T₀ vincula temperatura y densidad. Una potencia por unidad de volumen q produce expansión S = q/(ρ₀cₚT₀). La flotabilidad añade g(ρ₀/ρf − 1) a la aceleración vertical, donde ρf es la media de densidades adyacentes. La proyección resuelve por gradientes conjugados la ecuación de presión de coeficiente variable.

**−div[(Δt/ρf) grad p] = S − div u*     ·     u = u* − (Δt/ρf) grad p**

Los volúmenes finitos actualizan ρ y ρY mediante el flujo de masa de la celda de aguas arriba. Y es una fracción másica. La cantidad de movimiento utiliza el mismo flujo multiplicado por la velocidad donante. La energía sensible por volumen cₚT₀(ρ₀ − ρ) se deriva de la densidad. Su balance está ligado al de masa y a la restricción de divergencia.

## Pruebas independientes

| Prueba | Configuración y resultado |
|---|---|
| Escalar periódico | 8³, 16³ y 32³. Error L1 de 0,03093 a 0,01060. Masa conservada. |
| Presión analítica | 6³, 12³ y 24³. Error RMS de 0,00768 a 0,000475. Órdenes 2,01 y 2,00. |
| Momento periódico | 18 casos, seis sentidos y tres mallas. Órdenes 0,945 y 0,971. |
| Reposo, 1 s | Sin deriva de velocidad ni temperatura. |
| Bolsa caliente, 1 s | Exceso de 80 K. Centroide del hollín de 0,600 a 0,910 m. |
| Penacho, 1 s | Velocidad vertical máxima de 2,813 m/s. |
| Chorro de techo, 3 s | Velocidad horizontal máxima local de 1,761 m/s a 10 ms y 1,754 a 5 ms. |
| Puerta, un paso | 40 caras. Entrada y salida de 0,01938 m³/s. Residuo de masa de 1,96 × 10⁻¹⁸ kg. |

En la bolsa se inicializaron fracciones de 0,001 de hollín y 0,002 de CO. En la prueba de puerta, la mayor densidad de entrada explica la ganancia de masa. El balance de momento cubre solo la advección posterior a la proyección.

En el chorro de 3 s a 10 ms, el máximo número de Courant de salida fue 0,259 y el máximo residuo de divergencia fue 1,47 × 10⁻¹⁰ s⁻¹. Los residuos finales de masa y energía fueron 4,05 × 10⁻¹³ kg y −4,61 × 10⁻⁷ J. Los controles detienen el cálculo si el número de Courant alcanza uno, si aparecen densidades no positivas o si los balances superan 10⁻¹⁰ kg o 0,001 J.

## Error detectado y corrección

Promediar repetidamente las velocidades de cara introducía difusión artificial. Al reducir el paso de 10 a 5 ms, el error RMS frente a FDS subía de 5,65 a 11,36 °C. Interpolar solo los incrementos de velocidad lo redujo a 1,719 y 1,714 °C. A los 3 s se obtuvieron 34,60 y 34,59 °C frente a 32,11 °C en FDS. El sesgo de las 13 muestras fue +1,55 °C a 10 ms. El coste fue 1,17 y 2,27 s de pared, con dominios y salidas distintos de FDS.

---
# Auditoría térmica y próximos pasos

## Por qué cambió el resultado de la auditoría

A los 0,99937 s, FDS registró 95,87 kW frente a los 99,94 kW instantáneos. Comparar ambos valores produjo una discrepancia aparente del 4,07 %. FDS pondera los pasos por su duración. Al reproducir ese promedio se recuperaron los 24 intervalos comunes con la prueba corta. Se mantuvieron los límites del 0,5 % para la rampa y del 1 % para la energía.

Se estimó la energía del calentador multiplicando la lectura de una sonda por 0,16 m², suponiendo flujo uniforme y corrigiendo el signo. Q_COND incluye otras superficies sólidas y abiertas. Para cada tasa media se sumó su producto por la duración del intervalo. El residuo global se calculó como la integral de Q_TOTAL menos la de Q_ENTH.

| Magnitud | 20 cm · 120 s | 10 cm · 120 s | 5 cm · 120 s |
|---|---|---|---|
| Energía estimada del calentador | 11 956,40 kJ | 11 952,64 kJ | 11 951,08 kJ |
| Error frente a 11 950 kJ | +0,0536 % | +0,0221 % | +0,0090 % |
| Máximo error de rampa | 0,0090 % | 0,0096 % | 0,0099 % |
| Integral de Q_COND | 11 916,46 kJ | 11 919,00 kJ | 11 919,20 kJ |
| Residuo global / energía aportada | 21,45 kJ / 0,179 % | 11,82 kJ / 0,099 % | 4,53 kJ / 0,038 % |

La prueba de 3 s aportó 256,40 kJ frente a 250 kJ teóricos. El exceso del 2,56 % concuerda con la integración discreta del arranque y supera el límite del 1 %. Se conserva como diagnóstico. El residuo global requiere una comprobación independiente con inventarios volumétricos.

## Secuencia de trabajo prevista

1. Comparar la variabilidad de los perfiles en varias ventanas temporales. Estimar la incertidumbre de malla y documentar las variables sin convergencia clara.
2. Repetir el arranque con pasos menores. Medir flujos de masa y entalpía en toda la puerta, evaluar el dominio exterior e incluir los impulsos de presión y flotabilidad en el balance de momento.
3. Verificar los trazadores con soluciones conocidas y comparar el prototipo durante 120 s. Medir error, coste de CPU y memoria con condiciones de ejecución equivalentes.
4. Definir combustibles, rendimientos y criterios de aceptación con datos experimentales. Mantener la ventilación fija al estudiar la combustión. Validar por separado temperatura, flujo y concentraciones.

**Trazabilidad.** Datos originales en examples/smoke_test y runs/idle01 a idle03. Auditorías en results/audit01, runs/idle02 y runs/idle03. Ensayos en results/v3, pressure01, momentum01 y door01 bajo results. Método de integración en FDS 6.11.2, Source/dump.f90, líneas 9889–10045. Registro detallado en PROGRESS.md.
