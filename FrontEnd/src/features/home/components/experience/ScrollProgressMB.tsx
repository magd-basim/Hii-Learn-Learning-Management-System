import { motion, useReducedMotion, useScroll } from "motion/react";

function ScrollProgressMB() {
  const { scrollYProgress: scrollProgressMB } = useScroll();
  const reducedMotionMB = useReducedMotion();

  return (
    <div
      className="home-scroll-progress"
      aria-hidden="true"
    >
      <motion.div
        className="home-scroll-progress-bar"
        style={{
          scaleX: reducedMotionMB ? 0 : scrollProgressMB,
        }}
      />
    </div>
  );
}

export default ScrollProgressMB;