import { useEffect, useMemo, useState } from "react";
import { Link } from "react-router-dom";

import type { CourseMB } from "../../courses/types/courseTypes";
import type {
  AssignmentMB,
  SubmissionMB,
} from "../types/instructorTypes";

import {
  getInstructorCoursesMB,
  getCourseAssignmentsMB,
  getAssignmentSubmissionsMB,
} from "../api/instructorApi";

import { getCurrentUserPermissionsMB } from "../../auth/api/authApi";
import { useAuthMB } from "../../auth/context/AuthContext";

import apiClientMB, {
  handleApiErrorMB,
} from "../../../lib/axios";

import "../instructor.css";

type StudentListResponseMB = {
  items: unknown[];
  total: number;
  page: number;
  page_size: number;
  pages: number;
};

type InstructorCourseSummaryMB = {
  course: CourseMB;
  studentTotal: number;
  assignments: AssignmentMB[];
  submissions: SubmissionMB[];
  permissions: string[];
};

export default function InstructorDashboardPageMB() {
  const { hasPermissionMB } = useAuthMB();

  const canCreateCourseMB = hasPermissionMB("course.create");

  const [courseSummaries, setCourseSummaries] = useState<
    InstructorCourseSummaryMB[]
  >([]);

  const [error, setError] = useState("");
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    let isMountedMB = true;

    async function loadInstructorDashboardMB() {
      setIsLoading(true);
      setError("");

      try {
        const courseResponse = await getInstructorCoursesMB();

        const summariesMB = await Promise.all(
          courseResponse.items.map(async (course) => {
            const permissionItemsMB =
              await getCurrentUserPermissionsMB("course", course.id);

            const permissionCodesMB = permissionItemsMB.map(
              (permission) => permission.code,
            );

            const canReadAssignmentsMB =
              permissionCodesMB.includes("assignment.read");

            const canReadStudentsMB =
              permissionCodesMB.includes("enrollment.read");

            const canReadSubmissionsMB =
              permissionCodesMB.includes("submission.read");

            const [assignmentResponseMB, studentResponseMB] =
              await Promise.all([
                canReadAssignmentsMB
                  ? getCourseAssignmentsMB(course.id, 1, 100)
                  : Promise.resolve({
                      items: [] as AssignmentMB[],
                    }),

                canReadStudentsMB
                  ? apiClientMB.get<StudentListResponseMB>(
                      `/courses/${course.id}/students`,
                      {
                        params: {
                          page: 1,
                          page_size: 1,
                        },
                      },
                    )
                  : Promise.resolve(null),
              ]);

            const submissionResponsesMB = canReadSubmissionsMB
              ? await Promise.all(
                  assignmentResponseMB.items.map((assignment) =>
                    getAssignmentSubmissionsMB(
                      assignment.id,
                      1,
                      100,
                    ),
                  ),
                )
              : [];

            return {
              course,
              studentTotal: studentResponseMB?.data.total ?? 0,
              assignments: assignmentResponseMB.items,
              submissions: submissionResponsesMB.flatMap(
                (response) => response.items,
              ),
              permissions: permissionCodesMB,
            };
          }),
        );

        if (isMountedMB) {
          setCourseSummaries(summariesMB);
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

    void loadInstructorDashboardMB();

    return () => {
      isMountedMB = false;
    };
  }, []);

  const dashboardStatisticsMB = useMemo(() => {
    const allAssignmentsMB = courseSummaries.flatMap(
      (summary) => summary.assignments,
    );

    const allSubmissionsMB = courseSummaries.flatMap(
      (summary) => summary.submissions,
    );

    const pendingSubmissionsMB = allSubmissionsMB.filter(
      (submission) =>
        submission.status === "submitted" ||
        submission.status === "under_review",
    );

    const recentlyGradedSubmissionsMB = allSubmissionsMB
      .filter((submission) => submission.status === "graded")
      .sort(
        (first, second) =>
          new Date(second.updated_at).getTime() -
          new Date(first.updated_at).getTime(),
      )
      .slice(0, 5);

    const recentActivityMB = [
      ...courseSummaries.map((summary) => ({
        key: `course-${summary.course.id}`,
        title: summary.course.title,
        description: "Course information updated",
        date: summary.course.updated_at,
        courseId: summary.course.id,
        path: `/instructor/courses/${summary.course.id}/edit`,
      })),

      ...allAssignmentsMB.map((assignment) => ({
        key: `assignment-${assignment.id}`,
        title: assignment.title,
        description: `Assignment ${assignment.status}`,
        date: assignment.updated_at,
        courseId: assignment.course_id,
        path: `/instructor/courses/${assignment.course_id}/assignments`,
      })),

      ...allSubmissionsMB.map((submission) => ({
        key: `submission-${submission.id}`,
        title: `Submission #${submission.id}`,
        description: `Submission ${submission.status.replace("_", " ")}`,
        date: submission.updated_at,
        courseId:
          allAssignmentsMB.find(
            (assignment) =>
              assignment.id === submission.assignment_id,
          )?.course_id,
        path: `/instructor/submissions/${submission.id}/grade`,
      })),
    ]
      .filter(
        (activity) =>
          activity.date &&
          !Number.isNaN(new Date(activity.date).getTime()),
      )
      .sort(
        (first, second) =>
          new Date(second.date).getTime() -
          new Date(first.date).getTime(),
      )
      .slice(0, 8);

    return {
      totalCourses: courseSummaries.length,

      totalEnrollments: courseSummaries.reduce(
        (total, summary) => total + summary.studentTotal,
        0,
      ),

      activeAssignments: allAssignmentsMB.filter(
        (assignment) => assignment.status === "published",
      ).length,

      pendingSubmissions: pendingSubmissionsMB,

      recentlyGradedSubmissions: recentlyGradedSubmissionsMB,

      recentActivity: recentActivityMB,
    };
  }, [courseSummaries]);

  function canReviewSubmissionMB(
    submission: SubmissionMB,
  ): boolean {
    return courseSummaries.some(
      (summary) =>
        summary.permissions.includes("submission.grade") &&
        summary.assignments.some(
          (assignment) =>
            assignment.id === submission.assignment_id,
        ),
    );
  }

  if (isLoading) {
    return (
      <section className="instructor-page">
        <div className="instructor-page-heading">
          <div>
            <span className="instructor-eyebrow">
              INSTRUCTOR WORKSPACE
            </span>
            <h1>Dashboard</h1>
            <p>Loading your teaching workspace...</p>
          </div>
        </div>

        <div
          className="instructor-stats-grid"
          aria-label="Loading dashboard statistics"
          aria-busy="true"
        >
          {Array.from({ length: 4 }).map((_, index) => (
            <div
              className="instructor-stat-card instructor-skeleton-card"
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
    <section className="instructor-page">
      <header className="instructor-page-heading">
        <div>
          <span className="instructor-eyebrow">
            INSTRUCTOR WORKSPACE
          </span>
          <h1>Dashboard</h1>
          <p>
            Monitor your courses, student activity, and assignment
            submissions.
          </p>
        </div>

        {canCreateCourseMB && (
          <Link
            className="instructor-primary-action"
            to="/instructor/courses/create"
          >
            <span aria-hidden="true">＋</span>
            Create course
          </Link>
        )}
      </header>

      {error && (
        <div className="instructor-alert" role="alert">
          <div>
            <strong>Dashboard data could not be loaded.</strong>
            <p>{error}</p>
          </div>
        </div>
      )}

      <div className="instructor-section-heading">
        <div>
          <h2>Teaching overview</h2>
          <p>A summary of your current teaching activity.</p>
        </div>
      </div>

      <div className="instructor-stats-grid">
        <article className="instructor-stat-card">
          <div className="instructor-stat-icon" aria-hidden="true">
            C
          </div>
          <div>
            <p>Assigned courses</p>
            <strong>{dashboardStatisticsMB.totalCourses}</strong>
          </div>
          <span className="instructor-stat-caption">
            Available to your account
          </span>
        </article>

        <article className="instructor-stat-card">
          <div className="instructor-stat-icon" aria-hidden="true">
            S
          </div>
          <div>
            <p>Course enrollments</p>
            <strong>{dashboardStatisticsMB.totalEnrollments}</strong>
          </div>
          <span className="instructor-stat-caption">
            Across accessible courses
          </span>
        </article>

        <article className="instructor-stat-card">
          <div className="instructor-stat-icon" aria-hidden="true">
            A
          </div>
          <div>
            <p>Active assignments</p>
            <strong>{dashboardStatisticsMB.activeAssignments}</strong>
          </div>
          <span className="instructor-stat-caption">
            Published assignments
          </span>
        </article>

        <article className="instructor-stat-card instructor-stat-card-accent">
          <div className="instructor-stat-icon" aria-hidden="true">
            R
          </div>
          <div>
            <p>Pending submissions</p>
            <strong>
              {dashboardStatisticsMB.pendingSubmissions.length}
            </strong>
          </div>
          <span className="instructor-stat-caption">
            Waiting for review
          </span>
        </article>
      </div>

      <section className="instructor-content-section">
        <div className="instructor-section-heading">
          <div>
            <h2>My courses</h2>
            <p>Manage the courses assigned to you.</p>
          </div>

          <Link
            className="instructor-text-link"
            to="/instructor/courses"
          >
            View all courses
          </Link>
        </div>

        {courseSummaries.length === 0 ? (
          <div className="instructor-empty-state">
            <span className="instructor-empty-icon" aria-hidden="true">
              C
            </span>
            <h3>No courses available</h3>
            <p>
              There are currently no courses assigned to your
              account.
            </p>
            {canCreateCourseMB && (
              <Link
                className="instructor-secondary-action"
                to="/instructor/courses/create"
              >
                Create your first course
              </Link>
            )}
          </div>
        ) : (
          <div className="instructor-course-grid">
            {courseSummaries.slice(0, 4).map((summary) => {
              const pendingCountMB = summary.submissions.filter(
                (submission) =>
                  submission.status === "submitted" ||
                  submission.status === "under_review",
              ).length;

              return (
                <article
                  className="instructor-course-card"
                  key={summary.course.id}
                >
                  <div className="instructor-course-card-top">
                    <span className="instructor-course-label">
                      COURSE
                    </span>
                    <span
                      className={`instructor-status instructor-status-${summary.course.status}`}
                    >
                      {summary.course.status}
                    </span>
                  </div>

                  <h3>{summary.course.title}</h3>

                  <p className="instructor-course-description">
                    {summary.course.short_description ||
                      summary.course.description}
                  </p>

                  <div className="instructor-course-metrics">
                    {summary.permissions.includes("enrollment.read") && (
                      <div>
                        <strong>{summary.studentTotal}</strong>
                        <span>Students</span>
                      </div>
                    )}

                    {summary.permissions.includes("assignment.read") && (
                      <div>
                        <strong>{summary.assignments.length}</strong>
                        <span>Assignments</span>
                      </div>
                    )}

                    {summary.permissions.includes("submission.read") && (
                      <div>
                        <strong>{pendingCountMB}</strong>
                        <span>To review</span>
                      </div>
                    )}
                  </div>

                  <div className="instructor-course-actions">
                    {summary.permissions.includes("course.update") && (
                      <Link
                        to={`/instructor/courses/${summary.course.id}/content`}
                      >
                        Manage content
                      </Link>
                    )}

                    {summary.permissions.includes("assignment.read") && (
                      <Link
                        to={`/instructor/courses/${summary.course.id}/assignments`}
                      >
                        Assignments
                      </Link>
                    )}

                    {summary.permissions.includes("enrollment.read") && (
                      <Link
                        to={`/instructor/courses/${summary.course.id}/students`}
                      >
                        Students
                      </Link>
                    )}

                    {summary.permissions.includes("course.read") && (
                      <Link
                        to={`/instructor/courses/${summary.course.id}/progress`}
                      >
                        Progress
                      </Link>
                    )}
                  </div>
                </article>
              );
            })}
          </div>
        )}
      </section>

      <section className="instructor-content-section">
        <div className="instructor-section-heading">
          <div>
            <h2>Submissions to review</h2>
            <p>
              Submitted work that may require your attention.
            </p>
          </div>
        </div>

        {dashboardStatisticsMB.pendingSubmissions.length === 0 ? (
          <div className="instructor-inline-empty">
            <strong>You're all caught up.</strong>
            <span>There are no pending submissions to review.</span>
          </div>
        ) : (
          <div className="instructor-record-list">
            {dashboardStatisticsMB.pendingSubmissions
              .slice(0, 8)
              .map((submission) => (
                <article
                  className="instructor-record-row"
                  key={submission.id}
                >
                  <div className="instructor-record-main">
                    <span className="instructor-record-icon" aria-hidden="true">
                      S
                    </span>
                    <div>
                      <h3>Submission #{submission.id}</h3>
                      <p>
                        Student #{submission.student_id}
                        <span aria-hidden="true"> · </span>
                        Assignment #{submission.assignment_id}
                      </p>
                    </div>
                  </div>

                  <div className="instructor-record-actions">
                    <span
                      className={`instructor-status instructor-status-${submission.status}`}
                    >
                      {submission.status.replace("_", " ")}
                    </span>

                    {canReviewSubmissionMB(submission) && (
                      <Link
                        to={`/instructor/submissions/${submission.id}/grade`}
                      >
                        Review
                      </Link>
                    )}
                  </div>
                </article>
              ))}
          </div>
        )}
      </section>

      <section className="instructor-content-section">
        <div className="instructor-section-heading">
          <div>
            <h2>Recently graded</h2>
            <p>Your latest graded submissions.</p>
          </div>
        </div>

        {dashboardStatisticsMB.recentlyGradedSubmissions.length ===
        0 ? (
          <div className="instructor-inline-empty">
            <strong>No graded submissions yet.</strong>
            <span>
              Graded submissions will appear here when available.
            </span>
          </div>
        ) : (
          <div className="instructor-record-list">
            {dashboardStatisticsMB.recentlyGradedSubmissions.map(
              (submission) => (
                <article
                  className="instructor-record-row"
                  key={submission.id}
                >
                  <div className="instructor-record-main">
                    <span className="instructor-record-icon" aria-hidden="true">
                      ✓
                    </span>
                    <div>
                      <h3>Submission #{submission.id}</h3>
                      <p>
                        Student #{submission.student_id}
                        <span aria-hidden="true"> · </span>
                        Assignment #{submission.assignment_id}
                      </p>
                    </div>
                  </div>

                  <div className="instructor-record-meta">
                    <span className="instructor-status instructor-status-graded">
                      Graded
                    </span>
                    <time dateTime={submission.updated_at}>
                      {new Date(
                        submission.updated_at,
                      ).toLocaleDateString()}
                    </time>
                  </div>
                </article>
              ),
            )}
          </div>
        )}
      </section>

      <section className="instructor-content-section">
        <div className="instructor-section-heading">
          <div>
            <h2>Recent course activity</h2>
            <p>
              Recent changes recorded in your accessible course data.
            </p>
          </div>
        </div>

        {dashboardStatisticsMB.recentActivity.length === 0 ? (
          <div className="instructor-inline-empty">
            <strong>No recent activity available.</strong>
            <span>
              Updated course, assignment, and submission records
              will appear here.
            </span>
          </div>
        ) : (
          <div className="instructor-record-list">
            {dashboardStatisticsMB.recentActivity.map((activityMB) => (
              <article
                className="instructor-record-row"
                key={activityMB.key}
              >
                <div className="instructor-record-main">
                  <div>
                    <h3>{activityMB.title}</h3>
                    <p>{activityMB.description}</p>
                  </div>
                </div>

                <div className="instructor-record-meta">
                  <time dateTime={activityMB.date}>
                    {new Date(activityMB.date).toLocaleString()}
                  </time>

                  <Link to={activityMB.path}>
                    Open
                  </Link>
                </div>
              </article>
            ))}
          </div>
        )}
      </section>
    </section>
  );
}