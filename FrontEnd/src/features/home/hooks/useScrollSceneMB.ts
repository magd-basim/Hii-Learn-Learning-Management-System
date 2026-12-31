import { useScroll, useTransform } from "motion/react";
import type { RefObject } from "react";

export function useScrollSceneMB(
  targetRefMB: RefObject<HTMLElement | null>,
) {
  const { scrollYProgress: scrollProgressMB } = useScroll({
    target: targetRefMB,
    offset: ["start end", "end start"],
  });

  const rotateYMB = useTransform(
    scrollProgressMB,
    [0, 0.5, 1],
    [-38, 0, 38],
  );

  const rotateXMB = useTransform(
    scrollProgressMB,
    [0, 0.5, 1],
    [18, 0, -12],
  );

  const bookYMB = useTransform(
    scrollProgressMB,
    [0, 0.5, 1],
    [65, 0, -45],
  );

  const bookScaleMB = useTransform(
    scrollProgressMB,
    [0, 0.5, 1],
    [0.82, 1, 0.88],
  );

  const pageRotationMB = useTransform(
    scrollProgressMB,
    [0, 0.5, 1],
    [0, -145, -175],
  );

  return {
    scrollProgressMB,
    rotateYMB,
    rotateXMB,
    bookYMB,
    bookScaleMB,
    pageRotationMB,
  };
}