from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session


def get_or_createMB(
    dbMB: Session,
    modelMB: type,
    lookupMB: dict[str, Any],
    valuesMB: dict[str, Any],
) -> tuple[Any, bool]:

    if not lookupMB:

        raise ValueError(
            "Seed lookup fields cannot be empty"
        )

    for fieldMB in lookupMB:

        if not hasattr(modelMB, fieldMB):

            raise AttributeError(
                f"{modelMB.__name__} "
                f"does not contain field {fieldMB}"
            )

    existing_recordMB = dbMB.scalar(
        select(modelMB).filter_by(
            **lookupMB
        )
    )

    if existing_recordMB is not None:

        return existing_recordMB, False

    record_dataMB = {
    **valuesMB,
    **lookupMB,
     }

    new_recordMB = modelMB(
        **record_dataMB
    )

    dbMB.add(new_recordMB)

    dbMB.flush()

    return new_recordMB, True


def require_existingMB(
    dbMB: Session,
    modelMB: type,
    lookupMB: dict[str, Any],
) -> Any:

    if not lookupMB:

        raise ValueError(
            "Lookup fields cannot be empty"
        )

    existing_recordMB = dbMB.scalar(
        select(modelMB).filter_by(
            **lookupMB
        )
    )

    if existing_recordMB is None:

        raise LookupError(
            f"Required record was not found: "
            f"{modelMB.__name__} {lookupMB}"
        )

    return existing_recordMB


def get_existingMB(
    dbMB: Session,
    modelMB: type,
    lookupMB: dict[str, Any],
) -> Any | None:

    if not lookupMB:

        raise ValueError(
            "Lookup fields cannot be empty"
        )

    return dbMB.scalar(
        select(modelMB).filter_by(
            **lookupMB
        )
    )