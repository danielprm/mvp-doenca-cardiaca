"""Predição a partir de dados crus de um paciente."""

import numpy as np
import pandas as pd
from sklearn.pipeline import Pipeline

COLUNAS = [
    "Age", "Sex", "ChestPainType", "RestingBP", "Cholesterol", "FastingBS",
    "RestingECG", "MaxHR", "ExerciseAngina", "Oldpeak", "ST_Slope",
]


class Preditor:
    """Monta o DataFrame esperado pelo Pipeline e executa a predição."""

    def __init__(self, modelo: Pipeline) -> None:
        self._modelo = modelo

    def prever(self, paciente: dict) -> int:
        """Devolve 0 (normal) ou 1 (doença cardíaca).

        Valores nulos viram NaN (nunca 0), pois o pipeline imputa a mediana.
        """
        linha = {c: np.nan if paciente.get(c) is None else paciente[c] for c in COLUNAS}
        entrada = pd.DataFrame([linha], columns=COLUNAS)
        return int(self._modelo.predict(entrada)[0])
