from fastapi import APIRouter
from app_resource.api.v1.endpoints import (health,auth,users,email_verification,password_reset, external_auth, two_factor
                                           , sessions, role, permissions
                                           ,  audit_logs, courses, course_content
                                           ,files, enrollments, course_communication
                                           ,notifications, assignments, submissions
                                           , grades, learning_progress, certificates, public_course_content
                                           , admin)


api_router = APIRouter()

api_router.include_router(health.router)
api_router.include_router(auth.router)
api_router.include_router(users.router)
api_router.include_router(email_verification.router)
api_router.include_router(password_reset.router)
api_router.include_router(external_auth.router)
api_router.include_router(two_factor.router)
api_router.include_router(sessions.router)
api_router.include_router(role.router)
api_router.include_router(permissions.router)
api_router.include_router(audit_logs.router)
api_router.include_router(courses.router)
api_router.include_router(course_content.router)
api_router.include_router(files.router)
api_router.include_router(enrollments.router)
api_router.include_router(course_communication.router)
api_router.include_router(notifications.router)
api_router.include_router(assignments.router)
api_router.include_router(submissions.router)
api_router.include_router(grades.router)
api_router.include_router(learning_progress.router)
api_router.include_router(certificates.router)
api_router.include_router(public_course_content.router)
api_router.include_router(admin.router)
