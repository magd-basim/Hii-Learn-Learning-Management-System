import { useEffect, useState } from "react";
import { Link } from "react-router-dom";

import { getCoursesMB } from "../../courses/api/courseApi";

import type {
  CourseMB,
  CourseListResponseMB,
} from "../../courses/types/courseTypes";

import CourseListMB from "../../courses/components/CourseList";

import ErrorStateMB from "../../../components/feedback/ErrorState";
import EmptyStateMB from "../../../components/feedback/EmptyState";
import SkeletonMB from "../../../components/feedback/Skeleton";

import { handleApiErrorMB } from "../../../lib/axios";

import "./home.css";

export default function HomePageMB() {
  const [courses, setCourses] = useState<CourseMB[]>([]);
  const [error, setError] = useState("");
  const [isLoading, setIsLoading] = useState(true);
  const [reloadKey, setReloadKey] = useState(0);

  useEffect(() => {
    let isMountedMB = true;

    async function loadFeaturedCoursesMB() {
      setIsLoading(true);
      setError("");

      try {
        const result: CourseListResponseMB =
          await getCoursesMB({
            page: 1,
            page_size: 3,
          });

        if (isMountedMB) {
          setCourses(result.items);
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

    void loadFeaturedCoursesMB();

    return () => {
      isMountedMB = false;
    };
  }, [reloadKey]);

  return (
    <div className="home-page">
      <section className="home-hero">
        <div className="home-hero-content">
          <span className="home-eyebrow">
            HII LEARN LEARNING PLATFORM
          </span>

          <h1>
            Learn new skills.
            <br />
            Build your future.
          </h1>

          <p>
            Discover courses, learn from structured lessons,
            complete assignments, and track your learning progress
            in one place.
          </p>

          <div className="home-hero-actions">
            <Link
              to="/courses"
              className="home-primary-link"
            >
              Explore Courses
            </Link>

            <Link
              to="/register"
              className="home-secondary-link"
            >
              Create Account
            </Link>
          </div>
        </div>

        <div className="home-hero-panel">
          <div className="home-panel-icon">
            HL
          </div>

          <h2>Your learning journey</h2>

          <p>
            Learn at your own pace and follow your progress
            from enrollment to course completion.
          </p>

          <ul>
            <li>Structured course content</li>
            <li>Assignments and grading</li>
            <li>Progress tracking</li>
            <li>Course certificates</li>
          </ul>
        </div>
      </section>

      <section className="home-benefits">
        <div>
          <span>01</span>
          <h2>Learn</h2>
          <p>
            Access course materials and follow lessons
            in an organized learning environment.
          </p>
        </div>

        <div>
          <span>02</span>
          <h2>Practice</h2>
          <p>
            Complete assignments and submit your work
            for instructor review.
          </p>
        </div>

        <div>
          <span>03</span>
          <h2>Progress</h2>
          <p>
            Follow your learning progress and review
            your grades and achievements.
          </p>
        </div>
      </section>

      <section className="home-featured-courses">
        <div className="home-section-heading">
          <div>
            <span className="home-eyebrow">
              START LEARNING
            </span>

            <h2>Explore available courses</h2>

            <p>
              Discover published courses available on Hii Learn.
            </p>
          </div>

          <Link
            to="/courses"
            className="home-view-all"
          >
            View all courses
          </Link>
        </div>

        {isLoading ? (
          <div
            className="course-grid"
            role="status"
            aria-label="Loading courses"
          >
            {Array.from(
              { length: 3 },
              (_, index) => (
                <article
                  className="course-card"
                  key={index}
                  aria-hidden="true"
                >
                  <SkeletonMB
                    variant="rectangle"
                    width="100%"
                    height={160}
                  />

                  <div className="course-card-content">
                    <SkeletonMB
                      variant="text"
                      width="72%"
                      height={20}
                    />

                    <SkeletonMB
                      variant="text"
                      count={3}
                    />

                    <div className="course-card-meta">
                      <SkeletonMB
                        variant="text"
                        width={65}
                        height={24}
                      />

                      <SkeletonMB
                        variant="text"
                        width={65}
                        height={24}
                      />
                    </div>

                    <SkeletonMB
                      variant="rectangle"
                      width={110}
                      height={40}
                    />
                  </div>
                </article>
              )
            )}
          </div>
        ) : error ? (
          <ErrorStateMB
            message={error}
            onRetry={() => {
              setReloadKey((value) => value + 1);
            }}
          />
        ) : courses.length > 0 ? (
          <CourseListMB courses={courses} />
        ) : (
          <EmptyStateMB
            title="No published courses yet"
            description="Published courses will appear here when they become available."
          />
        )}
      </section>

      <section className="home-cta">
        <div>
          <h2>Ready to start learning?</h2>

          <p>
            Create your account and explore the available courses.
          </p>
        </div>

        <Link
          to="/register"
          className="home-primary-link"
        >
          Join Hii Learn
        </Link>
      </section>
    </div>
  );
}