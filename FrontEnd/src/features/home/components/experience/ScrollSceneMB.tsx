import { motion, useReducedMotion } from "motion/react";
import type { MotionValue } from "motion/react";

import {
  BookOpen,
  Code2,
  GraduationCap,
  Lightbulb,
  Sparkles,
} from "lucide-react";

interface ScrollScenePropsMB {
  rotateYMB: MotionValue<number>;
  rotateXMB: MotionValue<number>;
  bookYMB: MotionValue<number>;
  bookScaleMB: MotionValue<number>;
  pageRotationMB: MotionValue<number>;
}

function ScrollSceneMB({
  rotateYMB,
  rotateXMB,
  bookYMB,
  bookScaleMB,
  pageRotationMB,
}: ScrollScenePropsMB) {
  const reducedMotionMB = useReducedMotion();

  return (
    <div className="home-scroll-scene">
      <div className="home-scroll-scene-glow" />

      <div className="home-scroll-scene-grid" />

      <motion.div
        className="home-book-stage"
        style={
          reducedMotionMB
            ? {}
            : {
                rotateY: rotateYMB,
                rotateX: rotateXMB,
                y: bookYMB,
                scale: bookScaleMB,
              }
        }
      >
        <div className="home-book-shadow" />

        <div className="home-book">
          <div className="home-book-pages">
            <div className="home-book-page home-book-page-left">
              <span className="home-book-page-number">01</span>
              <BookOpen size={29} />
              <strong>Discover</strong>
              <span>Explore new ideas</span>
              <i />
              <i />
              <i />
            </div>

            <div className="home-book-page home-book-page-right">
              <span className="home-book-page-number">02</span>
              <GraduationCap size={29} />
              <strong>Learn</strong>
              <span>Build your knowledge</span>
              <i />
              <i />
              <i />
            </div>
          </div>

          <motion.div
            className="home-book-cover"
            style={
              reducedMotionMB
                ? {}
                : { rotateY: pageRotationMB }
            }
          >
            <div className="home-book-cover-content">
              <div className="home-book-cover-symbol">
                <GraduationCap size={47} strokeWidth={1.2} />
              </div>

              <span className="home-book-cover-brand">
                HII LEARN
              </span>

              <strong>
                The Journey
                <br />
                of Knowledge
              </strong>

              <span className="home-book-cover-caption">
                LEARN · PRACTICE · GROW
              </span>

              <div className="home-book-cover-decoration">
                <Sparkles size={18} />
              </div>
            </div>
          </motion.div>

          <div className="home-book-spine" />
        </div>
      </motion.div>

      <motion.div
        className="home-scene-floating home-scene-floating-one"
        animate={
          reducedMotionMB
            ? {}
            : { y: [0, -12, 0], rotate: [0, 5, 0] }
        }
        transition={{
          duration: 5,
          repeat: Infinity,
          ease: "easeInOut",
        }}
      >
        <Lightbulb size={22} />
        <span>Ideas</span>
      </motion.div>

      <motion.div
        className="home-scene-floating home-scene-floating-two"
        animate={
          reducedMotionMB
            ? {}
            : { y: [0, 12, 0], rotate: [0, -5, 0] }
        }
        transition={{
          duration: 4.5,
          repeat: Infinity,
          ease: "easeInOut",
        }}
      >
        <Code2 size={21} />
        <span>Skills</span>
      </motion.div>

      <div className="home-scene-orbit home-scene-orbit-one" />
      <div className="home-scene-orbit home-scene-orbit-two" />
    </div>
  );
}

export default ScrollSceneMB;