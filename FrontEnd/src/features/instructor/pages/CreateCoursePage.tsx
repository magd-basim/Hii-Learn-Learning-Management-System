
import { useState, type FormEvent } from "react";
import { useNavigate } from "react-router-dom";

import {
  createInstructorCourseMB,
} from "../api/instructorApi";

import {
  handleApiErrorMB,
} from "../../../lib/axios";

import "../instructor.css";

type CreateCourseFormMB = {
  title: string;
  description: string;
  short_description: string;
  thumbnail_url: string;
  level: "beginner" | "intermediate" | "advanced" | "all_levels";
  language: string;
  price: string;
  is_free: boolean;
  visibility: "public" | "unlisted" | "private";
};

const initialCourseFormMB: CreateCourseFormMB = {
  title: "",
  description: "",
  short_description: "",
  thumbnail_url: "",
  level: "all_levels",
  language: "ar",
  price: "0",
  is_free: true,
  visibility: "private",
};

export default function CreateCoursePageMB() {
  const navigate = useNavigate();

  const [formData, setFormData] = useState<CreateCourseFormMB>(
    initialCourseFormMB,
  );

  const [error, setError] = useState("");
  const [isSubmitting, setIsSubmitting] = useState(false);

  function updateFieldMB<K extends keyof CreateCourseFormMB>(
    field: K,
    value: CreateCourseFormMB[K],
  ) {
    setFormData((current) => ({
      ...current,
      [field]: value,
    }));
  }

  async function handleSubmitMB(
    event: FormEvent<HTMLFormElement>,
  ) {
    event.preventDefault();
    setError("");

    const normalizedTitleMB = formData.title.trim();
    const normalizedDescriptionMB = formData.description.trim();
    const priceMB = Number(formData.price);

    if (normalizedTitleMB.length < 3) {
      setError("Course title must contain at least 3 characters.");
      return;
    }

    if (normalizedDescriptionMB.length < 10) {
      setError("Course description must contain at least 10 characters.");
      return;
    }

    if (!Number.isFinite(priceMB) || priceMB < 0) {
      setError("Enter a valid course price.");
      return;
    }

    if (formData.is_free && priceMB !== 0) {
      setError("A free course must have a price of zero.");
      return;
    }

    if (!formData.is_free && priceMB <= 0) {
      setError("A paid course must have a price greater than zero.");
      return;
    }

    setIsSubmitting(true);

    try {
      const courseMB = await createInstructorCourseMB({
        title: normalizedTitleMB,
        description: normalizedDescriptionMB,
        short_description:
          formData.short_description.trim() || null,
        thumbnail_url: formData.thumbnail_url.trim() || null,
        level: formData.level,
        language: formData.language.trim(),
        price: priceMB,
        is_free: formData.is_free,
        visibility: formData.visibility,
      });

      navigate(`/instructor/courses/${courseMB.id}/edit`);
    } catch (requestError) {
      setError(handleApiErrorMB(requestError));
    } finally {
      setIsSubmitting(false);
    }
  }

  return (
    <section className="instructor-page">
      <header className="instructor-page-heading">
        <div>
          <span className="instructor-eyebrow">
            COURSE MANAGEMENT
          </span>
          <h1>Create a course</h1>
          <p>
            Add the basic information for your new learning course.
          </p>
        </div>
      </header>

      {error && (
        <div className="instructor-alert" role="alert">
          <div>
            <strong>Course could not be created.</strong>
            <p>{error}</p>
          </div>
        </div>
      )}

      <form
        className="instructor-form"
        onSubmit={handleSubmitMB}
      >
        <section className="instructor-form-section">
          <div className="instructor-form-section-heading">
            <span>01</span>
            <div>
              <h2>Course information</h2>
              <p>
                Provide a clear title and description for your course.
              </p>
            </div>
          </div>

          <div className="instructor-form-grid">
            <div className="instructor-form-field instructor-form-field-full">
              <label htmlFor="course-title">
                Course title <span aria-hidden="true">*</span>
              </label>
              <input
                id="course-title"
                value={formData.title}
                onChange={(event) =>
                  updateFieldMB("title", event.target.value)
                }
                minLength={3}
                maxLength={200}
                placeholder="Enter a descriptive course title"
                required
              />
              <small>Between 3 and 200 characters.</small>
            </div>

            <div className="instructor-form-field instructor-form-field-full">
              <label htmlFor="course-description">
                Full description <span aria-hidden="true">*</span>
              </label>
              <textarea
                id="course-description"
                value={formData.description}
                onChange={(event) =>
                  updateFieldMB("description", event.target.value)
                }
                minLength={10}
                placeholder="Describe the course content and what students will learn"
                rows={6}
                required
              />
              <small>At least 10 characters.</small>
            </div>

            <div className="instructor-form-field instructor-form-field-full">
              <label htmlFor="course-short-description">
                Short description
              </label>
              <textarea
                id="course-short-description"
                value={formData.short_description}
                onChange={(event) =>
                  updateFieldMB(
                    "short_description",
                    event.target.value,
                  )
                }
                maxLength={500}
                placeholder="A short summary shown in course listings"
                rows={3}
              />
              <small>
                Optional. Maximum 500 characters.
              </small>
            </div>

            <div className="instructor-form-field instructor-form-field-full">
              <label htmlFor="course-thumbnail">
                Thumbnail URL
              </label>
              <input
                id="course-thumbnail"
                type="url"
                value={formData.thumbnail_url}
                onChange={(event) =>
                  updateFieldMB("thumbnail_url", event.target.value)
                }
                placeholder="https://example.com/course-image.jpg"
              />
              <small>
                Optional. Provide a valid image URL.
              </small>
            </div>
          </div>
        </section>

        <section className="instructor-form-section">
          <div className="instructor-form-section-heading">
            <span>02</span>
            <div>
              <h2>Course settings</h2>
              <p>
                Define the course level, language, and visibility.
              </p>
            </div>
          </div>

          <div className="instructor-form-grid">
            <div className="instructor-form-field">
              <label htmlFor="course-level">Course level</label>
              <select
                id="course-level"
                value={formData.level}
                onChange={(event) =>
                  updateFieldMB(
                    "level",
                    event.target.value as CreateCourseFormMB["level"],
                  )
                }
              >
                <option value="all_levels">All levels</option>
                <option value="beginner">Beginner</option>
                <option value="intermediate">Intermediate</option>
                <option value="advanced">Advanced</option>
              </select>
            </div>

            <div className="instructor-form-field">
              <label htmlFor="course-language">Language</label>
              <input
                id="course-language"
                value={formData.language}
                onChange={(event) =>
                  updateFieldMB("language", event.target.value)
                }
                minLength={2}
                maxLength={10}
                placeholder="ar"
                required
              />
              <small>
                Use a language code such as ar or en.
              </small>
            </div>

            <div className="instructor-form-field">
              <label htmlFor="course-visibility">
                Visibility
              </label>
              <select
                id="course-visibility"
                value={formData.visibility}
                onChange={(event) =>
                  updateFieldMB(
                    "visibility",
                    event.target.value as CreateCourseFormMB["visibility"],
                  )
                }
              >
                <option value="private">Private</option>
                <option value="unlisted">Unlisted</option>
                <option value="public">Public</option>
              </select>
              <small>
                Choose who can discover the course.
              </small>
            </div>
          </div>
        </section>

        <section className="instructor-form-section">
          <div className="instructor-form-section-heading">
            <span>03</span>
            <div>
              <h2>Pricing</h2>
              <p>
                Choose whether this course is free or paid.
              </p>
            </div>
          </div>

          <label className="instructor-checkbox-card">
            <input
              type="checkbox"
              checked={formData.is_free}
              onChange={(event) => {
                const isFreeMB = event.target.checked;

                setFormData((current) => ({
                  ...current,
                  is_free: isFreeMB,
                  price: isFreeMB ? "0" : current.price === "0"
                    ? ""
                    : current.price,
                }));
              }}
            />
            <span>
              <strong>Free course</strong>
              <small>
                Students can access this course without a course price.
              </small>
            </span>
          </label>

          <div className="instructor-form-grid instructor-pricing-grid">
            <div className="instructor-form-field">
              <label htmlFor="course-price">Course price</label>
              <input
                id="course-price"
                type="number"
                min="0"
                step="0.01"
                value={formData.price}
                disabled={formData.is_free}
                onChange={(event) =>
                  updateFieldMB("price", event.target.value)
                }
                required={!formData.is_free}
              />
              <small>
                {formData.is_free
                  ? "The price is set to zero for a free course."
                  : "Enter a value greater than zero."}
              </small>
            </div>
          </div>
        </section>

        <footer className="instructor-form-footer">
          <button
            className="instructor-secondary-action"
            type="button"
            disabled={isSubmitting}
            onClick={() => navigate("/instructor/courses")}
          >
            Cancel
          </button>

          <button
            className="instructor-primary-action"
            type="submit"
            disabled={isSubmitting}
            aria-busy={isSubmitting}
          >
            {isSubmitting ? "Creating course..." : "Create course"}
          </button>
        </footer>
      </form>
    </section>
  );
}
