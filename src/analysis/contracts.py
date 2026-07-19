"""Contratos estrictos para los resultados analíticos publicados."""

from __future__ import annotations

import math
from typing import Mapping

import pandas as pd


RISK_CONTRACT_VERSION = "risk-v2-0-100"
RISK_SCORE_SCALE = 100
RISK_COMPONENTS = (
    "severity_score",
    "urgency_score",
    "panama_relevance_score",
    "affected_scope_score",
)


class AnalysisContractError(ValueError):
    """El proveedor o un frame contiene análisis ambiguo o inválido."""


def validate_risk_payload(payload: Mapping[str, object], *, require_declared_scale: bool = True) -> dict[str, float | int | str]:
    """Valida los componentes sin adivinar conversiones de escala."""

    if require_declared_scale and payload.get("score_scale") != RISK_SCORE_SCALE:
        raise AnalysisContractError("score_scale debe declararse exactamente como 100")
    version = payload.get("risk_contract_version")
    if version != RISK_CONTRACT_VERSION:
        raise AnalysisContractError(f"risk_contract_version inválida: {version!r}")
    result: dict[str, float | int | str] = {
        "risk_contract_version": RISK_CONTRACT_VERSION,
        "score_scale": RISK_SCORE_SCALE,
    }
    for field in RISK_COMPONENTS:
        value = payload.get(field)
        if isinstance(value, bool):
            raise AnalysisContractError(f"{field} no puede ser booleano")
        try:
            number = float(value)  # type: ignore[arg-type]
        except (TypeError, ValueError):
            raise AnalysisContractError(f"{field} debe ser numérico") from None
        if not math.isfinite(number) or not 0 <= number <= RISK_SCORE_SCALE:
            raise AnalysisContractError(f"{field} fuera de rango 0..100: {value!r}")
        result[field] = number
    return result


def validate_risk_frame(frame: pd.DataFrame) -> tuple[bool, list[str]]:
    """Devuelve errores publicables para un DataFrame completo."""

    errors: list[str] = []
    if frame.empty:
        return False, ["el frame analítico está vacío"]
    if "risk_contract_version" not in frame:
        errors.append("falta risk_contract_version")
    elif not frame["risk_contract_version"].astype(str).eq(RISK_CONTRACT_VERSION).all():
        errors.append("risk_contract_version no coincide")
    if "score_scale" not in frame:
        errors.append("falta score_scale")
    elif not pd.to_numeric(frame["score_scale"], errors="coerce").eq(RISK_SCORE_SCALE).all():
        errors.append("score_scale no es 100 en todas las filas")
    for field in RISK_COMPONENTS:
        if field not in frame:
            errors.append(f"falta {field}")
            continue
        values = pd.to_numeric(frame[field], errors="coerce")
        if values.isna().any() or not values.between(0, RISK_SCORE_SCALE).all():
            errors.append(f"{field} contiene valores inválidos")
    return not errors, errors
