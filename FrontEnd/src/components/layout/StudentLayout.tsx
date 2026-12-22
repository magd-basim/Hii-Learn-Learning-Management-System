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
          label: "Grades",
          path: "/student/grades",
        },
        {
     label: "My Progress",
     path: "/student/progress",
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