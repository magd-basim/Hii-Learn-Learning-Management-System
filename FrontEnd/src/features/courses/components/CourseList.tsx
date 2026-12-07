import type { CourseMB } from "../types/courseTypes";
import CourseCardMB from "./CourseCard";

type CourseListPropsMB = {
  courses: CourseMB[];
};

export default function CourseListMB({
  courses,
}: CourseListPropsMB) {
  if (courses.length === 0) {
    return <p>No courses are available.</p>;
  }

  return (
    <div className="course-grid">
      {courses.map((course) => (
        <CourseCardMB
          key={course.id}
          course={course}
        />
      ))}
    </div>
  );
}
