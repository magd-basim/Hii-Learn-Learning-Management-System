import SidebarMB from "./Sidebar";
import { useAuthMB } from "../../features/auth/context/AuthContext";

export default function InstructorSidebarMB() {
  const { permissions } = useAuthMB();

  return (
    <SidebarMB
      permissions={permissions.map((item) => item.code)}
      links={[
        { label: "Dashboard", path: "/instructor" },
        { label: "Courses", path: "/instructor/courses" },
        {
          label: "Create Course",
          path: "/instructor/courses/create",
          permission: "course.create",
        },
        { label: "Assignments", path: "/instructor/assignments" },
        { label: "Submissions", path: "/instructor/submissions" },
      ]}
    />
  );
}
