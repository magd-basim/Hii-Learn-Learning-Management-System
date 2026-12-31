
import { useRef } from "react";
import { Link } from "react-router-dom";
import {
  motion,
  useReducedMotion,
  useScroll,
  useTransform,
} from "motion/react";
import {
  ArrowDown,
  ArrowRight,
  ArrowUpRight,
  Award,
  BookOpen,
  CheckCircle2,
  Code2,
  Compass,
  GraduationCap,
  Layers3,
  Lightbulb,
  Rocket,
  Sparkles,
  Target,
  Workflow,
  Zap,
} from "lucide-react";

function KnowledgeSceneMB() {
  const sceneRefMB = useRef<HTMLElement>(null);
  const reducedMotionMB = useReducedMotion();

  const { scrollYProgress: progressMB } = useScroll({
    target: sceneRefMB,
    offset: ["start end", "end start"],
  });

  const rotateMB = useTransform(progressMB, [0, 0.5, 1], [12, 0, -12]);
  const moveMB = useTransform(progressMB, [0, 0.5, 1], [55, 0, -55]);
  const scaleMB = useTransform(progressMB, [0, 0.5, 1], [0.88, 1, 0.92]);

  return (
    <section
      ref={sceneRefMB}
      className="home-world-scene home-knowledge-scene"
      id="home-knowledge"
    >
      <div className="home-world-container">
        <div className="home-world-copy">
          <span className="home-section-kicker">
            <span />
            THE WORLD OF KNOWLEDGE
          </span>

          <h2>
            Every idea
            <br />
            <span>opens a new direction.</span>
          </h2>

          <p>
            Learning begins with curiosity. Explore subjects,
            connect concepts, and turn new information into
            knowledge you can build upon.
          </p>

          <a href="#home-skills" className="home-world-scroll-link">
            Continue the journey
            <ArrowDown size={17} />
          </a>
        </div>

        <motion.div
          className="home-knowledge-stage"
          style={
            reducedMotionMB
              ? undefined
              : {
                  rotateX: rotateMB,
                  y: moveMB,
                  scale: scaleMB,
                }
          }
        >
          <div className="home-knowledge-platform">
            <div className="home-knowledge-core">
              <div className="home-knowledge-core-icon">
                <Lightbulb size={43} strokeWidth={1.4} />
              </div>
              <strong>KNOWLEDGE</strong>
              <span>Explore · Connect · Understand</span>
            </div>

            <div className="home-knowledge-orbit home-knowledge-orbit-one" />
            <div className="home-knowledge-orbit home-knowledge-orbit-two" />

            <div className="home-knowledge-node home-knowledge-node-one">
              <BookOpen size={22} />
              <span>DISCOVER</span>
            </div>

            <div className="home-knowledge-node home-knowledge-node-two">
              <Workflow size={22} />
              <span>CONNECT</span>
            </div>

            <div className="home-knowledge-node home-knowledge-node-three">
              <Target size={22} />
              <span>UNDERSTAND</span>
            </div>

            <div className="home-knowledge-node home-knowledge-node-four">
              <Sparkles size={22} />
              <span>CREATE</span>
            </div>
          </div>

          <div className="home-world-floating-label home-world-label-one">
            <span className="home-world-label-dot" />
            Ideas become possibilities
          </div>

          <div className="home-world-floating-label home-world-label-two">
            <Layers3 size={16} />
            Connected learning
          </div>
        </motion.div>
      </div>
    </section>
  );
}

function SkillsSceneMB() {
  const sceneRefMB = useRef<HTMLElement>(null);
  const reducedMotionMB = useReducedMotion();

  const { scrollYProgress: progressMB } = useScroll({
    target: sceneRefMB,
    offset: ["start end", "end start"],
  });

  const rotateMB = useTransform(progressMB, [0, 0.5, 1], [-9, 0, 9]);
  const yMB = useTransform(progressMB, [0, 0.5, 1], [45, 0, -45]);

  const stepsMB = [
    {
      number: "01",
      title: "Explore",
      description: "Find a subject and understand its foundations.",
      icon: Compass,
    },
    {
      number: "02",
      title: "Learn",
      description: "Follow structured lessons and build knowledge.",
      icon: BookOpen,
    },
    {
      number: "03",
      title: "Practice",
      description: "Apply what you learn through practical activities.",
      icon: Target,
    },
    {
      number: "04",
      title: "Master",
      description: "Strengthen your skills through continued learning.",
      icon: GraduationCap,
    },
  ];

  return (
    <section
      ref={sceneRefMB}
      className="home-world-scene home-skills-scene"
      id="home-skills"
    >
      <div className="home-world-container home-skills-container">
        <div className="home-world-copy">
          <span className="home-section-kicker">
            <span />
            FROM KNOWLEDGE TO SKILLS
          </span>

          <h2>
            Learning is not
            <br />
            <span>just collecting information.</span>
          </h2>

          <p>
            A meaningful learning journey connects understanding
            with practice. Move through each stage and keep
            developing your capabilities.
          </p>
        </div>

        <motion.div
          className="home-skills-visual"
          style={
            reducedMotionMB
              ? undefined
              : {
                  rotateY: rotateMB,
                  y: yMB,
                }
          }
        >
          <div className="home-skills-path-line" />

          {stepsMB.map((stepMB, indexMB) => {
            const StepIconMB = stepMB.icon;

            return (
              <motion.article
                key={stepMB.number}
                className={`home-skill-step home-skill-step-${indexMB + 1}`}
                initial={
                  reducedMotionMB
                    ? false
                    : { opacity: 0, y: 25 }
                }
                whileInView={{ opacity: 1, y: 0 }}
                viewport={{ once: true, amount: 0.3 }}
                transition={{
                  duration: 0.55,
                  delay: reducedMotionMB ? 0 : indexMB * 0.12,
                }}
              >
                <div className="home-skill-step-icon">
                  <StepIconMB size={25} strokeWidth={1.6} />
                </div>

                <span className="home-skill-step-number">
                  {stepMB.number}
                </span>

                <h3>{stepMB.title}</h3>
                <p>{stepMB.description}</p>
              </motion.article>
            );
          })}
        </motion.div>
      </div>
    </section>
  );
}

function AchievementSceneMB() {
  const sceneRefMB = useRef<HTMLElement>(null);
  const reducedMotionMB = useReducedMotion();

  const { scrollYProgress: progressMB } = useScroll({
    target: sceneRefMB,
    offset: ["start end", "end start"],
  });

  const rotateMB = useTransform(progressMB, [0, 0.5, 1], [8, 0, -8]);
  const yMB = useTransform(progressMB, [0, 0.5, 1], [35, 0, -35]);

  return (
    <section
      ref={sceneRefMB}
      className="home-world-scene home-achievement-scene"
      id="home-achievements"
    >
      <div className="home-world-container home-achievement-container">
        <div className="home-achievement-visual">
          <motion.div
            className="home-achievement-object"
            style={
              reducedMotionMB
                ? undefined
                : {
                    rotateX: rotateMB,
                    y: yMB,
                  }
            }
          >
            <div className="home-achievement-ring home-achievement-ring-one" />
            <div className="home-achievement-ring home-achievement-ring-two" />

            <div className="home-achievement-medal">
              <div className="home-achievement-medal-inner">
                <Award size={67} strokeWidth={1.25} />
                <span>GROW</span>
              </div>
            </div>

            <div className="home-achievement-particle home-achievement-particle-one">
              <Sparkles size={20} />
            </div>
            <div className="home-achievement-particle home-achievement-particle-two">
              <Zap size={19} />
            </div>
            <div className="home-achievement-particle home-achievement-particle-three">
              <CheckCircle2 size={20} />
            </div>
          </motion.div>
        </div>

        <div className="home-world-copy">
          <span className="home-section-kicker">
            <span />
            PROGRESS THAT MATTERS
          </span>

          <h2>
            Every step forward
            <br />
            <span>builds something greater.</span>
          </h2>

          <p>
            Learning is a continuous process. Hii Learn brings
            lessons, practice, feedback, and achievement-related
            experiences together to support that journey.
          </p>

          <div className="home-achievement-points">
            <div>
              <CheckCircle2 size={19} />
              <span>Build knowledge through structured learning</span>
            </div>
            <div>
              <CheckCircle2 size={19} />
              <span>Apply knowledge through practice</span>
            </div>
            <div>
              <CheckCircle2 size={19} />
              <span>Review progress and issued certificates</span>
            </div>
          </div>

          <Link to="/courses" className="home-button-primary">
            Continue learning
            <ArrowRight size={18} />
          </Link>

          <p className="home-achievement-note">
            Certificate availability depends on the course and
            platform issuance settings.
          </p>
        </div>
      </div>
    </section>
  );
}

function DeveloperSceneMB() {
  const reducedMotionMB = useReducedMotion();

  return (
    <section className="home-world-scene home-developer-scene" id="home-developer">
      <div className="home-world-container home-developer-scene-container">
        <motion.div
          className="home-developer-scene-visual"
          initial={reducedMotionMB ? false : { opacity: 0, scale: 0.9 }}
          whileInView={{ opacity: 1, scale: 1 }}
          viewport={{ once: true, amount: 0.25 }}
          transition={{ duration: 0.7 }}
        >
          <div className="home-developer-scene-orbit home-developer-scene-orbit-one" />
          <div className="home-developer-scene-orbit home-developer-scene-orbit-two" />

          <div className="home-developer-scene-core">
            <Code2 size={65} strokeWidth={1.25} />
            <strong>MB</strong>
          </div>

          <span className="home-developer-scene-chip home-developer-chip-one">
            <Workflow size={16} />
            Engineering
          </span>

          <span className="home-developer-scene-chip home-developer-chip-two">
            <Rocket size={16} />
            Building
          </span>
        </motion.div>

        <motion.div
          className="home-world-copy home-developer-scene-copy"
          initial={reducedMotionMB ? false : { opacity: 0, x: 25 }}
          whileInView={{ opacity: 1, x: 0 }}
          viewport={{ once: true, amount: 0.25 }}
          transition={{ duration: 0.65, delay: 0.1 }}
        >
          <span className="home-section-kicker">
            <span />
            BEHIND THE PLATFORM
          </span>

          <h2>
            Designed with purpose.
            <br />
            <span>Built through engineering.</span>
          </h2>

          <h3>Magd Basim</h3>

          <p>
            Hii Learn is a practical software project focused
            on connecting learners, instructors, and
            administrators through a structured digital
            learning environment.
          </p>

          <p>
            The platform brings together frontend development,
            backend engineering, database design, and
            role-based workflows as part of one integrated
            product.
          </p>

          <div className="home-developer-scene-tags">
            <span>Software Development</span>
            <span>Full-stack Engineering</span>
            <span>Product Building</span>
          </div>

          <Link to="/courses" className="home-world-scroll-link">
            Explore Hii Learn
            <ArrowUpRight size={17} />
          </Link>
        </motion.div>
      </div>
    </section>
  );
}

export function KnowledgeSkillsExperienceMB() {
  return (
    <>
      <KnowledgeSceneMB />
      <SkillsSceneMB />
    </>
  );
}

export function AchievementDeveloperExperienceMB() {
  return (
    <>
      <AchievementSceneMB />
      <DeveloperSceneMB />
    </>
  );
}
