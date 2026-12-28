
import json
import logging
import os

from collections.abc import Callable, Sequence

from dotenv import load_dotenv
from sqlalchemy import text
from sqlalchemy.orm import Session

from app_resource.core.config import settings
from app_resource.database.database import SessionLocal

from app_resource.seeds.context import SeedContextMB

# Seed stages
from app_resource.seeds.acount.users import (
    seed_usersMB,
)

from app_resource.seeds.acount.authorization import (
    seed_authorizationMB,
)

from app_resource.seeds.acount.courses import (
    seed_coursesMB,
)

from app_resource.seeds.acount.course_content import (
    seed_course_contentMB,
)

from app_resource.seeds.acount.materials import (
    seed_lesson_materialsMB,
)

from app_resource.seeds.acount.enrollments import (
    seed_enrollmentsMB,
)

from app_resource.seeds.acount.assignments import (
    seed_assignmentsMB,
)

from app_resource.seeds.acount.submissions import (
    seed_submissionsMB,
)

from app_resource.seeds.acount.grades_progress import (
    seed_grades_and_progressMB,
)

from app_resource.seeds.acount.communication import (
    seed_communicationMB,
)

from app_resource.seeds.acount.notifications import (
    seed_notificationsMB,
)

from app_resource.seeds.acount.certificates import (
    seed_certificatesMB,
)


loggerMB = logging.getLogger(__name__)


SeedStageMB = Callable[
    [SeedContextMB],
    None,
]


SEED_LOCK_KEY_MB = "hii_learn_seed_data"


SEED_STAGES_MB: tuple[SeedStageMB, ...] = (
    seed_usersMB,
    seed_authorizationMB,
    seed_coursesMB,
    seed_course_contentMB,
    seed_lesson_materialsMB,
    seed_enrollmentsMB,
    seed_assignmentsMB,
    seed_submissionsMB,
    seed_grades_and_progressMB,
    seed_communicationMB,
    seed_notificationsMB,
    seed_certificatesMB,
)


def validate_seed_environmentMB() -> None:
    """
    Validate the application environment and explicit
    permission before running seed operations.
    """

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
    """
    Acquire a PostgreSQL session-level advisory lock.
    """

    dbMB.execute(
        text(
            """
            SELECT pg_advisory_lock(
                hashtext(:lock_key)
            )
            """
        ),
        {
            "lock_key": SEED_LOCK_KEY_MB,
        },
    )


def release_seed_lockMB(
    dbMB: Session,
) -> None:
    """
    Release the PostgreSQL session-level advisory lock.
    """

    dbMB.execute(
        text(
            """
            SELECT pg_advisory_unlock(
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
    """
    Print the seed execution report as formatted JSON.
    """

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
    """
    Execute the registered seed stages.

    When stagesMB is provided, only the selected stages
    will be executed.
    """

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
                "No seed stages have been registered."
            ),
            "created": {},
            "skipped": {},
            "total_created": 0,
            "total_skipped": 0,
        }

        print_seed_reportMB(empty_reportMB)

        return empty_reportMB

    dbMB = SessionLocal()

    contextMB = SeedContextMB(dbMB)

    lock_acquiredMB = False

    try:
        acquire_seed_lockMB(dbMB)
        lock_acquiredMB = True

        loggerMB.info(
            "Starting Hii Learn seed process."
        )

        for stageMB in selected_stagesMB:

            stage_nameMB = getattr(
                stageMB,
                "__name__",
                "unknown_stage",
            )

            loggerMB.info(
                "Running seed stage: %s",
                stage_nameMB,
            )

            stageMB(contextMB)

        dbMB.commit()

        reportMB = {
            "status": "completed",
            **contextMB.get_reportMB(),
        }

        loggerMB.info(
            "Seed process completed successfully."
        )

        print_seed_reportMB(reportMB)

        return reportMB

    except Exception:
        dbMB.rollback()

        try:
            contextMB.cleanup_created_filesMB()

        except Exception:
            loggerMB.exception(
                "Seed file cleanup failed."
            )

        loggerMB.exception(
            "Seed process failed."
        )

        raise

    finally:
        if lock_acquiredMB:

            try:
                release_seed_lockMB(dbMB)
                dbMB.commit()

            except Exception:
                dbMB.rollback()

                loggerMB.exception(
                    "Could not release seed advisory lock."
                )

        dbMB.close()


def mainMB() -> None:
    """
    Configure logging and execute the seed process.
    """

    logging.basicConfig(
        level=logging.INFO,
        format=(
            "%(asctime)s | "
            "%(levelname)s | "
            "%(message)s"
        ),
    )

    run_seedMB()


if __name__ == "__main__":
    mainMB()
