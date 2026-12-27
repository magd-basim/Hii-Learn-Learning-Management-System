import json
import os
from dotenv import load_dotenv
from collections.abc import Callable, Sequence

from sqlalchemy import text
from sqlalchemy.orm import Session

from app_resource.core.config import settings
from app_resource.database.database import SessionLocal

from app_resource.seeds.context import SeedContextMB


SeedStageMB = Callable[
    [SeedContextMB],
    None,
]


SEED_STAGES_MB: tuple[SeedStageMB, ...] = ()


SEED_LOCK_KEY_MB = "hii_learn_seed_data"


def validate_seed_environmentMB() -> None:

    load_dotenv()

    app_environmentMB = settings.APP_ENV.lower()

    if app_environmentMB == "production":

        raise RuntimeError(
            "Seed execution is disabled in production."
        )

    if app_environmentMB not in (
        "development",
        "testing",
    ):

        raise RuntimeError(
            f"Unsupported APP_ENV: {app_environmentMB}"
        )

    allow_seedMB = os.getenv(
        "HII_LEARN_ALLOW_SEED",
        "",
    ).strip().lower()

    if allow_seedMB != "true":

        raise RuntimeError(
            "Seed execution requires explicit permission. "
            "Set HII_LEARN_ALLOW_SEED=true in your local "
            "environment before running the seed command."
        )


def acquire_seed_lockMB(
    dbMB: Session,
) -> None:

    dbMB.execute(
        text(
            """
            SELECT pg_advisory_xact_lock(
                hashtext(:lock_key)
            )
            """
        ),
        {
            "lock_key": SEED_LOCK_KEY_MB,
        },
    )


def print_seed_reportMB(
    reportMB: dict,
) -> None:

    print(
        json.dumps(
            reportMB,
            indent=4,
            ensure_ascii=False,
        )
    )


def run_seedMB(
    stagesMB: Sequence[SeedStageMB] | None = None,
) -> dict:

    validate_seed_environmentMB()

    selected_stagesMB = (
        SEED_STAGES_MB
        if stagesMB is None
        else stagesMB
    )

    if not selected_stagesMB:

        empty_reportMB = {
            "status": "ready",
            "message": (
                "Seed infrastructure is ready. "
                "No seed stages have been registered yet."
            ),
            "created": {},
            "skipped": {},
            "total_created": 0,
            "total_skipped": 0,
        }

        print_seed_reportMB(
            empty_reportMB
        )

        return empty_reportMB

    dbMB = SessionLocal()

    contextMB = SeedContextMB(
        dbMB
    )

    try:

        with dbMB.begin():

            acquire_seed_lockMB(
                dbMB
            )

            for stageMB in selected_stagesMB:

                stage_nameMB = getattr(
                    stageMB,
                    "__name__",
                    "unknown_stage",
                )

                print(
                    f"Running seed stage: {stage_nameMB}"
                )

                stageMB(
                    contextMB
                )

        reportMB = {
            "status": "completed",
            **contextMB.get_reportMB(),
        }

        print_seed_reportMB(
            reportMB
        )

        return reportMB

    except Exception:

        dbMB.rollback()

        contextMB.cleanup_created_filesMB()

        raise

    finally:

        dbMB.close()


def mainMB() -> None:

    run_seedMB()


if __name__ == "__main__":

    mainMB()