
from datetime import datetime, timezone


class AttributeAccessServiceMB:

    VALID_ACTIONS = (
        "read",
        "create",
        "update",
        "delete",
        "submit",
        "grade",
    )

    def _get_attributeMB(
        self,
        resource,
        attribute_name: str,
        default=None,
    ):

        return getattr(
            resource,
            attribute_name,
            default,
        )

    def _get_current_timeMB(self) -> datetime:

        return datetime.now(timezone.utc)

    def _normalize_datetimeMB(
        self,
        value: datetime,
    ) -> datetime:

        if value.tzinfo is None:

            return value.replace(
                tzinfo=timezone.utc
            )

        return value.astimezone(timezone.utc)

    def check_course_status_accessMB(
        self,
        course,
        user_role: str,
    ) -> bool:

        if course is None:
            return False

        course_status = self._get_attributeMB(
            course,
            "status",
        )

        if user_role in (
            "super_admin",
            "admin",
            "instructor",
            "assistant_instructor",
        ):
            return True

        if user_role == "student":
            return course_status == "published"

        return False

    def check_assignment_deadline_accessMB(
        self,
        assignment,
        current_time: datetime | None = None,
    ) -> bool:

        if assignment is None:
            return False

        assignment_status = self._get_attributeMB(
            assignment,
            "status",
        )

        if assignment_status in (
            "closed",
            "graded",
        ):
            return False

        deadline = self._get_attributeMB(
            assignment,
            "deadline",
        )

        if deadline is None:
            return True

        now = self._normalize_datetimeMB(
            current_time or self._get_current_timeMB()
        )

        deadline = self._normalize_datetimeMB(
            deadline
        )

        if now <= deadline:
            return True

        extension_deadline = self._get_attributeMB(
            assignment,
            "extension_deadline",
        )

        if extension_deadline is None:
            return False

        extension_deadline = self._normalize_datetimeMB(
            extension_deadline
        )

        return now <= extension_deadline

    def check_enrollment_status_accessMB(
        self,
        enrollment,
    ) -> bool:

        if enrollment is None:
            return False

        enrollment_status = self._get_attributeMB(
            enrollment,
            "status",
        )

        is_active = self._get_attributeMB(
            enrollment,
            "is_active",
            True,
        )

        return (
            enrollment_status == "active"
            and is_active is True
        )

    def check_resource_state_accessMB(
        self,
        resource,
        action: str = "read",
    ) -> bool:

        if resource is None:
            return False

        if action not in self.VALID_ACTIONS:
            return False

        resource_status = self._get_attributeMB(
            resource,
            "status",
        )

        is_active = self._get_attributeMB(
            resource,
            "is_active",
            True,
        )

        if is_active is False:
            return False

        if resource_status in (
            "deleted",
            "archived",
            "disabled",
        ):
            return False

        if resource_status in (
            "closed",
            "graded",
        ) and action != "read":

            return False

        return True

    def evaluate_resource_access_conditionsMB(
        self,
        resource,
        course=None,
        enrollment=None,
        assignment=None,
        submission=None,
        user_role: str | None = None,
        current_time: datetime | None = None,
        user_is_course_instructor: bool | None = None,
        action: str = "read",
    ) -> bool:

        if action not in self.VALID_ACTIONS:
            return False

        if not self.check_resource_state_accessMB(
            resource,
            action=action,
        ):
            return False

        if course is not None:

            if user_role is None:
                return False

            if not self.check_course_status_accessMB(
                course=course,
                user_role=user_role,
            ):
                return False

            if user_role == "student":

                if not self.check_enrollment_status_accessMB(
                    enrollment
                ):
                    return False

        if assignment is not None:

            if user_role == "instructor":

                if user_is_course_instructor is not True:
                    return False

            if (
                user_role == "student"
                and action in (
                    "create",
                    "submit",
                    "update",
                    "delete",
                )
            ):

                if not self.check_assignment_deadline_accessMB(
                    assignment=assignment,
                    current_time=current_time,
                ):
                    return False

        if submission is not None:

            if not self.check_resource_state_accessMB(
                submission,
                action=action,
            ):
                return False

        return True
