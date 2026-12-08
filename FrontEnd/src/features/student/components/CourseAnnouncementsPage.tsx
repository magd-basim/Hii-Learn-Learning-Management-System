import { useEffect, useState } from "react";
import { Link, useParams } from "react-router-dom";

import { handleApiErrorMB } from "../../../lib/axios";
import { getCourseAnnouncementsMB } from "../api/studentApi";

import type {
  AnnouncementMB,
  PaginatedResponseMB,
} from "../types/studentTypes";

export default function CourseAnnouncementsPageMB() {
  const { courseId } = useParams();

  const [announcements, setAnnouncements] =
    useState<AnnouncementMB[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    async function loadAnnouncementsMB() {
      if (!courseId || !Number.isInteger(Number(courseId))) {
        setError("Invalid course identifier.");
        setLoading(false);
        return;
      }

      try {
        setLoading(true);
        setError("");

        const response: PaginatedResponseMB<AnnouncementMB> =
          await getCourseAnnouncementsMB(Number(courseId));

        setAnnouncements(response.items);
      } catch (requestError) {
        setError(handleApiErrorMB(requestError));
      } finally {
        setLoading(false);
      }
    }

    loadAnnouncementsMB();
  }, [courseId]);

  if (loading) {
    return <div className="page-loading">Loading announcements...</div>;
  }

  if (error) {
    return <div className="error-state">{error}</div>;
  }

  return (
    <section className="page-container">
      <div className="page-header">
        <h1>Course announcements</h1>

        <Link
          className="ui-button ui-button-secondary"
          to={`/student/courses/${courseId}/learn`}
        >
          Back to course
        </Link>
      </div>

      {announcements.length === 0 ? (
        <div className="empty-state">
          No published announcements are available.
        </div>
      ) : (
        <div className="data-list">
          {announcements.map((announcement) => (
            <article className="data-card" key={announcement.id}>
              <h2>{announcement.title}</h2>

              <p>{announcement.content}</p>

              <small>
                Published:{" "}
                {announcement.published_at
                  ? new Date(
                      announcement.published_at,
                    ).toLocaleString()
                  : "Not specified"}
              </small>
            </article>
          ))}
        </div>
      )}
    </section>
  );
}