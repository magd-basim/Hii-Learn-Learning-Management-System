import { useState, type FormEvent } from "react";
import { useNavigate } from "react-router-dom";
import { createInstructorCourseMB } from "../api/instructorApi";
import { handleApiErrorMB } from "../../../lib/axios";

export default function CreateCoursePageMB() {
  const navigate = useNavigate();

  const [formData, setFormData] = useState({
    title: "",
    description: "",
    short_description: "",
    thumbnail_url: "",
    level: "all_levels",
    language: "ar",
    price: "0",
    is_free: true,
    visibility: "private",
  });

  const [error, setError] = useState("");
  const [isSubmitting, setIsSubmitting] = useState(false);

  function updateFieldMB(
    field: keyof typeof formData,
    value: string | boolean,
  ) {
    setFormData((current) => ({
      ...current,
      [field]: value,
    }));
  }

  async function handleSubmitMB(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setError("");

    const price = Number(formData.price);

    if (formData.is_free && price !== 0) {
      setError("A free course must have a price of zero.");
      return;
    }

    if (!formData.is_free && price <= 0) {
      setError("A paid course must have a price greater than zero.");
      return;
    }

    setIsSubmitting(true);

    try {
      const course = await createInstructorCourseMB({
        title: formData.title,
        description: formData.description,
        short_description: formData.short_description || null,
        thumbnail_url: formData.thumbnail_url || null,
        level: formData.level as
          | "beginner"
          | "intermediate"
          | "advanced"
          | "all_levels",
        language: formData.language,
        price,
        is_free: formData.is_free,
        visibility: formData.visibility as
          | "public"
          | "unlisted"
          | "private",
      });

      navigate(`/instructor/courses/${course.id}/edit`);
    } catch (requestError) {
      setError(handleApiErrorMB(requestError));
    } finally {
      setIsSubmitting(false);
    }
  }

  return (
    <section className="page-section">
      <h1>Create Course</h1>

      {error && <p className="form-error">{error}</p>}

      <form className="data-form" onSubmit={handleSubmitMB}>
        <label>Title</label>
        <input
          value={formData.title}
          onChange={(event) =>
            updateFieldMB("title", event.target.value)
          }
          minLength={3}
          maxLength={200}
          required
        />

        <label>Description</label>
        <textarea
          value={formData.description}
          onChange={(event) =>
            updateFieldMB("description", event.target.value)
          }
          minLength={10}
          required
        />

        <label>Short description</label>
        <textarea
          value={formData.short_description}
          onChange={(event) =>
            updateFieldMB("short_description", event.target.value)
          }
          maxLength={500}
        />

        <label>Thumbnail URL</label>
        <input
          type="url"
          value={formData.thumbnail_url}
          onChange={(event) =>
            updateFieldMB("thumbnail_url", event.target.value)
          }
        />

        <label>Level</label>
        <select
          value={formData.level}
          onChange={(event) =>
            updateFieldMB("level", event.target.value)
          }
        >
          <option value="all_levels">All levels</option>
          <option value="beginner">Beginner</option>
          <option value="intermediate">Intermediate</option>
          <option value="advanced">Advanced</option>
        </select>

        <label>Language</label>
        <input
          value={formData.language}
          onChange={(event) =>
            updateFieldMB("language", event.target.value)
          }
          minLength={2}
          maxLength={10}
          required
        />

        <label>
          <input
            type="checkbox"
            checked={formData.is_free}
            onChange={(event) =>
              updateFieldMB("is_free", event.target.checked)
            }
          />
          Free course
        </label>

        <label>Price</label>
        <input
          type="number"
          min="0"
          step="0.01"
          value={formData.price}
          disabled={formData.is_free}
          onChange={(event) =>
            updateFieldMB("price", event.target.value)
          }
        />

        <label>Visibility</label>
        <select
          value={formData.visibility}
          onChange={(event) =>
            updateFieldMB("visibility", event.target.value)
          }
        >
          <option value="private">Private</option>
          <option value="unlisted">Unlisted</option>
          <option value="public">Public</option>
        </select>

        <button type="submit" disabled={isSubmitting}>
          {isSubmitting ? "Creating..." : "Create course"}
        </button>
      </form>
    </section>
  );
}
