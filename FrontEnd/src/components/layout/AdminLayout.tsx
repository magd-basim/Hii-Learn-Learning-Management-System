
import DashboardLayoutMB from "./DashboardLayout";

import "../../features/admin/admin-workspace.css";

export default function AdminLayoutMB() {
  return (
    <div className="admin-workspace">
      <DashboardLayoutMB
        title="Administrator"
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
