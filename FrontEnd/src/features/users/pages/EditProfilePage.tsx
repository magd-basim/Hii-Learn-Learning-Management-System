import { useEffect, useState, type FormEvent } from "react";

import { useAuthMB } from "../../auth/context/AuthContext";

import {
  updateCurrentUserMB,
  updateCurrentUserProfileMB,
} from "../api/userApi";

import AccountPageLayoutMB from "../components/AccountPageLayout";

import AvatarMB from "../../../components/common/Avatar";
import ButtonMB from "../../../components/common/Button";
import CardMB from "../../../components/common/Card";
import InputMB from "../../../components/common/Input";
import PageHeaderMB from "../../../components/common/PageHeader";
import EmptyStateMB from "../../../components/feedback/EmptyState";

import { handleApiErrorMB } from "../../../lib/axios";

type ProfileFormMB = {
  username: string;
  email: string;
  first_name: string;
  last_name: string;
  phone_number: string;
  bio: string;
  profile_picture: string;
  date_of_birth: string;
};

const initialFormDataMB: ProfileFormMB = {
  username: "",
  email: "",
  first_name: "",
  last_name: "",
  phone_number: "",
  bio: "",
  profile_picture: "",
  date_of_birth: "",
};

export default function EditProfilePageMB() {
  const { user, refreshUserDataMB } = useAuthMB();

  const [formData, setFormData] =
    useState<ProfileFormMB>(initialFormDataMB);

  const [message, setMessage] = useState("");
  const [error, setError] = useState("");
  const [isSubmitting, setIsSubmitting] = useState(false);

  useEffect(() => {
    if (!user) {
      return;
    }

    setFormData({
      username: user.username,
      email: user.email,
      first_name: user.first_name,
      last_name: user.last_name,
      phone_number: user.profile?.phone_number ?? "",
      bio: user.profile?.bio ?? "",
      profile_picture: user.profile?.profile_picture ?? "",
      date_of_birth:
        user.profile?.date_of_birth?.slice(0, 10) ?? "",
    });
  }, [user]);

  function updateFieldMB(
    field: keyof ProfileFormMB,
    value: string,
  ) {
    setFormData((currentMB) => ({
      ...currentMB,
      [field]: value,
    }));
  }

  async function handleSubmitMB(
    event: FormEvent<HTMLFormElement>,
  ) {
    event.preventDefault();

    if (!user || isSubmitting) {
      return;
    }

    setError("");
    setMessage("");
    setIsSubmitting(true);

    let accountInformationSavedMB = false;

    try {
      await updateCurrentUserMB({
        username: formData.username.trim(),
        email: formData.email.trim(),
        first_name: formData.first_name.trim(),
        last_name: formData.last_name.trim(),
      });

      accountInformationSavedMB = true;

      await updateCurrentUserProfileMB({
        phone_number: formData.phone_number.trim() || null,
        bio: formData.bio.trim() || null,
        profile_picture:
          formData.profile_picture.trim() || null,
        date_of_birth: formData.date_of_birth || null,
      });

      setMessage("Your account and profile information were saved.");

      try {
        await refreshUserDataMB();
      } catch {
        setError(
          "Your changes were saved, but the displayed account information could not be refreshed. Reload the page to see the latest values.",
        );
      }
    } catch (requestError) {
      setError(handleApiErrorMB(requestError));

      if (accountInformationSavedMB) {
        setMessage(
          "Your basic account information was saved, but the additional profile information was not updated.",
        );

        try {
          await refreshUserDataMB();
        } catch {
          // Keep the original update error visible.
        }
      }
    } finally {
      setIsSubmitting(false);
    }
  }

  if (!user) {
    return (
      <AccountPageLayoutMB>
        <EmptyStateMB
          title="Account information unavailable"
          description="Your account information could not be loaded."
        />
      </AccountPageLayoutMB>
    );
  }

  const fullNameMB =
    `${formData.first_name} ${formData.last_name}`.trim() ||
    formData.username;

  return (
    <AccountPageLayoutMB>
      <PageHeaderMB
        title="Edit profile"
        description="Update your account information and personal details."
      />

      {error && (
        <div
          className="rounded-xl border border-danger/30 bg-danger-bg/40 p-4 text-sm leading-6 text-danger"
          role="alert"
        >
          {error}
        </div>
      )}

      {message && (
        <div
          className="rounded-xl border border-success/30 bg-success-bg/30 p-4 text-sm leading-6 text-success"
          role="status"
        >
          {message}
        </div>
      )}

      <CardMB className="space-y-6">
        <div className="flex min-w-0 flex-wrap items-center gap-4 border-b border-border-subtle pb-5">
          <AvatarMB
            name={fullNameMB}
            imageUrl={formData.profile_picture || null}
            size="large"
            className="size-16"
          />

          <div className="min-w-0">
            <h2 className="break-words font-bold text-text-primary">
              Profile preview
            </h2>

            <p className="mt-1 text-sm text-text-muted">
              The preview updates as you edit your information.
            </p>
          </div>
        </div>

        <form onSubmit={handleSubmitMB} className="space-y-6">
          <section className="space-y-4">
            <h2 className="text-base font-bold text-text-primary">
              Account information
            </h2>

            <div className="grid min-w-0 gap-4 sm:grid-cols-2">
              <InputMB
                label="Username"
                name="username"
                value={formData.username}
                onChange={(event) =>
                  updateFieldMB("username", event.currentTarget.value)
                }
                minLength={3}
                maxLength={50}
                autoComplete="username"
                required
              />

              <InputMB
                label="Email address"
                name="email"
                type="email"
                value={formData.email}
                onChange={(event) =>
                  updateFieldMB("email", event.currentTarget.value)
                }
                autoComplete="email"
                required
              />

              <InputMB
                label="First name"
                name="first_name"
                value={formData.first_name}
                onChange={(event) =>
                  updateFieldMB("first_name", event.currentTarget.value)
                }
                autoComplete="given-name"
                required
              />

              <InputMB
                label="Last name"
                name="last_name"
                value={formData.last_name}
                onChange={(event) =>
                  updateFieldMB("last_name", event.currentTarget.value)
                }
                autoComplete="family-name"
                required
              />
            </div>
          </section>

          <section className="space-y-4 border-t border-border-subtle pt-5">
            <h2 className="text-base font-bold text-text-primary">
              Personal details
            </h2>

            <div className="grid min-w-0 gap-4 sm:grid-cols-2">
              <InputMB
                label="Phone number"
                name="phone_number"
                type="tel"
                value={formData.phone_number}
                onChange={(event) =>
                  updateFieldMB("phone_number", event.currentTarget.value)
                }
                autoComplete="tel"
              />

              <InputMB
                label="Date of birth"
                name="date_of_birth"
                type="date"
                value={formData.date_of_birth}
                onChange={(event) =>
                  updateFieldMB("date_of_birth", event.currentTarget.value)
                }
                autoComplete="bday"
              />
            </div>

            <InputMB
              label="Profile picture URL"
              name="profile_picture"
              type="url"
              value={formData.profile_picture}
              onChange={(event) =>
                updateFieldMB("profile_picture", event.currentTarget.value)
              }
              helperText="Enter an image URL. The current backend profile endpoint accepts a URL rather than an uploaded image file."
            />

            <div className="flex min-w-0 flex-col gap-2">
              <label
                htmlFor="profile-bio"
                className="text-sm font-medium text-text-secondary"
              >
                Biography
              </label>

              <textarea
                id="profile-bio"
                name="bio"
                value={formData.bio}
                onChange={(event) =>
                  updateFieldMB("bio", event.currentTarget.value)
                }
                rows={5}
                className="min-h-32 w-full resize-y rounded-lg border border-border bg-background-soft px-3.5 py-3 text-sm leading-7 text-text-primary transition-colors placeholder:text-text-muted focus:border-border-focus focus:outline-none focus:ring-2 focus:ring-brand-primary/15"
                placeholder="Tell others a little about yourself..."
              />
            </div>
          </section>

          <div className="flex flex-wrap items-center justify-end gap-3 border-t border-border-subtle pt-5">
            <ButtonMB
              type="button"
              variant="secondary"
              disabled={isSubmitting}
              onClick={() => {
                setFormData({
                  username: user.username,
                  email: user.email,
                  first_name: user.first_name,
                  last_name: user.last_name,
                  phone_number: user.profile?.phone_number ?? "",
                  bio: user.profile?.bio ?? "",
                  profile_picture:
                    user.profile?.profile_picture ?? "",
                  date_of_birth:
                    user.profile?.date_of_birth?.slice(0, 10) ?? "",
                });

                setError("");
                setMessage("");
              }}
            >
              Reset changes
            </ButtonMB>

            <ButtonMB
              type="submit"
              isLoading={isSubmitting}
              loadingText="Saving changes..."
            >
              Save profile
            </ButtonMB>
          </div>
        </form>
      </CardMB>
    </AccountPageLayoutMB>
  );
}