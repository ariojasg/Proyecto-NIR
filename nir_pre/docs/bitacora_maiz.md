OBJETIVO PARTICULAR:
Construir un modelo capaz de predecir un parámetro químico clave (TBD) utilizanda unicamente la matriz espectral de absorbancia

Para hacer eso, se saca otra finalidad secundaria. Esta finalidad es identificar muestras defectuosas



QUÉ HAY?
Tenemos tres tipos de datos:
-Matriz de funcionalidades (X): Columnas con longitudes de inda de abs.
-Variable Objetivo (Y): Propiedades fisicoquímicas
-Metadatos y filtros: 
-- Outlier
-- N-Distance Actual (x)
-- Sample Tray
Instrument Serial Number


QUÉ COSAS SE TIENEN QUE ASUMIR?
Hay ruido y variaciones físicas de disp. de luz producidas por formas irregulares.

PRIMERA ITERACIÓN DE PIPELINE:
1.- Cargar y separar datos
2.- Limpieza y filtrado
3.- Clase Personalizada de pre-proc.
4.- Modelo de regresión
5.- Validación y métricas de desempeño


TIPOS DE PRE-PROC ESPECTRAL QUE RESPONDEN A DIFERENTES COMPORTAMIENTOS
1.- Variaciones de trayectoria óptica (Scatter)
Dos granos pueden tener misma quimica pero se ve diferente (más arriba u más inclinado, pero mismo patrón). Esto es por diferencias físicas. Esto se arregla con:

SNV (Standard Normal Variate): Centra y escala cada espectro individualmente con resp. a su propia media y desv. est. 

MSC (Multiplicative Scatter Correction): Ajusta linealmente cada espectr contra un espectro medio de referencia mediante una reg. de min cuad. para corregir pendiente y sesgo.


2.- Solapamiento de bandas
Muchas bandas se solapan (varias long. de onda miden cosas distintas). Esto se arregla con;

Primera y segunda derivadas: Miren el cambio chiquito que pasa entre ciertas bandas que no se notarían así nomás. Esos cambios delimitan la longitud de onda de cada enlace químico.

Savitzky-Golay: Elimina picos random de sensores (que si no se eliminan se amplían y se hacen pasar por lecturas de longitudes de onda). Esto se hace tomando una ventana de puntos adyacentes (como 11 o 15 pts) y ajusta un polinomio de grado bajo mediante minimos cuadrados sobre esa ventana. Este polinomio "atraviesa" por el medio del ruido random y suaviza todo manteniendo la trayectoria suave de la banda química.


3.- Colinealidad y escala de variables 
Demasiadas columnas cercanas entre una y otra dicen lo mismo. Esto jode lin. reg. shit. Esto se mide viendo qué tan cerca está la matriz de ser singular (imposible de invertir) Esto se arregla con:

Mean Centering: Le restas el promedio de las muestras de un componente a la lectura total del componente. Esto quita diferencias chafas y solo ve diferencias reales.

PCA: Crea "super-columnas" que ya no repiten.


Estos Pre-proc SON INVASIVOS. Si no verificas que los datos tienen estos "sintomas", aplicar estos métodos resultarán en efectos negativos.



MODELO A ELEGIR: Partial Least Squares Regresion (PLSR)
Modelo supervisado que se basa en encontrar la relación de X y Y con nuevo set de datos variables no correlacionadas llamadas "componentes latentes".



METRICAS DE EVALUACIÓN DE MODELO

RMSECV: 
Se expresa en las mismas unidades físicas de la propiedad química.
Indica el margen de error promedio del espectrómetro. 

R^2 (R^2Cv / R^2p):
Mide qué porcentaje de la variabilidad química real de la muestra es capturado por la respuesta NIR

Sirve para comparar la capacidad predicitiva del sensor entre distintas propiedades

Ratio of Performance to Deviation (RPD):
Se calcula dividiendo desv. est. de propiedad química entre error de predicción (RMSECV)

Arriba de 1.5: Confiable



RESULTADOS FINALES:

MUY BIEN TODO. COSAS SOSPECHOZAS QUE SE DESMINTIERON:

1.- Alta correlación entre proteína y almidón: Como el maíz en su mayoría está hecho de proteína y almidón, si uno sube, otro baja. El modelo del almidón se basa de la variación indirecta del agua y proteína para predecir almidón (por eso mucho peso en 1556nm).

2.- Los RPDs son muy relativos, pero se ve que en realidad cruda, el modelo de aceite y humedad hacen menos errores (RMSECV)

3.- Ningún ratio entre CV/Cal salió arrib DE 1.5. Esto indica que no hay sobreajustes en nada.




