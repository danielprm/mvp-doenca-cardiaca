"""Carregamento do modelo embarcado e dos dados de teste."""

import hashlib
import logging
import os
import pickle
from pathlib import Path

import pandas as pd
from sklearn.pipeline import Pipeline

logger = logging.getLogger(__name__)

PASTA_ARQUIVOS = Path(__file__).resolve().parent / "arquivos"
CAMINHO_MODELO = PASTA_ARQUIVOS / "modelo_doenca_cardiaca.pkl"
CAMINHO_DADOS_TESTE = PASTA_ARQUIVOS / "dados_teste.csv"

# SHA-256 do .pkl aprovado. Pode ser sobrescrito pela variável de ambiente
# MODELO_SHA256. Ao substituir o modelo por um novo (já aprovado no PyTest),
# atualize este valor.
SHA256_ESPERADO = "b83324cd5674e0dd115f4ad875671cca1e08f1fa4f59ac713c2986656826b2db"

COLUNA_ALVO = "HeartDisease"


class ModeloAdulteradoError(RuntimeError):
    """O hash do arquivo do modelo não confere com o esperado."""


class Carregador:
    """Carrega o modelo (uma única vez) e os dados de teste.

    Só lê arquivos locais do projeto: nunca recebe caminhos de requisições.
    """

    def __init__(self, verificar_hash: bool = True) -> None:
        # verificar_hash=False existe só para o PyTest avaliar um modelo novo
        # ANTES de o hash ser atualizado. A API sempre verifica.
        self._verificar_hash = verificar_hash
        self._modelo: Pipeline | None = None

    @staticmethod
    def calcular_sha256_modelo() -> str:
        """SHA-256 atual do arquivo do modelo."""
        return hashlib.sha256(CAMINHO_MODELO.read_bytes()).hexdigest()

    @staticmethod
    def sha256_esperado() -> str:
        """Hash aprovado (variável de ambiente MODELO_SHA256 ou constante)."""
        return os.environ.get("MODELO_SHA256", SHA256_ESPERADO).lower()

    def carregar_modelo(self) -> Pipeline:
        """Devolve o Pipeline, lendo o arquivo apenas na primeira chamada."""
        if self._modelo is None:
            # O pickle executa código arbitrário ao ser carregado. Por isso,
            # conferimos a integridade do arquivo ANTES de chamar pickle.load.
            if self._verificar_hash and self.calcular_sha256_modelo() != self.sha256_esperado():
                raise ModeloAdulteradoError(
                    "O hash SHA-256 do modelo não confere; carga recusada."
                )
            with open(CAMINHO_MODELO, "rb") as arquivo:
                self._modelo = pickle.load(arquivo)  # noqa: S301 (arquivo verificado)
            logger.info("Modelo carregado com sucesso.")
        return self._modelo

    @staticmethod
    def carregar_dados_teste() -> tuple[pd.DataFrame, pd.Series]:
        """Devolve (X, y) do conjunto de teste do holdout."""
        dados = pd.read_csv(CAMINHO_DADOS_TESTE)
        return dados.drop(columns=COLUNA_ALVO), dados[COLUNA_ALVO]
