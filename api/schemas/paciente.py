"""Schema de entrada: dados do paciente, com validações."""

from typing import Literal, Optional

from pydantic import BaseModel, ConfigDict, Field


class PacienteSchema(BaseModel):
    """Os 11 campos de entrada do modelo."""

    # Exemplo válido: o Swagger já vem com o corpo da requisição preenchido.
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "Age": 54, "Sex": "M", "ChestPainType": "ASY", "RestingBP": 140,
                "Cholesterol": 239, "FastingBS": 0, "RestingECG": "Normal",
                "MaxHR": 160, "ExerciseAngina": "N", "Oldpeak": 1.2, "ST_Slope": "Flat",
            }
        }
    )

    Age: int = Field(..., ge=1, le=120, description="Idade em anos")
    Sex: Literal["M", "F"] = Field(..., description="Sexo: M ou F")
    ChestPainType: Literal["TA", "ATA", "NAP", "ASY"] = Field(
        ..., description="Tipo de dor no peito"
    )
    RestingBP: Optional[int] = Field(
        None, ge=50, le=250, description="Pressão em repouso (mm Hg); nulo = não medido"
    )
    Cholesterol: Optional[int] = Field(
        None, ge=50, le=700, description="Colesterol (mg/dl); nulo = não medido"
    )
    FastingBS: Literal[0, 1] = Field(..., description="Glicemia em jejum > 120 mg/dl (1) ou não (0)")
    RestingECG: Literal["Normal", "ST", "LVH"] = Field(..., description="ECG em repouso")
    MaxHR: int = Field(..., ge=50, le=230, description="Frequência cardíaca máxima")
    ExerciseAngina: Literal["Y", "N"] = Field(..., description="Angina induzida por exercício")
    Oldpeak: float = Field(..., ge=-3.0, le=7.0, description="Depressão do segmento ST")
    ST_Slope: Literal["Up", "Flat", "Down"] = Field(..., description="Inclinação do segmento ST")
