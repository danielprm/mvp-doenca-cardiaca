"""Schemas de resposta da API."""

from pydantic import BaseModel, Field

from schemas.paciente import PacienteSchema


class PredicaoSchema(BaseModel):
    """Resultado da predição."""

    classe: int = Field(..., description="0 = normal, 1 = doença cardíaca")
    diagnostico: str = Field(..., description="Texto do resultado")
    dados_recebidos: PacienteSchema


class ErroSchema(BaseModel):
    """Mensagem de erro."""

    mensagem: str
    detalhes: list[str] | None = None
