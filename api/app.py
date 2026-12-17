"""API Flask (flask-openapi3) de predição de doença cardíaca."""

import logging

from flask import jsonify, redirect
from flask_cors import CORS
from flask_openapi3 import Info, OpenAPI, Tag
from pydantic import ValidationError
from werkzeug.exceptions import HTTPException

from model import Carregador, Preditor
from schemas import ErroSchema, PacienteSchema, PredicaoSchema

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
logger = logging.getLogger("api")

DIAGNOSTICOS = {0: "Normal", 1: "Doença cardíaca"}


def erro_validacao(e: ValidationError):
    """Resposta 422 com mensagens claras (sem ecoar os valores enviados)."""
    detalhes = [
        f"{'.'.join(str(p) for p in erro['loc'])}: {erro['msg']}" for erro in e.errors()
    ]
    corpo = ErroSchema(mensagem="Dados inválidos.", detalhes=detalhes)
    # O flask-openapi3 repassa o retorno a abort(), que exige uma Response
    # (e não uma tupla corpo/status).
    resposta = jsonify(corpo.model_dump())
    resposta.status_code = 422
    return resposta


app = OpenAPI(
    __name__,
    info=Info(title="API Doença Cardíaca", version="1.0.0"),
    validation_error_callback=erro_validacao,
)
CORS(app)

# O modelo é carregado uma única vez, na inicialização.
preditor = Preditor(Carregador().carregar_modelo())

tag_predicao = Tag(name="Predição", description="Predição de doença cardíaca")


@app.get("/", doc_ui=False)
def home():
    """Redireciona para a documentação Swagger."""
    return redirect("/openapi")


@app.post(
    "/predicao",
    tags=[tag_predicao],
    responses={200: PredicaoSchema, 422: ErroSchema, 500: ErroSchema},
)
def predicao(body: PacienteSchema):
    """Prevê se o paciente tem doença cardíaca (0 = normal, 1 = doença)."""
    classe = preditor.prever(body.model_dump())
    # LGPD: registra só que houve predição e a classe, nunca os dados.
    logger.info("Predição realizada: classe=%s", classe)
    return jsonify(
        {
            "classe": classe,
            "diagnostico": DIAGNOSTICOS[classe],
            "dados_recebidos": body.model_dump(),
        }
    )


@app.errorhandler(Exception)
def erro_interno(e: Exception):
    """Erros inesperados viram 500 sem expor stack trace."""
    if isinstance(e, HTTPException):
        return jsonify(ErroSchema(mensagem=e.description).model_dump()), e.code
    logger.error("Erro interno: %s", type(e).__name__)
    return jsonify(ErroSchema(mensagem="Erro interno do servidor.").model_dump()), 500


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False)
