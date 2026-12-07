import SidebarMB from "./Sidebar";

export default function StudentSidebarMB() {
  return (
    <SidebarMB
      links={[
        { label: "Dashboard", path: "/student" },
        { label: "My Courses", path: "/student/courses" },
        { label: "Assignments", path: "/student/assignments" },
        { label: "Grades", path: "/student/grades" },
        { label: "Certificates", path: "/student/certificates" },
      ]}
    />
  );
}
