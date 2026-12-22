import { useEffect, useState } from "react";

import DashboardLayoutMB from "./DashboardLayout";

import { useAuthMB } from "../../features/auth/context/AuthContext";
import { isUserSuperAdminMB } from "../../features/admin/api/roleApi";

import "../../features/admin/admin-workspace.css";

export default function AdminLayoutMB() {
  const { user, hasPermissionMB } = useAuthMB();

  const [isSuperAdminMB, setIsSuperAdminMB] = useState(false);

  useEffect(() => {
    let isMountedMB = true;

    async function loadAdministrativeRoleMB() {
      if (!user?.id || !hasPermissionMB("role.read")) {
        if (isMountedMB) {
          setIsSuperAdminMB(false);
        }

        return;
      }

      try {
        const resultMB = await isUserSuperAdminMB(user.id);

        if (isMountedMB) {
          setIsSuperAdminMB(resultMB);
        }
      } catch {
        // Fail closed: an unsuccessful role check must not grant
        // Super Admin presentation or capabilities.
        if (isMountedMB) {
          setIsSuperAdminMB(false);
        }
      }
    }

    void loadAdministrativeRoleMB();

    return () => {
      isMountedMB = false;
    };
  }, [user?.id, hasPermissionMB]);

  return (
    <div className="admin-workspace">
      <DashboardLayoutMB
        title={isSuperAdminMB ? "Super Admin" : "Administrator"}
        links={[
          {
            label: "Dashboard",
            path: "/admin",
          },
          {
            label: "Users",
            path: "/admin/users",
            permission: "user.read",
          },
          {
            label: "Roles",
            path: "/admin/roles",
            permission: "role.read",
          },
          {
            label: "Permissions",
            path: "/admin/permissions",
            permission: "permission.read",
          },
          {
            label: "Courses",
            path: "/admin/courses",
            permission: "course.read",
          },
          {
            label: "Enrollments",
            path: "/admin/enrollments",
            permission: "enrollment.read",
          },
          {
            label: "Audit Logs",
            path: "/admin/audit-logs",
            permission: "audit_logs.read",
          },
        ]}
      />
    </div>
  );
}