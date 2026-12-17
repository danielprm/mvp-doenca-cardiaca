"""Cálculo de métricas de desempenho do modelo."""

import pandas as pd
from sklearn.metrics import accuracy_score, f1_score, precision_score, recall_score
from sklearn.pipeline import Pipeline


class Avaliador:
    """Avalia um modelo em um conjunto de teste."""

    @staticmethod
    def calcular_metricas(modelo: Pipeline, X: pd.DataFrame, y: pd.Series) -> dict[str, float]:
        """Devolve acurácia, precisão, recall e F1 (classe positiva = 1)."""
        previsoes = modelo.predict(X)
        return {
            "acuracia": accuracy_score(y, previsoes),
            "precisao": precision_score(y, previsoes),
            "recall": recall_score(y, previsoes),
            "f1": f1_score(y, previsoes),
        }
