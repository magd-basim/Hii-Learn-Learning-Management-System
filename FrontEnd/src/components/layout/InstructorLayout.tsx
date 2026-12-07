
import DashboardLayoutMB from "./DashboardLayout";

export default function InstructorLayoutMB() {
  return (
    <DashboardLayoutMB
      title="Instructor"
      links={[
        {
          label: "Dashboard",
          path: "/instructor",
          permission: "course.read",
        },
        {
          label: "My Courses",
          path: "/instructor/courses",
          permission: "course.read",
        },
        {
          label: "Create Course",
          path: "/instructor/courses/create",
          permission: "course.create",
        },
        {
          label: "Assignments",
          path: "/instructor/assignments",
          permission: "assignment.read",
        },
        {
          label: "Submissions",
          path: "/instructor/submissions",
          permission: "submission.read",
        },
      ]}
    />
  );
}
