import { useRef } from "react";
import { Link } from "react-router-dom";
import { motion, useReducedMotion } from "motion/react";

import {
  ArrowRight,
  ArrowUpRight,
  CheckCircle2,
  Sparkles,
} from "lucide-react";

import { useScrollSceneMB } from "../../hooks/useScrollSceneMB";
import ScrollSceneMB from "./ScrollSceneMB";

function ScrollExperienceMB() {
  const sceneRefMB = useRef<HTMLDivElement>(null);
  const reducedMotionMB = useReducedMotion();

  const {
    rotateYMB,
    rotateXMB,
    bookYMB,
    bookScaleMB,
    pageRotationMB,
  } = useScrollSceneMB(sceneRefMB);

  return (
    <section className="home-hero home-scroll-experience">
      <div className="home-hero-grid" />

      <div className="home-hero-glow home-hero-glow-one" />
      <div className="home-hero-glow home-hero-glow-two" />

      <div className="home-hero-inner">
        <motion.div
          className="home-hero-copy"
          initial={
            reducedMotionMB
              ? false
              : { opacity: 0, y: 30 }
          }
          animate={{ opacity: 1, y: 0 }}
          transition={{
            duration: reducedMotionMB ? 0 : 0.8,
            ease: "easeOut",
          }}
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
            <Link
              to="/courses"
              className="home-button-primary"
            >
              Explore courses
              <ArrowRight size={18} />
            </Link>

            <Link
              to="/register"
              className="home-button-glass"
            >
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

        <div
          className="home-scroll-visual-wrapper"
          ref={sceneRefMB}
        >
          <ScrollSceneMB
            rotateYMB={rotateYMB}
            rotateXMB={rotateXMB}
            bookYMB={bookYMB}
            bookScaleMB={bookScaleMB}
            pageRotationMB={pageRotationMB}
          />
        </div>
      </div>

      <a
        className="home-scroll-cue"
        href="#home-introduction"
      >
        <span>SCROLL TO EXPLORE</span>
        <span className="home-scroll-cue-icon">
          <ArrowRight size={15} />
        </span>
      </a>

      <div className="home-hero-bottom-glow" />
    </section>
  );
}

export default ScrollExperienceMB;