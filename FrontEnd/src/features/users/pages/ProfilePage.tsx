import { Link } from "react-router-dom";

import { useAuthMB } from "../../auth/context/AuthContext";

import AccountPageLayoutMB from "../components/AccountPageLayout";

import AvatarMB from "../../../components/common/Avatar";
import CardMB from "../../../components/common/Card";
import StatusBadgeMB from "../../../components/common/StatusBadge";
import PageHeaderMB from "../../../components/common/PageHeader";
import EmptyStateMB from "../../../components/feedback/EmptyState";

function formatDateMB(value?: string | null): string {
  if (!value) {
    return "Not provided";
  }

  const dateMB = new Date(value);

  if (Number.isNaN(dateMB.getTime())) {
    return value;
  }

  return new Intl.DateTimeFormat(undefined, {
    dateStyle: "medium",
  }).format(dateMB);
}

type ProfileDetailPropsMB = {
  label: string;
  value: string;
};

function ProfileDetailMB({
  label,
  value,
}: ProfileDetailPropsMB) {
  return (
    <div className="min-w-0">
      <dt className="text-xs font-semibold uppercase tracking-wide text-text-muted">
        {label}
      </dt>

      <dd className="mt-1 break-words text-sm font-medium text-text-primary">
        {value || "Not provided"}
      </dd>
    </div>
  );
}

export default function ProfilePageMB() {
  const { user } = useAuthMB();

  if (!user) {
    return (
      <AccountPageLayoutMB>
        <EmptyStateMB
          title="Profile unavailable"
          description="Your account information could not be loaded."
        />
      </AccountPageLayoutMB>
    );
  }

  const fullNameMB =
    `${user.first_name} ${user.last_name}`.trim() ||
    user.username;

  return (
    <AccountPageLayoutMB>
      <PageHeaderMB
        title="My profile"
        description="Review your personal information and account status."
        actions={
          <Link
            to="/profile/edit"
            className="inline-flex min-h-10 items-center justify-center rounded-lg bg-brand-primary px-4 py-2 text-sm font-semibold text-white transition-colors hover:bg-brand-primary-hover focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-brand-primary focus-visible:ring-offset-2"
          >
            Edit profile
          </Link>
        }
      />

      <div className="grid min-w-0 gap-5 lg:grid-cols-[minmax(0,1.3fr)_minmax(260px,0.7fr)]">
        <CardMB
          title="Personal information"
          className="space-y-6"
        >
          <div className="flex min-w-0 flex-wrap items-center gap-4">
            <AvatarMB
              name={fullNameMB}
              imageUrl={user.profile?.profile_picture}
              size="large"
              className="size-16"
            />

            <div className="min-w-0">
              <h2 className="break-words text-lg font-bold text-text-primary">
                {fullNameMB}
              </h2>

              <p className="mt-1 break-all text-sm text-text-secondary">
                {user.email}
              </p>

              <p className="mt-1 text-xs text-text-muted">
                @{user.username}
              </p>
            </div>
          </div>

          <dl className="grid min-w-0 gap-x-6 gap-y-5 sm:grid-cols-2">
            <ProfileDetailMB
              label="Username"
              value={user.username}
            />

            <ProfileDetailMB
              label="Email"
              value={user.email}
            />

            <ProfileDetailMB
              label="First name"
              value={user.first_name}
            />

            <ProfileDetailMB
              label="Last name"
              value={user.last_name}
            />

            <ProfileDetailMB
              label="Phone number"
              value={user.profile?.phone_number ?? ""}
            />

            <ProfileDetailMB
              label="Date of birth"
              value={formatDateMB(user.profile?.date_of_birth)}
            />

            <ProfileDetailMB
              label="Member since"
              value={formatDateMB(user.created_at)}
            />
          </dl>

          <div className="border-t border-border-subtle pt-5">
            <h3 className="text-xs font-semibold uppercase tracking-wide text-text-muted">
              About me
            </h3>

            <p className="mt-2 whitespace-pre-wrap break-words text-sm leading-7 text-text-secondary">
              {user.profile?.bio || "No biography has been added."}
            </p>
          </div>
        </CardMB>

        <div className="space-y-5">
          <CardMB title="Account status">
            <div className="space-y-5">
              <div className="flex items-center justify-between gap-3">
                <span className="text-sm text-text-secondary">
                  Account
                </span>

                <StatusBadgeMB
                  status={user.is_active ? "active" : "inactive"}
                />
              </div>

              <div className="flex items-center justify-between gap-3">
                <span className="text-sm text-text-secondary">
                  Email verification
                </span>

                <StatusBadgeMB
                  status={user.is_verified ? "verified" : "pending"}
                />
              </div>
            </div>
          </CardMB>

          <CardMB title="Security">
            <p className="text-sm leading-6 text-text-secondary">
              Manage your password, two-factor authentication,
              connected sign-in methods, and active sessions.
            </p>

            <div className="mt-4 flex flex-col gap-2">
              <Link
                to="/profile/security"
                className="text-sm font-semibold text-brand-secondary transition-colors hover:text-brand-primary"
              >
                Security settings
              </Link>

              <Link
                to="/profile/sessions"
                className="text-sm font-semibold text-brand-secondary transition-colors hover:text-brand-primary"
              >
                Review active sessions
              </Link>
            </div>
          </CardMB>
        </div>
      </div>
    </AccountPageLayoutMB>
  );
}