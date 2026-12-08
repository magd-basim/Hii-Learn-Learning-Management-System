type CourseInstructorListPropsMB = {
  slug: string;
};

export default function CourseInstructorListMB({
  slug,
}: CourseInstructorListPropsMB) {
  return (
    <section
      className="course-instructors"
      data-course-slug={slug}
    >
      <h2>Course instructors</h2>

      <p>
        Instructor information is not currently
        available for this course.
      </p>
    </section>
  );
}