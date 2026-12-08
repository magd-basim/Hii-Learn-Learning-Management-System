import DashboardLayoutMB from "./DashboardLayout";

export default function StudentLayoutMB() {
  return (
    <DashboardLayoutMB
      title="Student"
      links={[
        {
          label: "Dashboard",
          path: "/student",
        },
        {
          label: "My Courses",
          path: "/student/courses",
        },
        {
          label: "Assignments",
          path: "/student/assignments",
        },
        {
          label: "My Submissions",
          path: "/student/submissions",
        },
        {
          label: "Grades",
          path: "/student/grades",
        },
        {
          label: "Certificates",
          path: "/student/certificates",
        },
        {
          label: "Notifications",
          path: "/student/notifications",
        },
      ]}
    />
  );
}