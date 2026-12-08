import type { ReactNode } from "react";
import CourseContentSidebarMB from "./CourseContentSidebar";
import CourseProgressBarMB from "./CourseProgressBar";
import type {
  CourseSectionMB,
  LessonMB,
} from "../../courses/types/courseTypes";
import "../student.css";
type CourseLearningLayoutPropsMB = {
  courseId: number;
  courseTitle: string;
  sections: CourseSectionMB[];
  lessons: LessonMB[];
  currentLessonId?: number;
  completedLessonIds: number[];
  progressPercentage: number | string;
  children: ReactNode;
};

export default function CourseLearningLayoutMB({
  courseId,
  courseTitle,
  sections,
  lessons,
  currentLessonId,
  completedLessonIds,
  progressPercentage,
  children,
}: CourseLearningLayoutPropsMB) {
  return (
    <div className="course-learning-layout">
      <header className="course-learning-header">
        <h2>{courseTitle}</h2>
        <CourseProgressBarMB percentage={progressPercentage} />
      </header>

      <div className="course-learning-body">
        <CourseContentSidebarMB
          courseId={courseId}
          sections={sections}
          lessons={lessons}
          currentLessonId={currentLessonId}
          completedLessonIds={completedLessonIds}
        />

        <main className="course-learning-main">
          {children}
        </main>
      </div>
    </div>
  );
}