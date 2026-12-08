import DashboardLayoutMB from "./DashboardLayout";

export default function InstructorLayoutMB() {
  return (
    <DashboardLayoutMB
      title="Instructor"
      links={[
        {
          label: "Dashboard",
          path: "/instructor",
        },
        {
          label: "My Courses",
          path: "/instructor/courses",
        },
        {
          label: "Create Course",
          path: "/instructor/courses/create",
          permission: "course.create",
        },
      ]}
    />
  );
}
