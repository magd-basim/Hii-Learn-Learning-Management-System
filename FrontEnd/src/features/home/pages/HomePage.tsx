import {
  useEffect,
  useState,
  type ReactNode,
} from "react";
import { Link } from "react-router-dom";
import { motion, useReducedMotion } from "motion/react";
import {
  ArrowRight,
  ArrowUpRight,
  BookOpen,
} from "lucide-react";
import ScrollExperienceMB from "../components/experience/ScrollExperienceMB";
import ScrollProgressMB from "../components/experience/ScrollProgressMB";
import {
  KnowledgeSkillsExperienceMB,
  AchievementDeveloperExperienceMB,
} from "../components/experience/LearningWorldMB";
import { getCoursesMB } from "../../courses/api/courseApi";
import type { CourseMB } from "../../courses/types/courseTypes";

import ErrorStateMB from "../../../components/feedback/ErrorState";
import EmptyStateMB from "../../../components/feedback/EmptyState";

import { handleApiErrorMB } from "../../../lib/axios";

import "./home.css";

const featuredCourseLimitMB = 6;

function revealVariantsMB(reducedMotionMB: boolean) {
  if (reducedMotionMB) {
    return {
      hidden: { opacity: 1, y: 0 },
      visible: { opacity: 1, y: 0 },
    };
  }

  return {
    hidden: { opacity: 0, y: 28 },
    visible: {
      opacity: 1,
      y: 0,
      transition: {
        duration: 0.65,
        ease: "easeOut" as const,
      },
    },
  };
}

function RevealMB({
  children,
  className,
  delay = 0,
}: {
  children: ReactNode;
  className?: string;
  delay?: number;
}) {
  const reducedMotionMB = useReducedMotion();

  return (
    <motion.div
      className={className}
      variants={revealVariantsMB(Boolean(reducedMotionMB))}
      initial="hidden"
      whileInView="visible"
      viewport={{ once: true, amount: 0.15 }}
      transition={{ delay }}
    >
      {children}
    </motion.div>
  );
}

function FeaturedCourseCardMB({
  course,
  index,
}: {
  course: CourseMB;
  index: number;
}) {
  const [imageErrorMB, setImageErrorMB] = useState(false);

  const levelLabelMB = course.level
    .replaceAll("_", " ")
    .replace(/\b\w/g, (letter) => letter.toUpperCase());

  const coursePriceMB = course.is_free
    ? "Free"
    : String(course.price);

  return (
    <motion.article
      className="home-course-card"
      initial={{ opacity: 0, y: 22 }}
      whileInView={{ opacity: 1, y: 0 }}
      viewport={{ once: true, amount: 0.15 }}
      transition={{ duration: 0.55, delay: index * 0.08 }}
      whileHover={{ y: -7 }}
    >
      <Link
        to={`/courses/${course.slug}`}
        className="home-course-image-link"
        aria-label={`View ${course.title}`}
      >
        <div className="home-course-image">
          {course.thumbnail_url && !imageErrorMB ? (
            <img
              src={course.thumbnail_url}
              alt={`${course.title} course`}
              loading="lazy"
              decoding="async"
              onError={() => setImageErrorMB(true)}
            />
          ) : (
            <div className="home-course-image-placeholder">
              <BookOpen size={38} strokeWidth={1.4} />
              <span>Hii Learn</span>
            </div>
          )}

          <span className="home-course-level">
            {levelLabelMB}
          </span>
        </div>
      </Link>

      <div className="home-course-body">
        <div className="home-course-language">
          <span className="home-status-dot" />
          {course.language.toUpperCase()}
        </div>

        <h3>
          <Link to={`/courses/${course.slug}`}>
            {course.title}
          </Link>
        </h3>

        <p>
          {course.short_description ||
            course.description ||
            "Explore this course and discover its learning content."}
        </p>

        <div className="home-course-footer">
          <span className="home-course-price">
            {coursePriceMB}
          </span>

          <Link
            to={`/courses/${course.slug}`}
            className="home-course-link"
            aria-label={`Explore ${course.title}`}
          >
            <ArrowUpRight size={19} />
          </Link>
        </div>
      </div>
    </motion.article>
  );
}

function HomePageMB() {
  const [coursesMB, setCoursesMB] = useState<CourseMB[]>([]);
  const [isLoadingMB, setIsLoadingMB] = useState(true);
  const [errorMB, setErrorMB] = useState("");
  const [reloadKeyMB, setReloadKeyMB] = useState(0);

  useEffect(() => {
    let isMountedMB = true;

    async function loadFeaturedCoursesMB() {
      setIsLoadingMB(true);
      setErrorMB("");

      try {
        const resultMB = await getCoursesMB({
          page: 1,
          page_size: featuredCourseLimitMB,
        });

        if (isMountedMB) {
          setCoursesMB(resultMB.items);
        }
      } catch (requestErrorMB) {
        if (isMountedMB) {
          setErrorMB(handleApiErrorMB(requestErrorMB));
        }
      } finally {
        if (isMountedMB) {
          setIsLoadingMB(false);
        }
      }
    }

    void loadFeaturedCoursesMB();

    return () => {
      isMountedMB = false;
    };
  }, [reloadKeyMB]);

  return (
    <div className="home-page" dir="ltr">
      {/* PHASE 1: 3D BOOK SCENE */}
      <ScrollProgressMB />

      <ScrollExperienceMB />

      {/* KNOWLEDGE AND SKILLS EXPERIENCE */}
      <KnowledgeSkillsExperienceMB />

      {/* FEATURED COURSES */}
      <section className="home-courses home-section">
        <div className="home-section-container">
          <RevealMB className="home-courses-heading">
            <div>
              <span className="home-section-kicker">
                <span />
                FIND YOUR NEXT COURSE
              </span>

              <h2>
                Explore what you
                <br />
                <span>can learn next.</span>
              </h2>

              <p>
                Browse courses published on Hii Learn and find
                a subject that matches your interests.
              </p>
            </div>

            <Link to="/courses" className="home-button-outline">
              Browse all courses
              <ArrowUpRight size={17} />
            </Link>
          </RevealMB>

          {isLoadingMB ? (
            <div className="home-course-grid" aria-label="Loading courses">
              {Array.from({ length: 3 }).map((_, indexMB) => (
                <div className="home-course-skeleton" key={indexMB}>
                  <div className="home-skeleton-image" />
                  <div className="home-skeleton-line wide" />
                  <div className="home-skeleton-line" />
                  <div className="home-skeleton-line short" />
                </div>
              ))}
            </div>
          ) : errorMB ? (
            <div className="home-course-feedback">
              <ErrorStateMB
                message={errorMB}
                onRetry={() => setReloadKeyMB((valueMB) => valueMB + 1)}
              />
            </div>
          ) : coursesMB.length > 0 ? (
            <div className="home-course-grid">
              {coursesMB.map((courseMB, indexMB) => (
                <FeaturedCourseCardMB
                  key={courseMB.id}
                  course={courseMB}
                  index={indexMB}
                />
              ))}
            </div>
          ) : (
            <div className="home-course-feedback">
              <EmptyStateMB
                icon="book-open"
                title="No published courses yet"
                description="New courses will appear here when they are published."
                action={
                  <Link to="/courses" className="home-text-link">
                    Visit course catalog
                    <ArrowRight size={17} />
                  </Link>
                }
              />
            </div>
          )}

          <div className="home-courses-bottom">
            <span>
              Showing courses currently available in the catalog.
            </span>
            <Link to="/courses">
              Explore the catalog
              <ArrowRight size={16} />
            </Link>
          </div>
        </div>
      </section>

      {/* ACHIEVEMENT AND DEVELOPER EXPERIENCE */}
      <AchievementDeveloperExperienceMB />

      {/* FINAL CTA */}
      <section className="home-final-cta">
        <div className="home-cta-grid" />
        <div className="home-cta-glow" />

        <RevealMB className="home-final-cta-content">
          <span className="home-section-kicker">
            <span />
            YOUR NEXT STEP
          </span>

          <h2>
            The future is built
            <br />
            <span>one lesson at a time.</span>
          </h2>

          <p>
            Start exploring new subjects, develop your skills,
            and make your next learning step count.
          </p>

          <div className="home-final-cta-actions">
            <Link to="/register" className="home-button-primary">
              Create your account
              <ArrowRight size={18} />
            </Link>

            <Link to="/courses" className="home-button-glass">
              Browse courses
              <ArrowUpRight size={18} />
            </Link>
          </div>
        </RevealMB>
      </section>

      <div className="home-bottom-space" />
    </div>
  );
}

export default HomePageMB;