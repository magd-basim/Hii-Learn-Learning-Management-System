
import { useEffect, useState } from "react";
import { Link, useParams } from "react-router-dom";

import { handleApiErrorMB } from "../../../lib/axios";
import { verifyCertificateMB } from "../api/studentApi";

import type {
  CertificateVerificationMB,
} from "../types/studentTypes";

import LoadingSpinnerMB from "../../../components/feedback/LoadingSpinner";
import ErrorStateMB from "../../../components/feedback/ErrorState";

export default function CertificateVerificationPageMB() {
  const { verificationCode } = useParams<{
    verificationCode: string;
  }>();

  const [certificate, setCertificate] =
    useState<CertificateVerificationMB | null>(null);

  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    let isMountedMB = true;

    async function verifyCertificateRequestMB() {
      setIsLoading(true);
      setError("");
      setCertificate(null);

      if (!verificationCode?.trim()) {
        setError("Certificate verification code is missing.");
        setIsLoading(false);
        return;
      }

      try {
        const responseMB = await verifyCertificateMB(
          verificationCode,
        );

        if (isMountedMB) {
          setCertificate(responseMB);
        }
      } catch (requestErrorMB) {
        if (isMountedMB) {
          setError(handleApiErrorMB(requestErrorMB));
        }
      } finally {
        if (isMountedMB) {
          setIsLoading(false);
        }
      }
    }

    void verifyCertificateRequestMB();

    return () => {
      isMountedMB = false;
    };
  }, [verificationCode]);

  if (isLoading) {
    return (
      <section
        className="mx-auto w-full max-w-3xl py-16"
        aria-busy="true"
      >
        <div className="rounded-2xl border border-border bg-surface p-8 text-center">
          <LoadingSpinnerMB
            label="Verifying certificate..."
            size="large"
          />
        </div>
      </section>
    );
  }

  if (error) {
    return (
      <section className="mx-auto w-full max-w-3xl py-8">
        <ErrorStateMB
          title="Unable to verify certificate"
          message={error}
        />

        <div className="mt-6 text-center">
          <Link
            to="/"
            className="font-semibold text-brand-secondary transition-colors hover:text-text-primary"
          >
            Return to Hii Learn
          </Link>
        </div>
      </section>
    );
  }

  if (!certificate) {
    return (
      <section className="mx-auto w-full max-w-3xl py-8">
        <ErrorStateMB
          title="Verification result unavailable"
          message="The certificate verification service did not return a result."
        />

        <div className="mt-6 text-center">
          <Link
            to="/"
            className="font-semibold text-brand-secondary"
          >
            Return to Hii Learn
          </Link>
        </div>
      </section>
    );
  }

  const isValidMB = certificate.is_valid;

  const formattedIssueDateMB = certificate.issued_at
    ? new Intl.DateTimeFormat(undefined, {
        year: "numeric",
        month: "long",
        day: "numeric",
      }).format(new Date(certificate.issued_at))
    : null;

  return (
    <section className="mx-auto w-full max-w-3xl py-8 sm:py-12">
      <div className="overflow-hidden rounded-2xl border border-border bg-surface shadow-card">

        {/* Verification result */}
        <div
          className={[
            "border-b border-border px-6 py-8 text-center sm:px-10",
            isValidMB
              ? "bg-success-bg/30"
              : "bg-danger-bg/30",
          ].join(" ")}
        >
          <div
            className={[
              "mx-auto mb-5 grid size-16 place-items-center rounded-2xl border text-2xl font-bold",
              isValidMB
                ? "border-success/30 bg-success-bg text-success"
                : "border-danger/30 bg-danger-bg text-danger",
            ].join(" ")}
            aria-hidden="true"
          >
            {isValidMB ? "✓" : "!"}
          </div>

          <p className="mb-2 text-xs font-bold uppercase tracking-[0.2em] text-text-muted">
            Hii Learn · Certificate Verification
          </p>

          <h1 className="text-2xl font-extrabold tracking-tight text-text-primary sm:text-3xl">
            {isValidMB
              ? "Certificate verified"
              : "Certificate is not valid"}
          </h1>

          <p
            className={[
              "mt-3 text-sm font-semibold",
              isValidMB ? "text-success" : "text-danger",
            ].join(" ")}
            role="status"
          >
            {isValidMB
              ? "This certificate is recognized as valid by Hii Learn."
              : "This certificate could not be confirmed as valid."}
          </p>
        </div>

        {/* Certificate information */}
        <div className="p-6 sm:p-10">
          <h2 className="mb-6 text-lg font-bold text-text-primary">
            Certificate information
          </h2>

          <dl className="grid gap-5 sm:grid-cols-2">
            <div className="rounded-xl border border-border-subtle bg-background-soft p-4">
              <dt className="text-xs font-medium text-text-muted">
                Certificate number
              </dt>

              <dd className="mt-2 break-all font-semibold text-text-primary">
                {certificate.certificate_number || "Not available"}
              </dd>
            </div>

            <div className="rounded-xl border border-border-subtle bg-background-soft p-4">
              <dt className="text-xs font-medium text-text-muted">
                Certificate status
              </dt>

              <dd className="mt-2 font-semibold capitalize text-text-primary">
                {certificate.status || "Not available"}
              </dd>
            </div>

            <div className="rounded-xl border border-border-subtle bg-background-soft p-4 sm:col-span-2">
              <dt className="text-xs font-medium text-text-muted">
                Student name
              </dt>

              <dd className="mt-2 font-semibold text-text-primary">
                {certificate.student_name || "Not available"}
              </dd>
            </div>

            <div className="rounded-xl border border-border-subtle bg-background-soft p-4 sm:col-span-2">
              <dt className="text-xs font-medium text-text-muted">
                Course
              </dt>

              <dd className="mt-2 font-semibold text-text-primary">
                {certificate.course_title || "Not available"}
              </dd>
            </div>

            <div className="rounded-xl border border-border-subtle bg-background-soft p-4 sm:col-span-2">
              <dt className="text-xs font-medium text-text-muted">
                Issue date
              </dt>

              <dd className="mt-2 font-semibold text-text-primary">
                {formattedIssueDateMB || "Not available"}
              </dd>
            </div>
          </dl>

          <div className="mt-8 border-t border-border-subtle pt-6">
            <p className="text-sm leading-7 text-text-muted">
              This result was retrieved from the Hii Learn
              certificate verification service.
            </p>

            <Link
              to="/"
              className="mt-5 inline-flex min-h-11 items-center justify-center rounded-lg bg-brand-primary px-5 py-2.5 text-sm font-bold text-white transition-colors hover:bg-brand-primary-hover"
            >
              Return to Hii Learn
            </Link>
          </div>
        </div>
      </div>
    </section>
  );
}
