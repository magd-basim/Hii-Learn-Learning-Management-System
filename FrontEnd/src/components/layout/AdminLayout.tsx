
import DashboardLayoutMB from "./DashboardLayout";

export default function AdminLayoutMB() {
  return (
    <DashboardLayoutMB
      title="Administrator"
      links={[
        {
          label: "Dashboard",
          path: "/admin",
          permission: "user.read",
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
  );
}
