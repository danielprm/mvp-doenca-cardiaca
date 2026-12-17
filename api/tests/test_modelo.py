"""Testes do modelo e da API.

Os testes de métrica funcionam como um "portão de qualidade": se um modelo
pior for colocado em api/model/arquivos/, algum teste falha e ele não deve
ser implantado.
"""

import os

import numpy as np
import pandas as pd
import pytest

from model import Avaliador, Carregador, Preditor
from model.carregador import SHA256_ESPERADO

# --- Requisitos de desempenho -------------------------------------------------
# O enunciado pede que o próprio aluno estabeleça os requisitos de desempenho.
# Os limites abaixo foram escolhidos com base no resultado do modelo no conjunto
# de teste do notebook (acurácia 0,870; precisão 0,861; recall 0,912; F1 0,886),
# deixando uma pequena margem abaixo desses valores.

# Acurácia: o modelo atual obtém 0,870; exigimos 0,85 (margem de 0,02).
ACURACIA_MINIMA = 0.85
# Recall: a métrica mais importante, pois um falso negativo manda um doente para
# casa sem tratamento. O modelo obtém 0,912; exigimos 0,85.
RECALL_MINIMO = 0.85
# Precisão: falsos positivos geram exames extras, um custo menor. O modelo
# obtém 0,861; exigimos 0,80.
PRECISAO_MINIMA = 0.80
# F1: equilíbrio entre precisão e recall. O modelo obtém 0,886; exigimos 0,85.
F1_MINIMO = 0.85

PACIENTE_VALIDO = {
    "Age": 54, "Sex": "M", "ChestPainType": "ASY", "RestingBP": 140,
    "Cholesterol": 239, "FastingBS": 0, "RestingECG": "Normal", "MaxHR": 160,
    "ExerciseAngina": "N", "Oldpeak": 1.2, "ST_Slope": "Flat",
}


@pytest.fixture(scope="module")
def modelo():
    # Sem verificar o hash: queremos avaliar o desempenho de um modelo novo
    # antes de aprovar o seu hash (ver test_hash_do_modelo_aprovado).
    return Carregador(verificar_hash=False).carregar_modelo()


@pytest.fixture(scope="module")
def metricas(modelo):
    X, y = Carregador.carregar_dados_teste()
    return Avaliador.calcular_metricas(modelo, X, y)


@pytest.fixture(scope="module")
def client():
    # O app verifica o hash na importação; aqui aceitamos o hash do arquivo
    # atual para que os testes de rota não dependam da aprovação do hash.
    anterior = os.environ.get("MODELO_SHA256")
    os.environ["MODELO_SHA256"] = Carregador.calcular_sha256_modelo()
    try:
        import app as modulo_app
        yield modulo_app.app.test_client()
    finally:
        if anterior is None:
            os.environ.pop("MODELO_SHA256", None)
        else:
            os.environ["MODELO_SHA256"] = anterior


def test_acuracia(metricas):
    assert metricas["acuracia"] >= ACURACIA_MINIMA, (
        f"Acurácia {metricas['acuracia']:.3f} abaixo do mínimo {ACURACIA_MINIMA}"
    )


def test_recall(metricas):
    assert metricas["recall"] >= RECALL_MINIMO, (
        f"Recall {metricas['recall']:.3f} abaixo do mínimo {RECALL_MINIMO}"
    )


def test_precisao(metricas):
    assert metricas["precisao"] >= PRECISAO_MINIMA, (
        f"Precisão {metricas['precisao']:.3f} abaixo do mínimo {PRECISAO_MINIMA}"
    )


def test_f1(metricas):
    assert metricas["f1"] >= F1_MINIMO, (
        f"F1 {metricas['f1']:.3f} abaixo do mínimo {F1_MINIMO}"
    )


def test_modelo_aceita_nan_em_colesterol_e_pressao(modelo):
    paciente = {**PACIENTE_VALIDO, "Cholesterol": None, "RestingBP": None}
    classe = Preditor(modelo).prever(paciente)
    assert classe in (0, 1)


def test_modelo_aceita_nan_direto_no_dataframe(modelo):
    X, _ = Carregador.carregar_dados_teste()
    X = X.head(5).copy()
    X["Cholesterol"] = np.nan
    X["RestingBP"] = np.nan
    assert set(modelo.predict(X)) <= {0, 1}


def test_hash_do_modelo_aprovado():
    """Lembrete: o hash no código deve ser atualizado ao trocar o modelo."""
    assert Carregador.calcular_sha256_modelo() == SHA256_ESPERADO, (
        "O modelo mudou. Se os testes de métrica passaram, atualize "
        "SHA256_ESPERADO em model/carregador.py."
    )


def test_rota_predicao_valida(client):
    resposta = client.post("/predicao", json=PACIENTE_VALIDO)
    assert resposta.status_code == 200
    corpo = resposta.get_json()
    assert corpo["classe"] in (0, 1)
    assert corpo["diagnostico"] in ("Normal", "Doença cardíaca")


def test_rota_predicao_aceita_campos_opcionais_nulos(client):
    paciente = {**PACIENTE_VALIDO, "Cholesterol": None, "RestingBP": None}
    assert client.post("/predicao", json=paciente).status_code == 200


def test_rota_predicao_invalida(client):
    resposta = client.post("/predicao", json={**PACIENTE_VALIDO, "Sex": "X"})
    assert resposta.status_code == 422
