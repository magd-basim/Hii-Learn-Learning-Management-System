
import { useEffect, useState } from "react";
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

import {
  getCurrentUserPermissionsMB,
} from "../../auth/api/authApi";

import {
  useAuthMB,
} from "../../auth/context/AuthContext";

import apiClientMB, {
  handleApiErrorMB,
} from "../../../lib/axios";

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

  const canCreateCourseMB =
    hasPermissionMB("course.create");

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
        const courseResponse =
          await getInstructorCoursesMB();

        const summaries = await Promise.all(
          courseResponse.items.map(async (course) => {
            const permissions =
              await getCurrentUserPermissionsMB(
                "course",
                course.id,
              );

            const permissionCodes = permissions.map(
              (item) => item.code,
            );

            const canReadAssignments =
              permissionCodes.includes("assignment.read");

            const canReadStudents =
              permissionCodes.includes("enrollment.read");

            const canReadSubmissions =
              permissionCodes.includes("submission.read");

            const [
              assignmentResponse,
              studentResponse,
            ] = await Promise.all([
              canReadAssignments
                ? getCourseAssignmentsMB(course.id, 1, 100)
                : Promise.resolve({
                    items: [] as AssignmentMB[],
                  }),

              canReadStudents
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

            const submissionResponses =
              canReadSubmissions
                ? await Promise.all(
                    assignmentResponse.items.map((assignment) =>
                      getAssignmentSubmissionsMB(
                        assignment.id,
                        1,
                        100,
                      ),
                    ),
                  )
                : [];

            const submissions = submissionResponses.flatMap(
              (response) => response.items,
            );

            return {
              course,
              studentTotal:
                studentResponse?.data.total ?? 0,
              assignments: assignmentResponse.items,
              submissions,
              permissions: permissionCodes,
            };
          }),
        );

        if (isMountedMB) {
          setCourseSummaries(summaries);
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

  if (isLoading) {
    return <p>Loading instructor dashboard...</p>;
  }

  const allAssignments = courseSummaries.flatMap(
    (summary) => summary.assignments,
  );

  const allSubmissions = courseSummaries.flatMap(
    (summary) => summary.submissions,
  );

  const totalCourseEnrollments = courseSummaries.reduce(
    (total, summary) => total + summary.studentTotal,
    0,
  );

  const activeAssignments = allAssignments.filter(
    (assignment) => assignment.status === "published",
  ).length;

  const pendingSubmissions = allSubmissions.filter(
    (submission) =>
      submission.status === "submitted" ||
      submission.status === "under_review",
  );

  const recentlyGradedSubmissions = allSubmissions
    .filter((submission) => submission.status === "graded")
    .sort(
      (first, second) =>
        new Date(second.updated_at).getTime() -
        new Date(first.updated_at).getTime(),
    )
    .slice(0, 5);

  function canReviewSubmissionMB(
    submission: SubmissionMB,
  ) {
    return courseSummaries.some(
      (summary) =>
        summary.permissions.includes("submission.grade") &&
        summary.assignments.some(
          (assignment) =>
            assignment.id === submission.assignment_id,
        ),
    );
  }

  return (
    <section className="page-section">
      <header className="page-header">
        <div>
          <h1>Instructor Dashboard</h1>
          <p>
            Overview of your courses and learning activities.
          </p>
        </div>

        {canCreateCourseMB && (
          <Link to="/instructor/courses/create">
            Create course
          </Link>
        )}
      </header>

      {error && (
        <p className="form-error">{error}</p>
      )}

      <div className="dashboard-stats">
        <article className="data-card">
          <h2>Assigned courses</h2>
          <p>{courseSummaries.length}</p>
        </article>

        <article className="data-card">
          <h2>Total course enrollments</h2>
          <p>{totalCourseEnrollments}</p>
        </article>

        <article className="data-card">
          <h2>Active assignments</h2>
          <p>{activeAssignments}</p>
        </article>

        <article className="data-card">
          <h2>Pending submissions</h2>
          <p>{pendingSubmissions.length}</p>
        </article>
      </div>

      <h2>My courses</h2>

      {courseSummaries.length === 0 ? (
        <p>No assigned courses were returned.</p>
      ) : (
        <div className="course-grid">
          {courseSummaries.map((summary) => {
            const permissions = summary.permissions;

            return (
              <article
                className="course-card"
                key={summary.course.id}
              >
                <h3>{summary.course.title}</h3>

                <p>
                  Course enrollments: {summary.studentTotal}
                </p>

                <p>
                  Assignments: {summary.assignments.length}
                </p>

                <p>
                  Pending submissions:{" "}
                  {
                    summary.submissions.filter(
                      (submission) =>
                        submission.status === "submitted" ||
                        submission.status === "under_review",
                    ).length
                  }
                </p>

                <div className="form-actions">
                  {permissions.includes("course.update") && (
                    <>
                      <Link
                        to={`/instructor/courses/${summary.course.id}/edit`}
                      >
                        Edit course
                      </Link>

                      <Link
                        to={`/instructor/courses/${summary.course.id}/content`}
                      >
                        Manage content
                      </Link>
                    </>
                  )}

                  {permissions.includes("enrollment.read") && (
                    <Link
                      to={`/instructor/courses/${summary.course.id}/students`}
                    >
                      Students
                    </Link>
                  )}

                  {permissions.includes("assignment.read") && (
                    <Link
                      to={`/instructor/courses/${summary.course.id}/assignments`}
                    >
                      Assignments
                    </Link>
                  )}

                  {permissions.includes("course.read") && (
                    <Link
                      to={`/instructor/courses/${summary.course.id}/progress`}
                    >
                      Student progress
                    </Link>
                  )}
                </div>
              </article>
            );
          })}
        </div>
      )}

      <h2>Pending submissions</h2>

      {pendingSubmissions.length === 0 ? (
        <p>No pending submissions.</p>
      ) : (
        <div className="data-list">
          {pendingSubmissions.slice(0, 10).map((submission) => (
            <article
              className="data-card"
              key={submission.id}
            >
              <h3>Submission #{submission.id}</h3>

              <p>Student ID: {submission.student_id}</p>
              <p>Assignment ID: {submission.assignment_id}</p>
              <p>Status: {submission.status}</p>

              {canReviewSubmissionMB(submission) && (
                <Link
                  to={`/instructor/submissions/${submission.id}/grade`}
                >
                  Review submission
                </Link>
              )}
            </article>
          ))}
        </div>
      )}

      <h2>Recently graded submissions</h2>

      {recentlyGradedSubmissions.length === 0 ? (
        <p>No graded submissions yet.</p>
      ) : (
        <div className="data-list">
          {recentlyGradedSubmissions.map((submission) => (
            <article
              className="data-card"
              key={submission.id}
            >
              <h3>Submission #{submission.id}</h3>

              <p>Student ID: {submission.student_id}</p>
              <p>Assignment ID: {submission.assignment_id}</p>

              <p>
                Updated:{" "}
                {new Date(
                  submission.updated_at,
                ).toLocaleString()}
              </p>
            </article>
          ))}
        </div>
      )}
    </section>
  );
}
