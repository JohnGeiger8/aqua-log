from sqlalchemy.orm import Session

from models import ParameterThreshold, ParameterType, Severity, Tank, TankType

# Standard safe ranges seeded on tank creation, keyed by tank type.
DEFAULT_THRESHOLDS: dict[TankType, list[tuple[ParameterType, float | None, float | None, Severity]]] = {
    TankType.freshwater: [
        (ParameterType.ph, 6.5, 7.5, Severity.warning),
        (ParameterType.ammonia, 0, 0.25, Severity.danger),
        (ParameterType.nitrite, 0, 0.25, Severity.danger),
        (ParameterType.nitrate, 0, 40, Severity.warning),
        (ParameterType.gh, 4, 8, Severity.warning),
        (ParameterType.kh, 3, 8, Severity.warning),
        (ParameterType.temp, 74, 80, Severity.warning),
    ],
}


def seed_default_thresholds(db: Session, tank: Tank) -> None:
    for parameter_type, min_value, max_value, severity in DEFAULT_THRESHOLDS.get(tank.type, []):
        db.add(
            ParameterThreshold(
                tank_id=tank.id,
                parameter_type=parameter_type,
                min_value=min_value,
                max_value=max_value,
                severity=severity,
            )
        )
