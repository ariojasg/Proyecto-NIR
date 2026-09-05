from pathlib import Path
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.cross_decomposition import PLSRegression
from sklearn.metrics import mean_squared_error, r2_score
from sklearn.model_selection import cross_val_predict
from sklearn.pipeline import Pipeline

from src.procesamiento import (
    SavitzkyGolayTransformer,
    SNVTransformer,
    cargar_datos_mat,
)

def ejecutar_analisis_espectral():
    # 1: Cargar y definir rutas
    data_path = Path(__file__).resolve().parent / "data" / "corn.mat"
    df_complete, _ = cargar_datos_mat(data_path)

    cols_quimicas = ["humedad", "aceite", "proteina", "almidon"]
    X = df_complete.drop(columns=cols_quimicas)

    # 2: Recorte espectral
    wavelengths = np.array([float (c) for c in X.columns])
    mask_trim = (wavelengths >= 1150) & (wavelengths <= 2450)
    X_trimmed = X.loc[:, mask_trim]
    wavelengths_trimmed = wavelengths[mask_trim]

    # 3: Pipeline de todo (1 deriv + 5 val lat, pls)
    pipeline_pls = Pipeline(
        [
            ("snv", SNVTransformer()),
            ("sg", SavitzkyGolayTransformer(window_length=10, polyorder=2, deriv=1)),
            ("pls", PLSRegression(n_components=5)),
        ]
    )

    resultados = []
    fig_pred, axes_pred = plt.subplots(2, 2, figsize=(11, 9))
    fig_coef, axes_coef = plt.subplots(4, 1, figsize=(11, 10), sharex=True)

    axes_pred = axes_pred.flatten()
    colores = ["teal", "crimson", "darkorange", "purple"]

    print("=== EJECUTANDO MODELADO MULTIVARIABLE PLSR (5 LVs) ===")

    for i, prop in enumerate(cols_quimicas):
        y = df_complete[prop].values.ravel()

        #Cross Val n=10
        y_pred_cv = cross_val_predict(
            pipeline_pls, X_trimmed, y, cv=10).ravel()
        rmsecv = float(np.sqrt(mean_squared_error(y, y_pred_cv)))
        r2_cv = float(r2_score(y, y_pred_cv))
        rpd = float(np.std(y) / rmsecv)

        #Sacar coeficientes
        pipeline_pls.fit(X_trimmed, y)
        y_pred_cal = pipeline_pls.predict(X_trimmed).ravel()
        rmsec = float(np.sqrt(mean_squared_error(y, y_pred_cal)))

        coefs = pipeline_pls.named_steps["pls"].coef_.ravel()
        top_idx = np.argsort(np.abs(coefs))[-3:][::-1]
        top_wv = wavelengths_trimmed[top_idx]
        top_wv_str = ". ".join([f"{int(wv)}nm" for wv in top_wv])

        resultados.append({
            "Propiedad": prop.capitalize(),
            "Std(Y)": round(float(np.std(y)), 3),
            "RMSEC": round(rmsec, 4),
            "RMSECV": round(rmsecv, 4),
            "Ratio CV/Cal": round(rmsecv / rmsec, 2),
            "R²_CV": round(r2_cv, 3),
            "RPD": round(rpd, 2),
            "Picos Max |β|": top_wv_str,
                })

        # Subplot 1: Referencia vs Predicho
        ax_p = axes_pred[i]
        ax_p.scatter(y, y_pred_cv, color=colores[i], alpha=0.7, edgecolors="k")
        ax_p.plot([y.min(), y.max()], [y.min(), y.max()], "r--", lw=1.5)
        ax_p.set_title(
            f"{prop.capitalize()} | RMSECV: {rmsecv:.3f} | R²: {r2_cv:.3f} | RPD: {rpd:.2f}"
        )
        ax_p.set_xlabel("Valor Real (%)")
        ax_p.set_ylabel("Predicción CV (%)")
        ax_p.grid(True, alpha=0.3)

        # Subplot 2: Filtros Espectrales (Pesos Beta)
        ax_c = axes_coef[i]
        ax_c.plot(
            wavelengths_trimmed,
            coefs,
            color=colores[i],
            lw=1.5,
            label=f"Filtro β: {prop.capitalize()}",
        )
        ax_c.axhline(0, color="black", linestyle="--", alpha=0.5)
        ax_c.set_ylabel("Peso β")
        ax_c.grid(True, alpha=0.3)
        ax_c.legend(loc="upper right")

    axes_coef[-1].set_xlabel("Longitud de Onda (nm)")

    fig_pred.suptitle(
        "Ajuste de Calibración Cruzada por Propiedad", fontsize=13
    )
    fig_pred.tight_layout()

    fig_coef.suptitle(
        "Filtros Espectrales (Coeficientes PLS) por Propiedad Química",
        fontsize=13,
    )
    fig_coef.tight_layout()

    # Impresión de Tabla Consolidada
    df_resumen = pd.DataFrame(resultados)
    print("\n" + df_resumen.to_string(index=False))

    plt.show()


if __name__ == "__main__":
    ejecutar_analisis_espectral()