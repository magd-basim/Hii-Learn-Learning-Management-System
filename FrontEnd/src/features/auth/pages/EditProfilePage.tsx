
import { useEffect, useState, type FormEvent } from "react";
import { useAuthMB } from "../../auth/context/AuthContext";
import {
  updateCurrentUserMB,
  updateCurrentUserProfileMB,
} from "../api/userApi";
import { handleApiErrorMB } from "../../../lib/axios";

export default function EditProfilePageMB() {
  const { user, refreshUserDataMB } = useAuthMB();

  const [formData, setFormData] = useState({
    username: "",
    email: "",
    first_name: "",
    last_name: "",
    phone_number: "",
    bio: "",
    profile_picture: "",
    date_of_birth: "",
  });

  const [message, setMessage] = useState("");
  const [error, setError] = useState("");
  const [isSubmitting, setIsSubmitting] = useState(false);

  useEffect(() => {
    if (!user) return;

    setFormData({
      username: user.username,
      email: user.email,
      first_name: user.first_name,
      last_name: user.last_name,
      phone_number: user.profile?.phone_number ?? "",
      bio: user.profile?.bio ?? "",
      profile_picture: user.profile?.profile_picture ?? "",
      date_of_birth: user.profile?.date_of_birth ?? "",
    });
  }, [user]);

  function updateFieldMB(
    field: keyof typeof formData,
    value: string,
  ) {
    setFormData((current) => ({
      ...current,
      [field]: value,
    }));
  }

  async function handleSubmitMB(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setError("");
    setMessage("");
    setIsSubmitting(true);

    try {
      await updateCurrentUserMB({
        username: formData.username,
        email: formData.email,
        first_name: formData.first_name,
        last_name: formData.last_name,
      });

      await updateCurrentUserProfileMB({
        phone_number: formData.phone_number || null,
        bio: formData.bio || null,
        profile_picture: formData.profile_picture || null,
        date_of_birth: formData.date_of_birth || null,
      });

      await refreshUserDataMB();
      setMessage("Profile updated successfully.");
    } catch (requestError) {
      setError(handleApiErrorMB(requestError));
    } finally {
      setIsSubmitting(false);
    }
  }

  return (
    <section>
      <h1>Edit Profile</h1>

      {error && <p className="form-error">{error}</p>}
      {message && <p className="form-success">{message}</p>}

      <form onSubmit={handleSubmitMB} className="data-form">
        <label>Username</label>
        <input
          value={formData.username}
          onChange={(event) =>
            updateFieldMB("username", event.target.value)
          }
          minLength={3}
          maxLength={50}
          required
        />

        <label>Email</label>
        <input
          type="email"
          value={formData.email}
          onChange={(event) =>
            updateFieldMB("email", event.target.value)
          }
          required
        />

        <label>First name</label>
        <input
          value={formData.first_name}
          onChange={(event) =>
            updateFieldMB("first_name", event.target.value)
          }
          required
        />

        <label>Last name</label>
        <input
          value={formData.last_name}
          onChange={(event) =>
            updateFieldMB("last_name", event.target.value)
          }
          required
        />

        <label>Phone number</label>
        <input
          value={formData.phone_number}
          onChange={(event) =>
            updateFieldMB("phone_number", event.target.value)
          }
        />

        <label>Profile picture URL</label>
        <input
          type="url"
          value={formData.profile_picture}
          onChange={(event) =>
            updateFieldMB("profile_picture", event.target.value)
          }
        />

        <label>Date of birth</label>
        <input
          type="date"
          value={formData.date_of_birth}
          onChange={(event) =>
            updateFieldMB("date_of_birth", event.target.value)
          }
        />

        <label>Bio</label>
        <textarea
          value={formData.bio}
          onChange={(event) =>
            updateFieldMB("bio", event.target.value)
          }
          rows={4}
        />

        <button type="submit" disabled={isSubmitting}>
          {isSubmitting ? "Saving..." : "Save profile"}
        </button>
      </form>
    </section>
  );
}
