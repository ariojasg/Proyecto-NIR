from pathlib import Path
import numpy as np
import pandas as pd
import scipy.io as sp_io
from scipy.signal import savgol_filter
from scipy.spatial.distance import cdist
from sklearn.base import BaseEstimator, TransformerMixin
from sklearn.cross_decomposition import PLSRegression
from sklearn.decomposition import PCA
from sklearn.metrics import mean_squared_error, r2_score
from sklearn.model_selection import KFold, cross_val_predict


def cargar_datos_mat(file_path=None):
    if file_path is None:
        BASE_DIR = Path(__file__).resolve().parent.parent
        file_path = BASE_DIR / "data" / "corn.mat"

    mat = sp_io.loadmat(str(file_path))

    # Extracción de matrices de datos
    raw_wv = mat["m5spec"]["data"][0, 0]  # Forma: (80, 700) -> Espectros
    raw_y = mat["propvals"]["data"][0, 0]  # Forma: (80, 4) -> Propiedades

    # Canales e intervalo de longitudes de onda
    n_features = raw_wv.shape[1]
    wavelengths = np.linspace(1100, 2500, n_features)

    # 1. DataFrame de espectros (columnas = longitudes de onda)
    df_espectros = pd.DataFrame(raw_wv, columns=wavelengths)

    # 2. DataFrame de propiedades químicas (Humedad, Aceite, Proteína, Almidón)
    n_props = raw_y.shape[1]
    nombres_prop = (
        ["humedad", "aceite", "proteina", "almidon"]
        if n_props == 4
        else [f"prop_{i+1}" for i in range(n_props)]
    )
    df_prop = pd.DataFrame(raw_y, columns=nombres_prop)

    # 3. Emparejamiento por filas (misma muestra)
    df_completo = pd.concat([df_espectros, df_prop], axis=1)

    return df_completo, wavelengths


def aplicar_snv(X):
    """Aplica la Normalización de Vector Estándar (SNV) a la matriz espectral."""
    X_vals = X.values if isinstance(X, pd.DataFrame) else X
    mean = np.mean(X_vals, axis=1, keepdims=True)
    std = np.std(X_vals, axis=1, keepdims=True)
    return (X_vals - mean) / std


def aplicar_savitzky_golay(X, window_length=11, polyorder=2, deriv=0):
    """Aplica el filtro de Savitzky-Golay a la matriz espectral."""
    X_vals = X.values if isinstance(X, pd.DataFrame) else np.array(X)

    #validar que ventana sea impar y menor que el numero de pts espectrales
    num_puntos = X_vals.shape[1]
    if window_length >= num_puntos:
         window_length = num_puntos - 1 if num_puntos % 2 == 0 else num_puntos - 2
    if window_length % 2 == 0:
        window_length += 1

    X_sg = savgol_filter(
     X_vals, window_length=window_length, polyorder=polyorder, deriv=deriv, axis=1  
    )

    if isinstance(X, pd.DataFrame):
     return pd.DataFrame(X_sg, columns=X.columns, index=X.index)

    return X_sg 


def aplicar_pca(X, n_components=0.99):
    """Aplica PCA a la matriz espectral y devuelve la matriz transformada."""
    X_vals = X.values if isinstance(X, pd.DataFrame) else X
    pca = PCA(n_components=n_components)
    X_pca = pca.fit_transform(X_vals)
    num_comps = X_pca.shape[1]
    cols = [f"PC{i+1}" for i in range(num_comps)]

    if isinstance(X, pd.DataFrame):
        df_pca = pd.DataFrame(X_pca, columns=cols, index=X.index)
        return df_pca, pca
    
    return X_pca, pca

def optimizar_componentes_plsr(X, Y, max_components=15, n_splits=10, random_state=42):
    X_vals = X.values if isinstance(X, (pd.DataFrame, pd.Series)) else X
    y_vals = Y.values if isinstance(X, (pd.DataFrame, pd.Series)) else Y
    max_possible = min(X_vals.shape[0]-1, X_vals.shape[1], max_components)
    cv = KFold(n_splits=n_splits, shuffle=True, random_state=random_state)
    resultados = []

    for n_comp in range(1, max_possible+1):
        pls = PLSRegression(n_components=n_comp)
        y_pred_cv = cross_val_predict(pls, X_vals, y_vals, cv=cv)
        rmsecv = np.sqrt(mean_squared_error(y_vals, y_pred_cv))
        r2_cv = r2_score(y_vals, y_pred_cv)
        resultados.append(
            {"n_componentes": n_comp, "RMSECV": rmsecv, "R2_CV": r2_cv}
        ) 

    df_resultados = pd.DataFrame(resultados)

    best_idx = df_resultados["RMSECV"].idxmin()
    best_n_comp = int(df_resultados.loc[best_idx, "n_componentes"])

    return df_resultados, best_n_comp


# ---------------------------------------------------------------------------
#  Clases scikit-learn (Para uso en Pipelines de modelado)
# ---------------------------------------------------------------------------

class SNVTransformer(BaseEstimator, TransformerMixin):
    def fit(self, X, y=None):
        self.is_fitted_ = True
        return self

    def transform(self, X):
        return aplicar_snv(X)


class SavitzkyGolayTransformer(BaseEstimator, TransformerMixin):
    def __init__(self, window_length=15, polyorder=2, deriv=2):
        self.window_length = window_length
        self.polyorder = polyorder
        self.deriv = deriv

    def fit(self, X, y=None):
        self.is_fitted_ = True
        return self

    def transform(self, X):
        return aplicar_savitzky_golay(
            X, 
            window_length= self.window_length,
            polyorder=self.polyorder, 
            deriv = self.deriv
        )
    