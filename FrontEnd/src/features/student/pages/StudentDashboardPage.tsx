import { useEffect, useState } from "react";
import { Link } from "react-router-dom";

import {
  getMyEnrollmentsMB,
  getStudentLearningOverviewMB,
  getStudentAssignmentsForCourseMB,
  getMyAssignmentSubmissionsMB,
  getMyCourseGradesMB,
  getCourseAnnouncementsMB,
  getUnreadNotificationCountMB,
} from "../api/studentApi";

import type {
  AssignmentMB,
  SubmissionMB,
  StudentLearningOverviewMB,
  GradeMB,
  AnnouncementMB,
} from "../types/studentTypes";

import { handleApiErrorMB } from "../../../lib/axios";

type DashboardDataMB = {
  learningOverview: StudentLearningOverviewMB[];
  assignments: AssignmentMB[];
  pendingSubmissions: SubmissionMB[];
  grades: GradeMB[];
  announcements: AnnouncementMB[];
  unreadNotifications: number;
};

function getUnreadCountMB(
  response: {
    unread_count?: number;
    count?: number;
    total?: number;
  },
) {
  return (
    response.unread_count ??
    response.count ??
    response.total ??
    0
  );
}

export default function StudentDashboardPageMB() {
  const [data, setData] = useState<DashboardDataMB>({
    learningOverview: [],
    assignments: [],
    pendingSubmissions: [],
    grades: [],
    announcements: [],
    unreadNotifications: 0,
  });

  const [error, setError] = useState("");
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    let isMountedMB = true;

    async function loadStudentDashboardMB() {
      setIsLoading(true);
      setError("");

      try {
        const [
          enrollmentResponse,
          learningOverview,
          notificationCount,
        ] = await Promise.all([
          getMyEnrollmentsMB(1, 100, "active"),
          getStudentLearningOverviewMB(),
          getUnreadNotificationCountMB(),
        ]);

        const courseIds = enrollmentResponse.items.map(
          (enrollment) => enrollment.course_id,
        );

        const courseResults = await Promise.all(
          courseIds.map(async (courseId) => {
            const [
              assignmentResponse,
              announcementResponse,
              gradeResponse,
            ] = await Promise.all([
              getStudentAssignmentsForCourseMB(courseId),
              getCourseAnnouncementsMB(courseId, 1, 5),
              getMyCourseGradesMB(courseId),
            ]);

            return {
              assignments: assignmentResponse.items,
              announcements: announcementResponse.items,
              grades: gradeResponse.grades,
            };
          }),
        );

        const assignments = courseResults.flatMap(
          (result) => result.assignments,
        );

        const announcements = courseResults
          .flatMap((result) => result.announcements)
          .filter((announcement) => announcement.is_published)
          .sort(
            (first, second) =>
              new Date(
                second.published_at ?? second.created_at,
              ).getTime() -
              new Date(
                first.published_at ?? first.created_at,
              ).getTime(),
          )
          .slice(0, 5);

        const grades = courseResults
          .flatMap((result) => result.grades)
          .sort(
            (first, second) =>
              new Date(second.graded_at).getTime() -
              new Date(first.graded_at).getTime(),
          )
          .slice(0, 5);

        const publishedAssignments = assignments.filter(
          (assignment) => assignment.status === "published",
        );

        const submissionResponses = await Promise.all(
          publishedAssignments.map((assignment) =>
            getMyAssignmentSubmissionsMB(assignment.id, 1, 100),
          ),
        );

        const allSubmissions = submissionResponses.flatMap(
          (response) => response.items,
        );

        const pendingSubmissions = publishedAssignments
          .filter((assignment) => {
            const submissions = allSubmissions.filter(
              (submission) =>
                submission.assignment_id === assignment.id,
            );

            return (
              submissions.length === 0 ||
              submissions.every(
                (submission) =>
                  submission.status === "returned",
              )
            );
          })
          .map((assignment) => ({
            id: 0,
            assignment_id: assignment.id,
            student_id: 0,
            attempt_number: 0,
            text_answer: null,
            submitted_at: "",
            is_late: false,
            status: "submitted" as const,
            created_at: "",
            updated_at: "",
          }));

        if (isMountedMB) {
          setData({
            learningOverview,
            assignments: publishedAssignments,
            pendingSubmissions,
            grades,
            announcements,
            unreadNotifications: getUnreadCountMB(
              notificationCount,
            ),
          });
        }
      } catch (requestError) {
        if (isMountedMB) {
          setError(handleApiErrorMB(requestError));
        }
      } finally {
        if (isMountedMB) {
          setIsLoading(false);
        }
      }
    }

    void loadStudentDashboardMB();

    return () => {
      isMountedMB = false;
    };
  }, []);

  if (isLoading) {
    return <p>Loading student dashboard...</p>;
  }

  return (
    <section className="page-section">
      <header className="page-header">
        <div>
          <h1>Student Dashboard</h1>
          <p>Your learning activity and course progress.</p>
        </div>

        <Link to="/student/notifications">
          Notifications ({data.unreadNotifications})
        </Link>
      </header>

      {error && (
        <p className="form-error">{error}</p>
      )}

      <div className="dashboard-stats">
        <article className="data-card">
          <h2>Enrolled courses</h2>
          <p>{data.learningOverview.length}</p>
        </article>

        <article className="data-card">
          <h2>Pending assignments</h2>
          <p>{data.pendingSubmissions.length}</p>
        </article>

        <article className="data-card">
          <h2>Recent grades</h2>
          <p>{data.grades.length}</p>
        </article>

        <article className="data-card">
          <h2>Unread notifications</h2>
          <p>{data.unreadNotifications}</p>
        </article>
      </div>

      <h2>My learning progress</h2>

      {data.learningOverview.length === 0 ? (
        <p>No active course enrollments found.</p>
      ) : (
        <div className="course-grid">
          {data.learningOverview.map((course) => (
            <article
              className="course-card"
              key={course.course_id}
            >
              <h3>{course.course_title}</h3>

              <p>
                Progress: {course.progress_percentage}%
              </p>

              <p>
                Completed lessons: {course.completed_lessons} /{" "}
                {course.total_lessons}
              </p>

              <p>
                Last accessed:{" "}
                {course.last_accessed_at
                  ? new Date(
                      course.last_accessed_at,
                    ).toLocaleString()
                  : "Not accessed yet"}
              </p>

              <Link
                to={`/student/courses/${course.course_id}/learn`}
              >
                Continue learning
              </Link>
            </article>
          ))}
        </div>
      )}

      <h2>Upcoming and pending assignments</h2>

      {data.pendingSubmissions.length === 0 ? (
        <p>No pending assignments found.</p>
      ) : (
        <div className="data-list">
          {data.pendingSubmissions.map((item) => {
            const assignment = data.assignments.find(
              (candidate) =>
                candidate.id === item.assignment_id,
            );

            if (!assignment) return null;

            return (
              <article
                className="data-card"
                key={assignment.id}
              >
                <h3>{assignment.title}</h3>

                <p>
                  Due date:{" "}
                  {assignment.due_date
                    ? new Date(
                        assignment.due_date,
                      ).toLocaleString()
                    : "No deadline"}
                </p>

                <Link
                  to={`/student/assignments/${assignment.id}`}
                >
                  View assignment
                </Link>
              </article>
            );
          })}
        </div>
      )}

      <h2>Recent grades</h2>

      {data.grades.length === 0 ? (
        <p>No grades available yet.</p>
      ) : (
        <div className="data-list">
          {data.grades.map((grade) => (
            <article
              className="data-card"
              key={grade.id}
            >
              <h3>Submission #{grade.submission_id}</h3>
              <p>Score: {grade.score}</p>
              <p>Feedback: {grade.feedback || "No feedback"}</p>
              <p>
                Graded at:{" "}
                {new Date(grade.graded_at).toLocaleString()}
              </p>
            </article>
          ))}
        </div>
      )}

      <h2>Recent announcements</h2>

      {data.announcements.length === 0 ? (
        <p>No recent announcements.</p>
      ) : (
        <div className="data-list">
          {data.announcements.map((announcement) => (
            <article
              className="data-card"
              key={announcement.id}
            >
              <h3>{announcement.title}</h3>
              <p>{announcement.content}</p>
              <p>
                Published:{" "}
                {announcement.published_at
                  ? new Date(
                      announcement.published_at,
                    ).toLocaleString()
                  : "Not specified"}
              </p>
              <Link
                to={`/student/courses/${announcement.course_id}/announcements`}
              >
                View course announcements
              </Link>
            </article>
          ))}
        </div>
      )}
    </section>
  );
}
