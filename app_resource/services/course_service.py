
import re
from datetime import datetime, timezone
from decimal import Decimal
from math import ceil
from unicodedata import normalize
from sqlalchemy import select

from app_resource.models.user_role import UserRoleModelMB
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app_resource.core.exceptions import (
    UserAlreadyExistsErrorMB,
    UserNotFoundErrorMB,
)
from app_resource.models.course import CourseModelMB
from app_resource.repositories.course_repository import CourseRepositoryMB
from app_resource.repositories.role_repository import RoleRepositoryMB
from app_resource.repositories.user_repository import UserRepositoryMB
from app_resource.schemas.course import (
    CourseCreateSchemaMB,
    CourseInstructorAssignmentSchemaMB,
    CourseUpdateSchemaMB,
)


class CourseServiceMB:

    def __init__(self, db: Session):

        self.db = db
        self.course_repository = CourseRepositoryMB(db)
        self.role_repository = RoleRepositoryMB(db)
        self.user_repository = UserRepositoryMB(db)

    @staticmethod
    def generate_slug_baseMB(title: str) -> str:

        normalized_title = normalize(
            "NFKD",
            title,
        ).encode(
            "ascii",
            "ignore",
        ).decode(
            "ascii"
        )

        slug = normalized_title.lower()
        slug = re.sub(r"[^a-z0-9]+", "-", slug)
        slug = slug.strip("-")

        return slug or "course"

    def generate_unique_slugMB(
        self,
        title: str,
        exclude_course_id: int | None = None,
    ) -> str:

        slug_base = self.generate_slug_baseMB(title)
        candidate_slug = slug_base
        suffix = 2

        while self.course_repository.slug_existsMB(
            candidate_slug,
            exclude_course_id=exclude_course_id,
        ):

            candidate_slug = f"{slug_base}-{suffix}"
            suffix += 1

        return candidate_slug

    def get_courseMB(self, course_id: int):

        course = self.course_repository.get_course_by_idMB(
            course_id
        )

        if not course:
            raise UserNotFoundErrorMB("Course not found")

        return course

    def create_courseMB(
        self,
        course_data: CourseCreateSchemaMB,
        created_by: int,
    ):

        creator = self.user_repository.get_user_by_idMB(
            created_by
        )

        if not creator or not creator.is_active:
            raise UserNotFoundErrorMB(
                "Active course creator was not found"
            )

        course_values = course_data.model_dump()

        course_values["price"] = Decimal(
            str(course_values["price"])
        )

        course_values["slug"] = self.generate_unique_slugMB(
            course_data.title
        )

        course_values["created_by"] = created_by
        course_values["status"] = "draft"
        course_values["published_at"] = None

        try:

            course = self.course_repository.create_courseMB(
                course_values
            )

            # Give the creator course-scoped instructor access.
            instructor_role = (
                self.role_repository.get_role_by_codeMB(
                    "instructor"
                )
            )

            if instructor_role and instructor_role.is_active:

                existing_assignment = (
                    self.role_repository.get_user_role_assignmentMB(
                        user_id=created_by,
                        role_id=instructor_role.id,
                        scope_key=f"course:{course.id}",
                    )
                )

                if not existing_assignment:

                    self.role_repository.create_user_role_assignmentMB({
                        "user_id": created_by,
                        "role_id": instructor_role.id,
                        "scope_type": "course",
                        "scope_id": course.id,
                        "scope_key": f"course:{course.id}",
                        "assigned_by_user_id": created_by,
                        "starts_at": None,
                        "expires_at": None,
                        "is_active": True,
                    })

            self.db.commit()
            self.db.refresh(course)

            return course

        except IntegrityError:
            self.db.rollback()
            raise UserAlreadyExistsErrorMB(
                "Course slug already exists"
            )

        except Exception:
            self.db.rollback()
            raise

    def get_coursesMB(
        self,
        page: int = 1,
        page_size: int = 20,
        status: str | None = None,
        visibility: str | None = None,
        level: str | None = None,
        search: str | None = None,
        created_by: int | None = None,
        published_only: bool = False,
    ):

        if page < 1:
            raise ValueError("Page must be greater than zero")

        if page_size < 1 or page_size > 100:
            raise ValueError(
                "Page size must be between 1 and 100"
            )

        items, total = self.course_repository.get_coursesMB(
            page=page,
            page_size=page_size,
            status=status,
            visibility=visibility,
            level=level,
            search=search,
            created_by=created_by,
            published_only=published_only,
        )

        return {
            "items": items,
            "total": total,
            "page": page,
            "page_size": page_size,
            "pages": ceil(total / page_size) if total else 0,
        }

    def get_my_coursesMB(
        self,
        user_id: int,
        page: int = 1,
        page_size: int = 20,
    ):

        return self.get_coursesMB(
            page=page,
            page_size=page_size,
            created_by=user_id,
        )

    def update_courseMB(
        self,
        course_id: int,
        update_data: CourseUpdateSchemaMB,
    ):

        course = self.get_courseMB(course_id)

        if course.status == "archived":
            raise ValueError(
                "Archived courses cannot be updated"
            )

        changes = update_data.model_dump(
            exclude_unset=True,
        )

        if not changes:
            return course

        if "title" in changes:
            changes["title"] = changes["title"].strip()

            if changes["title"] != course.title:
                changes["slug"] = self.generate_unique_slugMB(
                    changes["title"],
                    exclude_course_id=course.id,
                )

        if "description" in changes:
            changes["description"] = (
                changes["description"].strip()
            )

        final_is_free = changes.get(
            "is_free",
            course.is_free,
        )

        final_price = changes.get(
            "price",
            course.price,
        )

        if final_is_free and Decimal(str(final_price)) != Decimal("0.00"):
            raise ValueError(
                "Free courses must have a zero price"
            )

        if not final_is_free and Decimal(str(final_price)) <= 0:
            raise ValueError(
                "Paid courses must have a price greater than zero"
            )

        if course.status == "published":
            # Editing published course content requires an explicit
            # unpublish workflow; this update is restricted for now.
            allowed_published_changes = {
                "short_description",
                "thumbnail_url",
                "visibility",
            }

            if not set(changes).issubset(
                allowed_published_changes
            ):
                raise ValueError(
                    "Move the course to draft before changing its main content"
                )

        try:

            course = self.course_repository.update_courseMB(
                course,
                changes,
            )

            self.db.commit()
            self.db.refresh(course)

            return course

        except IntegrityError:
            self.db.rollback()
            raise UserAlreadyExistsErrorMB(
                "Course title or slug conflicts with another course"
            )

        except Exception:
            self.db.rollback()
            raise

    def update_course_statusMB(
        self,
        course_id: int,
        new_status: str,
    ):

        course = self.get_courseMB(course_id)

        if course.status == "archived":
            raise ValueError(
                "Archived courses cannot change status"
            )

        if new_status == "published":
            # Publishing is intentionally blocked until WP-21
            # implements sections and lessons and their validation.
            raise ValueError(
                "Course publishing requires at least one valid section and lesson. "
                "Complete WP-21 before publishing courses."
            )

        if new_status == "draft":

            if course.status != "published":
                return course

            course.published_at = None

        elif new_status == "archived":

            course.published_at = None

        else:
            raise ValueError("Invalid course status")

        try:

            course = self.course_repository.update_course_statusMB(
                course=course,
                status=new_status,
                published_at=course.published_at,
            )

            self.db.commit()
            self.db.refresh(course)

            return course

        except Exception:
            self.db.rollback()
            raise

    def get_public_course_by_slugMB(self, slug: str):

        course = self.course_repository.get_course_by_slugMB(
            slug
        )

        if (
            not course
            or course.status != "published"
            or course.visibility not in ("public", "unlisted")
        ):
            raise UserNotFoundErrorMB("Published course not found")

        return course

    def remove_instructorMB(
        self,
        course_id: int,
        user_id: int,
        role_code: str,
    ):

        self.get_courseMB(course_id)

        role = self.role_repository.get_role_by_codeMB(
            role_code
        )

        if not role or role.scope_type != "course":
            raise UserNotFoundErrorMB("Course role not found")

        assignment = (
            self.role_repository.get_user_role_assignmentMB(
                user_id=user_id,
                role_id=role.id,
                scope_key=f"course:{course_id}",
            )
        )

        if not assignment or not assignment.is_active:
            raise UserNotFoundErrorMB(
                "Active instructor assignment was not found"
            )

        try:

            self.role_repository.update_user_role_assignmentMB(
                assignment,
                {"is_active": False},
            )

            self.db.commit()

            return True

        except Exception:
            self.db.rollback()
            raise


    def archive_courseMB(self, course_id: int):
        return self.update_course_statusMB(
            course_id=course_id,
            new_status="archived",
        )


    def delete_courseMB(self, course_id: int):

        course = self.get_courseMB(course_id)

        if course.status != "draft":
            raise ValueError(
                "Only draft courses can be permanently deleted. "
                "Archive published courses instead."
            )

        try:

            assignments_statement = select(
                UserRoleModelMB
            ).where(
                UserRoleModelMB.scope_type == "course",
                UserRoleModelMB.scope_id == course_id,
            )

            assignments = list(
                self.db.scalars(assignments_statement).all()
            )

            for assignment in assignments:
                self.db.delete(assignment)

            self.course_repository.delete_courseMB(course)

            self.db.commit()

            return True

        except IntegrityError:
            self.db.rollback()
            raise ValueError(
                "This course has related records and cannot be deleted"
            )

        except Exception:
            self.db.rollback()
            raise

    
    def assign_instructorMB(
        self,
        course_id: int,
        assignment_data: CourseInstructorAssignmentSchemaMB,
        assigned_by_user_id: int,
    ):

        course = self.get_courseMB(course_id)

        if course.status == "archived":
            raise ValueError(
                "Cannot assign instructors to an archived course"
            )

        target_user = self.user_repository.get_user_by_idMB(
            assignment_data.user_id
        )

        if not target_user or not target_user.is_active:
            raise UserNotFoundErrorMB(
                "Active instructor user was not found"
            )

        role = self.role_repository.get_role_by_codeMB(
            assignment_data.role_code
        )

        if not role or not role.is_active:
            raise UserNotFoundErrorMB(
                "Requested course role was not found or is inactive"
            )

        if role.scope_type != "course":
            raise ValueError(
                "Instructor role must have course scope"
            )

        scope_key = f"course:{course_id}"

        existing_assignment = (
            self.role_repository.get_user_role_assignmentMB(
                user_id=target_user.id,
                role_id=role.id,
                scope_key=scope_key,
            )
        )

        if existing_assignment and existing_assignment.is_active:
            raise UserAlreadyExistsErrorMB(
                "User already has this role in the course"
            )

        try:

            assignment_values = {
                "user_id": target_user.id,
                "role_id": role.id,
                "scope_type": "course",
                "scope_id": course_id,
                "scope_key": scope_key,
                "assigned_by_user_id": assigned_by_user_id,
                "starts_at": None,
                "expires_at": None,
                "is_active": True,
            }

            if existing_assignment:

                self.role_repository.update_user_role_assignmentMB(
                    existing_assignment,
                    assignment_values,
                )

                assignment = existing_assignment

            else:

                assignment = (
                    self.role_repository.create_user_role_assignmentMB(
                        assignment_values
                    )
                )

            self.db.commit()
            self.db.refresh(assignment)

            return assignment

        except IntegrityError:
            self.db.rollback()
            raise UserAlreadyExistsErrorMB(
                "Instructor role assignment already exists"
            )

        except Exception:
            self.db.rollback()
            raise

    def get_course_instructorsMB(self, course_id: int):

        self.get_courseMB(course_id)

        from app_resource.models.user_role import UserRoleModelMB
        from app_resource.models.role import RoleModelMB
        from app_resource.models.user import UserModelMB

        from sqlalchemy import select

        statement = (
            select(UserRoleModelMB, UserModelMB, RoleModelMB)
            .join(
                UserModelMB,
                UserModelMB.id == UserRoleModelMB.user_id,
            )
            .join(
                RoleModelMB,
                RoleModelMB.id == UserRoleModelMB.role_id,
            )
            .where(
                UserRoleModelMB.scope_type == "course",
                UserRoleModelMB.scope_id == course_id,
                UserRoleModelMB.is_active.is_(True),
                RoleModelMB.code.in_([
                    "instructor",
                    "assistant_instructor",
                ]),
                RoleModelMB.is_active.is_(True),
                UserModelMB.is_active.is_(True),
            )
            .order_by(UserRoleModelMB.assigned_at)
        )

        rows = self.db.execute(statement).all()

        return [
            {
                "assignment_id": assignment.id,
                "user_id": user.id,
                "username": user.username,
                "first_name": user.first_name,
                "last_name": user.last_name,
                "email": user.email,
                "role_id": role.id,
                "role_code": role.code,
                "assigned_at": assignment.assigned_at,
            }
            for assignment, user, role in rows
        ]
