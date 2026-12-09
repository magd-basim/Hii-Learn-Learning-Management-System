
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
  StudentLearningOverviewMB,
  GradeMB,
  AnnouncementMB,
} from "../types/studentTypes";

import { handleApiErrorMB } from "../../../lib/axios";

import "../student-workspace.css";

type DashboardDataMB = {
  learningOverview: StudentLearningOverviewMB[];
  pendingAssignments: AssignmentMB[];
  grades: GradeMB[];
  announcements: AnnouncementMB[];
  unreadNotifications: number;
};

const initialDashboardDataMB: DashboardDataMB = {
  learningOverview: [],
  pendingAssignments: [],
  grades: [],
  announcements: [],
  unreadNotifications: 0,
};

export default function StudentDashboardPageMB() {
  const [data, setData] = useState<DashboardDataMB>(
    initialDashboardDataMB,
  );

  const [error, setError] = useState("");
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    let isMountedMB = true;

    async function loadStudentDashboardMB() {
      setIsLoading(true);
      setError("");

      try {
        const [
          enrollmentResponseMB,
          learningOverviewMB,
          notificationCountMB,
        ] = await Promise.all([
          getMyEnrollmentsMB(1, 100, "active"),
          getStudentLearningOverviewMB(),
          getUnreadNotificationCountMB(),
        ]);

        const courseIdsMB = enrollmentResponseMB.items.map(
          (enrollment) => enrollment.course_id,
        );

        const courseResultsMB = await Promise.all(
          courseIdsMB.map(async (courseId) => {
            const [
              assignmentResponseMB,
              announcementResponseMB,
              gradeResponseMB,
            ] = await Promise.all([
              getStudentAssignmentsForCourseMB(courseId),
              getCourseAnnouncementsMB(courseId, 1, 5),
              getMyCourseGradesMB(courseId),
            ]);

            return {
              assignments: assignmentResponseMB.items,
              announcements: announcementResponseMB.items,
              grades: gradeResponseMB.grades,
            };
          }),
        );

        const assignmentsMB = courseResultsMB
          .flatMap((result) => result.assignments)
          .filter((assignment) => assignment.status === "published");

        const announcementsMB = courseResultsMB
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

        const gradesMB = courseResultsMB
          .flatMap((result) => result.grades)
          .sort(
            (first, second) =>
              new Date(second.graded_at).getTime() -
              new Date(first.graded_at).getTime(),
          )
          .slice(0, 5);

        const submissionResponsesMB = await Promise.all(
          assignmentsMB.map((assignment) =>
            getMyAssignmentSubmissionsMB(assignment.id, 1, 100),
          ),
        );

        const pendingAssignmentsMB = assignmentsMB.filter(
          (_assignment, index) => {
            const submissionsMB =
              submissionResponsesMB[index].items;

            if (submissionsMB.length === 0) {
              return true;
            }

            const latestSubmissionMB = [...submissionsMB].sort(
              (first, second) =>
                second.attempt_number - first.attempt_number,
            )[0];

            return latestSubmissionMB.status === "returned";
          },
        );

        const unreadNotificationsMB =
          notificationCountMB.unread_count ??
          notificationCountMB.count ??
          notificationCountMB.total ??
          0;

        if (isMountedMB) {
          setData({
            learningOverview: learningOverviewMB,
            pendingAssignments: pendingAssignmentsMB,
            grades: gradesMB,
            announcements: announcementsMB,
            unreadNotifications: unreadNotificationsMB,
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
    return (
      <section className="student-page">
        <header className="student-page-heading">
          <div>
            <span className="student-eyebrow">
              STUDENT SPACE
            </span>
            <h1>My learning dashboard</h1>
            <p>Preparing your learning overview...</p>
          </div>
        </header>

        <div
          className="student-stats-grid"
          aria-label="Loading student dashboard"
          aria-busy="true"
        >
          {Array.from({ length: 4 }).map((_, index) => (
            <div
              className="student-stat-card student-skeleton-card"
              key={index}
            >
              <span />
              <span />
            </div>
          ))}
        </div>
      </section>
    );
  }

  return (
    <section className="student-page">
      <header className="student-page-heading">
        <div>
          <span className="student-eyebrow">
            STUDENT SPACE
          </span>
          <h1>My learning dashboard</h1>
          <p>
            Keep track of your courses, assignments, and recent
            learning activity.
          </p>
        </div>

        <Link
          className="student-primary-action"
          to="/student/courses"
        >
          Explore my courses
        </Link>
      </header>

      {error && (
        <div className="student-alert" role="alert">
          <strong>Some dashboard information could not be loaded.</strong>
          <p>{error}</p>
        </div>
      )}

      <section className="student-stats-grid" aria-label="Learning summary">
        <article className="student-stat-card">
          <span className="student-stat-symbol" aria-hidden="true">
            C
          </span>
          <div>
            <p>Enrolled courses</p>
            <strong>{data.learningOverview.length}</strong>
          </div>
        </article>

        <article className="student-stat-card">
          <span className="student-stat-symbol" aria-hidden="true">
            A
          </span>
          <div>
            <p>Pending assignments</p>
            <strong>{data.pendingAssignments.length}</strong>
          </div>
        </article>

        <article className="student-stat-card">
          <span className="student-stat-symbol" aria-hidden="true">
            G
          </span>
          <div>
            <p>Recent grades</p>
            <strong>{data.grades.length}</strong>
          </div>
        </article>

        <article className="student-stat-card student-stat-card-accent">
          <span className="student-stat-symbol" aria-hidden="true">
            N
          </span>
          <div>
            <p>Unread notifications</p>
            <strong>{data.unreadNotifications}</strong>
          </div>
        </article>
      </section>

      <section className="student-content-section">
        <div className="student-section-heading">
          <div>
            <h2>Continue learning</h2>
            <p>Your active courses and their current progress.</p>
          </div>

          <Link
            className="student-text-link"
            to="/student/courses"
          >
            View all courses
          </Link>
        </div>

        {data.learningOverview.length === 0 ? (
          <div className="student-empty-state">
            <span aria-hidden="true">C</span>
            <h3>No active courses</h3>
            <p>
              You do not have any active course progress to display.
            </p>
            <Link
              className="student-secondary-action"
              to="/courses"
            >
              Browse course catalog
            </Link>
          </div>
        ) : (
          <div className="student-course-grid">
            {data.learningOverview.slice(0, 4).map((course) => {
              const progressMB = Math.min(
                100,
                Math.max(0, Number(course.progress_percentage) || 0),
              );

              return (
                <article
                  className="student-course-card"
                  key={course.course_id}
                >
                  <div className="student-course-card-top">
                    <span className="student-course-label">
                      MY COURSE
                    </span>
                    <span className="student-course-progress-value">
                      {course.progress_percentage}%
                    </span>
                  </div>

                  <h3>{course.course_title}</h3>

                  <div
                    className="student-progress-track"
                    role="progressbar"
                    aria-label={`${course.course_title} progress`}
                    aria-valuemin={0}
                    aria-valuemax={100}
                    aria-valuenow={progressMB}
                  >
                    <span
                      className="student-progress-fill"
                      style={{ width: `${progressMB}%` }}
                    />
                  </div>

                  <div className="student-course-progress-meta">
                    <span>
                      {course.completed_lessons} of{" "}
                      {course.total_lessons} lessons completed
                    </span>
                  </div>

                  <p className="student-course-last-access">
                    {course.last_accessed_at
                      ? `Last accessed ${new Date(
                          course.last_accessed_at,
                        ).toLocaleDateString()}`
                      : "Not accessed yet"}
                  </p>

                  <Link
                    className="student-card-action"
                    to={`/student/courses/${course.course_id}/learn`}
                  >
                    Continue learning
                  </Link>
                </article>
              );
            })}
          </div>
        )}
      </section>

      <section className="student-content-section">
        <div className="student-section-heading">
          <div>
            <h2>Assignments to complete</h2>
            <p>
              Published assignments that have not been submitted or
              were returned to you.
            </p>
          </div>

          <Link
            className="student-text-link"
            to="/student/assignments"
          >
            All assignments
          </Link>
        </div>

        {data.pendingAssignments.length === 0 ? (
          <div className="student-inline-empty">
            <strong>No pending assignments.</strong>
            <span>
              There are no assignments waiting for your submission.
            </span>
          </div>
        ) : (
          <div className="student-record-list">
            {data.pendingAssignments.slice(0, 5).map((assignment) => (
              <article
                className="student-record-row"
                key={assignment.id}
              >
                <div>
                  <h3>{assignment.title}</h3>
                  <p>
                    {assignment.due_date
                      ? `Due ${new Date(
                          assignment.due_date,
                        ).toLocaleString()}`
                      : "No deadline specified"}
                  </p>
                </div>

                <Link
                  to={`/student/assignments/${assignment.id}`}
                >
                  View assignment
                </Link>
              </article>
            ))}
          </div>
        )}
      </section>

      <section className="student-content-section">
        <div className="student-section-heading">
          <div>
            <h2>Recent grades</h2>
            <p>Latest grades returned for your submissions.</p>
          </div>

          <Link
            className="student-text-link"
            to="/student/grades"
          >
            View grades
          </Link>
        </div>

        {data.grades.length === 0 ? (
          <div className="student-inline-empty">
            <strong>No grades available yet.</strong>
            <span>
              Your grades will appear here after your submissions
              have been graded.
            </span>
          </div>
        ) : (
          <div className="student-record-list">
            {data.grades.map((grade) => (
              <article
                className="student-record-row"
                key={grade.id}
              >
                <div>
                  <h3>Submission #{grade.submission_id}</h3>
                  <p>
                    Graded{" "}
                    {new Date(grade.graded_at).toLocaleDateString()}
                  </p>
                </div>

                <div className="student-grade-result">
                  <strong>{grade.score}</strong>
                  <span>Score</span>
                </div>
              </article>
            ))}
          </div>
        )}
      </section>

      <section className="student-content-section">
        <div className="student-section-heading">
          <div>
            <h2>Course announcements</h2>
            <p>Recent published announcements from your courses.</p>
          </div>
        </div>

        {data.announcements.length === 0 ? (
          <div className="student-inline-empty">
            <strong>No recent announcements.</strong>
            <span>
              New course announcements will appear here.
            </span>
          </div>
        ) : (
          <div className="student-announcement-list">
            {data.announcements.map((announcement) => (
              <article
                className="student-announcement-card"
                key={announcement.id}
              >
                <div>
                  <span className="student-announcement-label">
                    COURSE ANNOUNCEMENT
                  </span>
                  <h3>{announcement.title}</h3>
                  <p>{announcement.content}</p>
                  <time
                    dateTime={
                      announcement.published_at ??
                      announcement.created_at
                    }
                  >
                    {new Date(
                      announcement.published_at ??
                      announcement.created_at,
                    ).toLocaleDateString()}
                  </time>
                </div>

                <Link
                  to={`/student/courses/${announcement.course_id}/announcements`}
                >
                  View course
                </Link>
              </article>
            ))}
          </div>
        )}
      </section>
    </section>
  );
}
