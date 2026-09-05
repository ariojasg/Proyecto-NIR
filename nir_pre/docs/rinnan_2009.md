OBJECTIVE IN PRE-PROCESSING OF NIR SPECTRAL DATA: 
Remove physical phenomena in the spectra in order to improve the subsequent multicariative regression, classification model or exploratroy analysis.


Most widely used:
1.- Scatter-correction methods
2.- Spectral derivatives

[NOTE: BI-LINEAR MODELING]: PCA and Partial Least Squares 

When having particle size variations in NIR (which aims to measure chemical comp through absorption), the difference in particle size creates light scattering effects that ceated unwanted baseline shifts and non-linearities.

Basically, there needs to be as little as correlation as posible between the principal component of a PCA and the particle size (becuase if there is a correlation, the absorption depends on the particle size and not because of the chemical composition.)


GOAL OF PRE-PROC CAN BE ONE OF THREE:
-Improve a subsequent exploratoy analysis
-Improve a subsequent bi-linear calibration model (foce the data to obey Lambert-Beer's law)
-Improve a subsequent classification model

Lambert-Beer’s law is empirical for NIR/NIT and suggests a linear relationship between the absorbance of the spectra and the concentration(s) of the constituent(s):

A_lambda = -log10(T) = epsilon_lambda * l * c
Where,
A_lambda = Wavelength-dependennt absrobance
T = Light transmittance 
epsilon_lambda = Wavelength-dependent molar absorptivity 
l = Effective path length of the light through sample matrix
c = Concentration of the constitutent(s) of interest.

But its only for pure T shit. Analogy with trans. measurements is
A_lambda = -log10(R) = epsilon_lambda * l * c
Where,
R = Reflective det.

...
...
Efectos laterales y orden de aplicación: Advierte que las derivadas numéricas eliminan la deriva de la línea base, pero amplifican el ruido de alta frecuencia si no se aplican con un suavizado polinomial adecuado. Establece la regla práctica de corregir primero los efectos físicos de dispersión (por ejemplo, SNV) antes de calcular derivadas.

