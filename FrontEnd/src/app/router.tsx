import type { ReactNode } from "react";
import { createBrowserRouter, Navigate } from "react-router-dom";

import PublicLayoutMB from "../components/layout/PublicLayout";
import AdminLayoutMB from "../components/layout/AdminLayout";
import InstructorLayoutMB from "../components/layout/InstructorLayout";
import StudentLayoutMB from "../components/layout/StudentLayout";

import HomePageMB from "../features/home/pages/HomePage";
import StudentProgressPageMB from "../features/student/pages/StudentProgressPage";
import { ProtectedRouteMB } from "../components/navigation/ProtectedRoute";
import { PermissionGuardMB } from "../components/navigation/PermissionGuard";
import { CoursePermissionGuardMB } from "../components/navigation/CoursePermissionGuard";

import UnauthorizedPageMB from "../components/feedback/UnauthorizedPage";
import NotFoundPageMB from "../components/feedback/NotFoundPage";

import LoginPageMB from "../features/auth/pages/LoginPage";
import RegisterPageMB from "../features/auth/pages/RegisterPage";
import ForgotPasswordPageMB from "../features/auth/pages/ForgotPasswordPage";
import ResetPasswordPageMB from "../features/auth/pages/ResetPasswordPage";
import VerifyEmailPageMB from "../features/auth/pages/VerifyEmailPage";
import TwoFactorVerificationPageMB from "../features/auth/pages/TwoFactorVerificationPage";
import GoogleCallbackPageMB from "../features/auth/pages/GoogleCallbackPage";

import ProfilePageMB from "../features/users/pages/ProfilePage";
import EditProfilePageMB from "../features/users/pages/EditProfilePage";
import ChangePasswordPageMB from "../features/users/pages/ChangePasswordPage";
import SessionsPageMB from "../features/users/pages/SessionsPage";
import SecuritySettingsPageMB from "../features/users/pages/SecuritySettingsPage";

import CourseCatalogPageMB from "../features/courses/pages/CourseCatalogPage";
import CourseDetailsPageMB from "../features/courses/pages/CourseDetailsPage";
import LessonPreviewPageMB from "../features/courses/pages/LessonPreviewPage";
import MyCoursesPageMB from "../features/courses/pages/MyCoursesPage";

import AdminDashboardPageMB from "../features/admin/pages/AdminDashboardPage";
import ManageUsersPageMB from "../features/admin/pages/ManageUsersPage";
import AdminUserDetailsPageMB from "../features/admin/pages/AdminUserDetailsPage";
import ManageRolesPageMB from "../features/admin/pages/ManageRolesPage";
import ManagePermissionsPageMB from "../features/admin/pages/ManagePermissionsPage";
import ManageCoursesPageMB from "../features/admin/pages/ManageCoursesPage";
import ManageEnrollmentsPageMB from "../features/admin/pages/ManageEnrollmentsPage";
import SystemAuditLogsPageMB from "../features/admin/pages/SystemAuditLogsPage";

import InstructorDashboardPageMB from "../features/instructor/pages/InstructorDashboardPage";
import InstructorCoursesPageMB from "../features/instructor/pages/InstructorCoursesPage";
import CreateCoursePageMB from "../features/instructor/pages/CreateCoursePage";
import EditCoursePageMB from "../features/instructor/pages/EditCoursePage";
import CourseContentManagementPageMB from "../features/instructor/pages/CourseContentManagementPage";
import CourseStudentsPageMB from "../features/instructor/pages/CourseStudentsPage";
import AssignmentManagementPageMB from "../features/instructor/pages/AssignmentManagementPage";
import AssignmentSubmissionsPageMB from "../features/instructor/pages/AssignmentSubmissionsPage";
import GradingPageMB from "../features/instructor/pages/GradingPage";
import StudentProgressPageMB from "../features/instructor/pages/StudentProgressPage";

import StudentDashboardPageMB from "../features/student/pages/StudentDashboardPage";
import StudentMyCoursesPageMB from "../features/student/pages/MyCoursesPage";
import MyAssignmentsPageMB from "../features/student/pages/MyAssignmentsPage";
import AssignmentDetailsPageMB from "../features/student/pages/AssignmentDetailsPage";
import SubmitAssignmentPageMB from "../features/student/pages/SubmitAssignmentPage";
import MySubmissionsPageMB from "../features/student/pages/MySubmissionsPage";
import MyGradesPageMB from "../features/student/pages/MyGradesPage";
import MyCertificatesPageMB from "../features/student/pages/MyCertificatesPage";
import StudentNotificationsPageMB from "../features/student/pages/StudentNotificationsPage";
import LearningPageMB from "../features/student/pages/LearningPage";
import LessonPageMB from "../features/student/pages/LessonPage";

import StudentCourseAnnouncementsPageMB from "../features/student/components/CourseAnnouncementsPage";
import StudentCourseDiscussionsPageMB from "../features/student/components/CourseDiscussionsPage";

import InstructorCourseAnnouncementsPageMB from "../features/instructor/pages/CourseAnnouncementsPage";
import InstructorCourseDiscussionsPageMB from "../features/instructor/pages/CourseDiscussionsPage";

import CertificateVerificationPageMB from "../features/student/components/CertificateVerificationPage";

function protectedPageMB(element: ReactNode) {
  return <ProtectedRouteMB>{element}</ProtectedRouteMB>;
}

export const routerMB = createBrowserRouter([
  {
    element: <PublicLayoutMB />,
    children: [
      {
        path: "/",
        element: <HomePageMB />,
      },
      {
        path: "/courses",
        element: <CourseCatalogPageMB />,
      },
      {
        path: "/courses/:slug",
        element: <CourseDetailsPageMB />,
      },
      {
        path: "/courses/:slug/lessons/:lessonId/preview",
        element: <LessonPreviewPageMB />,
      },
      {
        path: "/certificates/verify/:verificationCode",
        element: <CertificateVerificationPageMB />,
      },
      {
        path: "/login",
        element: <LoginPageMB />,
      },
      {
        path: "/register",
        element: <RegisterPageMB />,
      },
      {
        path: "/forgot-password",
        element: <ForgotPasswordPageMB />,
      },
      {
        path: "/reset-password",
        element: <ResetPasswordPageMB />,
      },
      {
        path: "/verify-email",
        element: <VerifyEmailPageMB />,
      },
      {
        path: "/two-factor",
        element: <TwoFactorVerificationPageMB />,
      },
      {
        path: "/auth/google/callback",
        element: <GoogleCallbackPageMB />,
      },
      {
        path: "/unauthorized",
        element: <UnauthorizedPageMB />,
      },
    ],
  },

  {
    path: "/profile",
    element: protectedPageMB(<ProfilePageMB />),
  },
  {
    path: "/profile/edit",
    element: protectedPageMB(<EditProfilePageMB />),
  },
  {
    path: "/profile/change-password",
    element: protectedPageMB(<ChangePasswordPageMB />),
  },
  {
    path: "/profile/sessions",
    element: protectedPageMB(<SessionsPageMB />),
  },
  {
    path: "/profile/security",
    element: protectedPageMB(<SecuritySettingsPageMB />),
  },
  {
    path: "/my-courses",
    element: protectedPageMB(<MyCoursesPageMB />),
  },

  {
    path: "/admin",
    element: protectedPageMB(
      <PermissionGuardMB
        anyPermissions={[
          "user.read",
          "role.read",
          "permission.read",
          "enrollment.read",
          "audit_logs.read",
          "course.read",
        ]}
      >
        <AdminLayoutMB />
      </PermissionGuardMB>,
    ),
    children: [
      {
        index: true,
        element: <AdminDashboardPageMB />,
      },
      {
        path: "users",
        element: (
          <PermissionGuardMB permission="user.read">
            <ManageUsersPageMB />
          </PermissionGuardMB>
        ),
      },
      {
        path: "users/:userId",
        element: (
          <PermissionGuardMB permission="user.read">
            <AdminUserDetailsPageMB />
          </PermissionGuardMB>
        ),
      },
      {
        path: "roles",
        element: (
          <PermissionGuardMB permission="role.read">
            <ManageRolesPageMB />
          </PermissionGuardMB>
        ),
      },
      {
        path: "permissions",
        element: (
          <PermissionGuardMB permission="permission.read">
            <ManagePermissionsPageMB />
          </PermissionGuardMB>
        ),
      },
      {
        path: "courses",
        element: (
          <PermissionGuardMB permission="course.read">
            <ManageCoursesPageMB />
          </PermissionGuardMB>
        ),
      },
      {
        path: "enrollments",
        element: (
          <PermissionGuardMB permission="enrollment.read">
            <ManageEnrollmentsPageMB />
          </PermissionGuardMB>
        ),
      },
      {
        path: "audit-logs",
        element: (
          <PermissionGuardMB permission="audit_logs.read">
            <SystemAuditLogsPageMB />
          </PermissionGuardMB>
        ),
      },
    ],
  },

  {
    path: "/instructor",
    element: protectedPageMB(<InstructorLayoutMB />),
    children: [
      {
        index: true,
        element: <InstructorDashboardPageMB />,
      },
      {
        path: "courses",
        element: <InstructorCoursesPageMB />,
      },
      {
        path: "courses/create",
        element: (
          <PermissionGuardMB permission="course.create">
            <CreateCoursePageMB />
          </PermissionGuardMB>
        ),
      },
      {
        path: "courses/:courseId/edit",
        element: (
          <CoursePermissionGuardMB permission="course.update">
            <EditCoursePageMB />
          </CoursePermissionGuardMB>
        ),
      },
      {
        path: "courses/:courseId/content",
        element: (
          <CoursePermissionGuardMB permission="course.update">
            <CourseContentManagementPageMB />
          </CoursePermissionGuardMB>
        ),
      },
      {
        path: "courses/:courseId/students",
        element: (
          <CoursePermissionGuardMB permission="enrollment.read">
            <CourseStudentsPageMB />
          </CoursePermissionGuardMB>
        ),
      },
      {
        path: "courses/:courseId/assignments",
        element: (
          <CoursePermissionGuardMB permission="assignment.read">
            <AssignmentManagementPageMB />
          </CoursePermissionGuardMB>
        ),
      },
      {
        path: "courses/:courseId/progress",
        element: (
          <CoursePermissionGuardMB permission="course.read">
            <StudentProgressPageMB />
          </CoursePermissionGuardMB>
        ),
      },
      {
        path: "courses/:courseId/announcements",
        element: <InstructorCourseAnnouncementsPageMB />,
      },
      {
        path: "courses/:courseId/discussions",
        element: <InstructorCourseDiscussionsPageMB />,
      },
      {
        path: "assignments/:assignmentId/submissions",
        element: <AssignmentSubmissionsPageMB />,
      },
      {
        path: "submissions/:submissionId/grade",
        element: <GradingPageMB />,
      },
      {
        path: "assignments",
        element: <Navigate to="/instructor/courses" replace />,
      },
      {
        path: "submissions",
        element: <Navigate to="/instructor/courses" replace />,
      },
    ],
  },

  {
    path: "/student",
    element: protectedPageMB(<StudentLayoutMB />),
    children: [
      {
        index: true,
        element: <StudentDashboardPageMB />,
      },
      {
    path: "progress",
    element: <StudentProgressPageMB />,
    },
      {
        path: "courses",
        element: <StudentMyCoursesPageMB />,
      },
      {
        path: "courses/:courseId/learn",
        element: <LearningPageMB />,
      },
      {
        path: "courses/:courseId/lessons/:lessonId",
        element: <LessonPageMB />,
      },
      {
        path: "courses/:courseId/announcements",
        element: <StudentCourseAnnouncementsPageMB />,
      },
      {
        path: "courses/:courseId/discussions",
        element: <StudentCourseDiscussionsPageMB />,
      },
      {
        path: "assignments",
        element: <MyAssignmentsPageMB />,
      },
      {
        path: "assignments/:assignmentId",
        element: <AssignmentDetailsPageMB />,
      },
      {
        path: "assignments/:assignmentId/submit",
        element: <SubmitAssignmentPageMB />,
      },
      {
        path: "assignments/:assignmentId/submissions",
        element: <MySubmissionsPageMB />,
      },
      {
        path: "grades",
        element: <MyGradesPageMB />,
      },
      {
        path: "certificates",
        element: <MyCertificatesPageMB />,
      },
      {
        path: "notifications",
        element: <StudentNotificationsPageMB />,
      },
    ],
  },

  {
    path: "*",
    element: <NotFoundPageMB />,
  },
]);