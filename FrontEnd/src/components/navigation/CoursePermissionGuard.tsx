    import { useEffect, useState, type ReactNode } from "react";
import { Navigate, useParams } from "react-router-dom";

import { getCurrentUserPermissionsMB } from "../../features/auth/api/authApi";

type CoursePermissionGuardPropsMB = {
  permission: string;
  children: ReactNode;
};

type PermissionCheckResultMB = {
  key: string;
  allowed: boolean;
};

export function CoursePermissionGuardMB({
  permission,
  children,
}: CoursePermissionGuardPropsMB) {
  const { courseId } = useParams<{
    courseId: string;
  }>();

  const [permissionResult, setPermissionResult] =
    useState<PermissionCheckResultMB | null>(null);

  const permissionCheckKeyMB =
    `${courseId ?? ""}:${permission}`;

  useEffect(() => {
    let isMountedMB = true;

    async function checkCoursePermissionMB() {
      const normalizedCourseId = Number(courseId);

      if (
        !courseId ||
        !Number.isInteger(normalizedCourseId) ||
        normalizedCourseId <= 0
      ) {
        if (isMountedMB) {
          setPermissionResult({
            key: permissionCheckKeyMB,
            allowed: false,
          });
        }

        return;
      }

      setPermissionResult(null);

      try {
        const permissions = await getCurrentUserPermissionsMB(
          "course",
          normalizedCourseId,
        );

        if (isMountedMB) {
          setPermissionResult({
            key: permissionCheckKeyMB,
            allowed: permissions.some(
              (item) => item.code === permission,
            ),
          });
        }
      } catch {
        if (isMountedMB) {
          setPermissionResult({
            key: permissionCheckKeyMB,
            allowed: false,
          });
        }
      }
    }

    void checkCoursePermissionMB();

    return () => {
      isMountedMB = false;
    };
  }, [courseId, permission, permissionCheckKeyMB]);

  const isAllowed =
    permissionResult?.key === permissionCheckKeyMB
      ? permissionResult.allowed
      : null;

  if (isAllowed === null) {
    return (
      <div className="page-loading">
        Checking course permissions...
      </div>
    );
  }

  if (!isAllowed) {
    return <Navigate to="/unauthorized" replace />;
  }

  return <>{children}</>;
}
