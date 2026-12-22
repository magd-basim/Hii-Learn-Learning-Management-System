import {
  useEffect,
  useState,
  type ReactNode,
} from "react";
import { Link } from "react-router-dom";
import { motion, useReducedMotion } from "motion/react";
import {
  ArrowDown,
  ArrowRight,
  ArrowUpRight,
  Award,
  BookOpen,
  CheckCircle2,
  Code2,
  GraduationCap,
  Layers3,
  Lightbulb,
  MonitorPlay,
  Play,
  Rocket,
  ShieldCheck,
  Sparkles,
  Target,
  Users,
  Zap,
} from "lucide-react";

import { getCoursesMB } from "../../courses/api/courseApi";
import type { CourseMB } from "../../courses/types/courseTypes";

import ErrorStateMB from "../../../components/feedback/ErrorState";
import EmptyStateMB from "../../../components/feedback/EmptyState";

import { handleApiErrorMB } from "../../../lib/axios";

import "./home.css";

const featuredCourseLimitMB = 6;

const platformFeaturesMB = [
  {
    icon: BookOpen,
    number: "01",
    title: "Structured Learning",
    description:
      "Organized courses, sections, and lessons that make the learning journey clear and easy to follow.",
  },
  {
    icon: Target,
    number: "02",
    title: "Learning by Practice",
    description:
      "Assignments and practical activities help learners apply what they study.",
  },
  {
    icon: MonitorPlay,
    number: "03",
    title: "A Focused Learning Space",
    description:
      "Access learning materials and continue your courses through one organized environment.",
  },
  {
    icon: Layers3,
    number: "04",
    title: "Progress and Feedback",
    description:
      "Follow your learning progress and review feedback and grades where available.",
  },
];

const learningStepsMB = [
  {
    number: "01",
    icon: Users,
    title: "Create your account",
    description:
      "Join Hii Learn and access the learning experience.",
  },
  {
    number: "02",
    icon: BookOpen,
    title: "Explore courses",
    description:
      "Discover published courses and choose what you want to learn.",
  },
  {
    number: "03",
    icon: Play,
    title: "Learn and practice",
    description:
      "Follow lessons, work through assignments, and build your knowledge.",
  },
  {
    number: "04",
    icon: Award,
    title: "Track your achievement",
    description:
      "Review your progress and access certificates when they are issued.",
  },
];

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

  const reducedMotionMB = useReducedMotion();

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

  const heroTransitionMB = reducedMotionMB
    ? { duration: 0 }
    : { duration: 0.8, ease: "easeOut" as const };

  return (
    <div className="home-page" dir="ltr">
      {/* HERO */}
      <section className="home-hero">
        <div className="home-hero-grid" />
        <div className="home-hero-glow home-hero-glow-one" />
        <div className="home-hero-glow home-hero-glow-two" />

        <div className="home-hero-inner">
          <motion.div
            className="home-hero-copy"
            initial={{ opacity: 0, y: 30 }}
            animate={{ opacity: 1, y: 0 }}
            transition={heroTransitionMB}
          >
            <div className="home-eyebrow">
              <Sparkles size={15} />
              <span>WELCOME TO HII LEARN</span>
            </div>

            <h1>
              Your next chapter
              <br />
              <span>starts with learning.</span>
            </h1>

            <p className="home-hero-description">
              Discover knowledge, develop practical skills,
              and move closer to your goals through a learning
              experience designed around your progress.
            </p>

            <div className="home-hero-actions">
              <Link to="/courses" className="home-button-primary">
                Explore courses
                <ArrowRight size={18} />
              </Link>

              <Link to="/register" className="home-button-glass">
                Start your journey
                <ArrowUpRight size={18} />
              </Link>
            </div>

            <div className="home-hero-note">
              <span className="home-note-icon">
                <CheckCircle2 size={16} />
              </span>
              <span>
                Learn at your own pace. Build skills that matter.
              </span>
            </div>
          </motion.div>

          {/* Hero visual */}
          <motion.div
            className="home-hero-visual"
            initial={
              reducedMotionMB
                ? { opacity: 1 }
                : { opacity: 0, scale: 0.9, x: 25 }
            }
            animate={{ opacity: 1, scale: 1, x: 0 }}
            transition={{
              ...heroTransitionMB,
              delay: reducedMotionMB ? 0 : 0.2,
            }}
          >
            <div className="home-visual-orbit home-orbit-one" />
            <div className="home-visual-orbit home-orbit-two" />

            <div className="home-visual-core">
              <div className="home-core-symbol">
                <GraduationCap size={62} strokeWidth={1.25} />
              </div>
              <span>HII LEARN</span>
              <small>LEARN · PRACTICE · GROW</small>
            </div>

            <motion.div
              className="home-floating-card home-floating-course"
              animate={
                reducedMotionMB
                  ? {}
                  : { y: [0, -9, 0], rotate: [0, 1.5, 0] }
              }
              transition={{
                duration: 5,
                repeat: Infinity,
                ease: "easeInOut",
              }}
            >
              <span className="home-floating-icon purple">
                <BookOpen size={19} />
              </span>
              <span>
                <strong>Learning paths</strong>
                <small>Explore new knowledge</small>
              </span>
            </motion.div>

            <motion.div
              className="home-floating-card home-floating-award"
              animate={
                reducedMotionMB
                  ? {}
                  : { y: [0, 8, 0], rotate: [0, -2, 0] }
              }
              transition={{
                duration: 4.5,
                repeat: Infinity,
                ease: "easeInOut",
              }}
            >
              <span className="home-floating-icon gold">
                <Award size={20} />
              </span>
              <span>
                <strong>Achievements</strong>
                <small>Celebrate your progress</small>
              </span>
            </motion.div>

            <motion.div
              className="home-floating-bubble home-bubble-one"
              animate={reducedMotionMB ? {} : { y: [0, -12, 0] }}
              transition={{ duration: 4, repeat: Infinity }}
            >
              <Lightbulb size={22} />
            </motion.div>

            <motion.div
              className="home-floating-bubble home-bubble-two"
              animate={reducedMotionMB ? {} : { y: [0, 10, 0] }}
              transition={{ duration: 5, repeat: Infinity }}
            >
              <Zap size={20} />
            </motion.div>
          </motion.div>
        </div>

        <a className="home-scroll-cue" href="#home-introduction">
          <span>SCROLL TO EXPLORE</span>
          <ArrowDown size={15} />
        </a>

        <div className="home-hero-bottom-glow" />
      </section>

      {/* INTRODUCTION */}
      <section
        className="home-introduction home-section"
        id="home-introduction"
      >
        <div className="home-section-container home-intro-grid">
          <RevealMB className="home-intro-heading">
            <span className="home-section-kicker">
              <span />
              A BETTER WAY TO LEARN
            </span>

            <h2>
              Learning should be
              <br />
              <span>clear, connected,</span>
              <br />
              and meaningful.
            </h2>
          </RevealMB>

          <RevealMB className="home-intro-content" delay={0.12}>
            <p>
              Hii Learn is a learning management platform
              designed to bring the essential parts of online
              education into one organized experience.
            </p>

            <p>
              Learners can discover courses, follow structured
              lessons, work on assignments, and review their
              learning progress. Instructors can organize
              course content and guide their learners.
            </p>

            <Link to="/courses" className="home-text-link">
              Discover the learning experience
              <ArrowRight size={17} />
            </Link>
          </RevealMB>
        </div>

        <div className="home-intro-decoration" aria-hidden="true">
          <div className="home-intro-decoration-circle" />
          <div className="home-intro-decoration-line" />
        </div>
      </section>

      {/* FEATURES */}
      <section className="home-features home-section">
        <div className="home-section-container">
          <RevealMB className="home-section-heading">
            <span className="home-section-kicker">
              <span />
              THE HII LEARN EXPERIENCE
            </span>

            <h2>
              Everything connected
              <br />
              <span>to your learning journey.</span>
            </h2>

            <p>
              A structured environment that supports learning
              from the first lesson to the final review.
            </p>
          </RevealMB>

          <div className="home-feature-grid">
            {platformFeaturesMB.map((featureMB, indexMB) => {
              const FeatureIconMB = featureMB.icon;

              return (
                <RevealMB
                  key={featureMB.number}
                  delay={indexMB * 0.07}
                >
                  <motion.article
                    className="home-feature-card"
                    whileHover={
                      reducedMotionMB
                        ? {}
                        : { y: -7, transition: { duration: 0.2 } }
                    }
                  >
                    <div className="home-feature-card-top">
                      <span className="home-feature-number">
                        {featureMB.number}
                      </span>

                      <span className="home-feature-icon">
                        <FeatureIconMB size={23} strokeWidth={1.7} />
                      </span>
                    </div>

                    <h3>{featureMB.title}</h3>
                    <p>{featureMB.description}</p>

                    <div className="home-feature-card-line" />
                  </motion.article>
                </RevealMB>
              );
            })}
          </div>
        </div>
      </section>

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

      {/* LEARNING JOURNEY */}
      <section className="home-journey home-section">
        <div className="home-journey-background" />

        <div className="home-section-container">
          <RevealMB className="home-section-heading home-journey-heading">
            <span className="home-section-kicker">
              <span />
              YOUR JOURNEY STARTS HERE
            </span>

            <h2>
              Four steps.
              <br />
              <span>One continuous journey.</span>
            </h2>

            <p>
              Move through a learning experience that helps you
              stay focused on what comes next.
            </p>
          </RevealMB>

          <div className="home-journey-track">
            <div className="home-journey-line" />

            {learningStepsMB.map((stepMB, indexMB) => {
              const StepIconMB = stepMB.icon;

              return (
                <RevealMB
                  key={stepMB.number}
                  className="home-journey-step"
                  delay={indexMB * 0.1}
                >
                  <div className="home-journey-marker">
                    <span>{stepMB.number}</span>
                    <div className="home-journey-icon">
                      <StepIconMB size={24} strokeWidth={1.7} />
                    </div>
                  </div>

                  <div className="home-journey-copy">
                    <h3>{stepMB.title}</h3>
                    <p>{stepMB.description}</p>
                  </div>
                </RevealMB>
              );
            })}
          </div>
        </div>
      </section>

      {/* LEARNING ENVIRONMENT */}
      <section className="home-environment home-section">
        <div className="home-section-container home-environment-grid">
          <RevealMB className="home-environment-visual">
            <div className="home-environment-glow" />

            <div className="home-environment-window">
              <div className="home-window-topbar">
                <div className="home-window-dots">
                  <i />
                  <i />
                  <i />
                </div>
                <span>HII LEARN / LEARNING SPACE</span>
              </div>

              <div className="home-window-content">
                <div className="home-window-sidebar">
                  <div className="home-window-brand">HL</div>
                  <span className="active" />
                  <span />
                  <span />
                  <span />
                </div>

                <div className="home-window-main">
                  <div className="home-window-welcome">
                    <span>YOUR LEARNING SPACE</span>
                    <strong>Keep moving forward.</strong>
                  </div>

                  <div className="home-window-panels">
                    <div className="home-window-panel large">
                      <BookOpen size={23} />
                      <span />
                      <span />
                      <span />
                    </div>

                    <div className="home-window-panel small">
                      <Target size={22} />
                      <span />
                      <span />
                    </div>
                  </div>

                  <div className="home-window-bottom-panel">
                    <div>
                      <Layers3 size={18} />
                      <span />
                    </div>
                    <div>
                      <CheckCircle2 size={18} />
                      <span />
                    </div>
                    <div>
                      <Award size={18} />
                      <span />
                    </div>
                  </div>
                </div>
              </div>
            </div>

            <motion.div
              className="home-environment-float"
              animate={
                reducedMotionMB ? {} : { y: [0, -8, 0] }
              }
              transition={{ duration: 4, repeat: Infinity }}
            >
              <Sparkles size={17} />
              <span>One connected experience</span>
            </motion.div>
          </RevealMB>

          <RevealMB className="home-environment-copy" delay={0.1}>
            <span className="home-section-kicker">
              <span />
              DESIGNED FOR LEARNING
            </span>

            <h2>
              A learning space
              <br />
              <span>that keeps you focused.</span>
            </h2>

            <p>
              A good learning experience is more than watching
              lessons. It brings course materials, practice,
              feedback, and progress together in a clear
              environment.
            </p>

            <ul className="home-check-list">
              <li>
                <CheckCircle2 size={18} />
                Organized course content
              </li>
              <li>
                <CheckCircle2 size={18} />
                Lessons and learning materials
              </li>
              <li>
                <CheckCircle2 size={18} />
                Assignments and instructor feedback
              </li>
              <li>
                <CheckCircle2 size={18} />
                Progress and achievement tracking
              </li>
            </ul>

            <Link to="/courses" className="home-text-link">
              Start exploring
              <ArrowRight size={17} />
            </Link>
          </RevealMB>
        </div>
      </section>

      {/* CERTIFICATES */}
      <section className="home-certificates home-section">
        <div className="home-section-container home-certificate-grid">
          <RevealMB className="home-certificate-copy">
            <span className="home-section-kicker">
              <span />
              RECOGNIZE YOUR PROGRESS
            </span>

            <h2>
              Every milestone
              <br />
              <span>deserves recognition.</span>
            </h2>

            <p>
              Learning is a journey made of small achievements.
              Hii Learn supports certificate-related experiences
              for learners when certificates are issued through
              the platform.
            </p>

            <Link
              to="/courses"
              className="home-button-primary"
            >
              Explore courses
              <ArrowRight size={18} />
            </Link>
          </RevealMB>

          <RevealMB className="home-certificate-visual" delay={0.15}>
            <div className="home-certificate-glow" />

            <div className="home-certificate-paper">
              <div className="home-certificate-inner">
                <div className="home-certificate-brand">
                  <GraduationCap size={25} />
                  <span>HII LEARN</span>
                </div>

                <div className="home-certificate-rule" />

                <span className="home-certificate-overline">
                  CERTIFICATE OF COMPLETION
                </span>

                <h3>Learning Achievement</h3>

                <p>
                  A visual representation of a learner's
                  achievement through completed learning.
                </p>

                <div className="home-certificate-seal">
                  <Award size={32} />
                </div>

                <div className="home-certificate-footer">
                  <span>LEARN · PRACTICE · GROW</span>
                  <ShieldCheck size={20} />
                </div>
              </div>
            </div>

            <span className="home-certificate-disclaimer">
              Illustrative design preview
            </span>
          </RevealMB>
        </div>
      </section>

      {/* DEVELOPER */}
      <section className="home-developer home-section">
        <div className="home-section-container home-developer-grid">
          <RevealMB className="home-developer-visual">
            <div className="home-developer-orbit" />
            <div className="home-developer-avatar">
              <Code2 size={66} strokeWidth={1.25} />
              <span>MB</span>
            </div>

            <div className="home-developer-tag">
              <span className="home-developer-status" />
              <span>BUILDING WITH PURPOSE</span>
            </div>
          </RevealMB>

          <RevealMB className="home-developer-copy" delay={0.12}>
            <span className="home-section-kicker">
              <span />
              BEHIND THE PLATFORM
            </span>

            <h2>
              Built with vision.
              <br />
              <span>Developed with purpose.</span>
            </h2>

            <h3>Magd Basim</h3>

            <p>
              Hii Learn represents a practical approach to
              building a structured digital learning platform.
              Its development brings together frontend
              engineering, backend services, data management,
              and role-based learning workflows.
            </p>

            <p>
              The goal is to create a useful and maintainable
              platform that connects learners, instructors,
              and administrators through a consistent
              experience.
            </p>

            <div className="home-developer-specialties">
              <span>
                <Code2 size={15} />
                Software Development
              </span>
              <span>
                <Layers3 size={15} />
                Full-stack Engineering
              </span>
              <span>
                <Rocket size={15} />
                Product Building
              </span>
            </div>
          </RevealMB>
        </div>
      </section>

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
