import { useEffect, useState } from "react";
import { Link, useParams } from "react-router-dom";

import { handleApiErrorMB } from "../../../lib/axios";
import { verifyCertificateMB } from "../api/studentApi";

import type {
  CertificateVerificationMB,
} from "../types/studentTypes";

export default function CertificateVerificationPageMB() {
  const { verificationCode } = useParams();

  const [certificate, setCertificate] =
    useState<CertificateVerificationMB | null>(null);

  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    async function verifyCertificateRequestMB() {
      if (!verificationCode) {
        setError("Verification code is missing.");
        setLoading(false);
        return;
      }

      try {
        setLoading(true);
        setError("");

        const response =
          await verifyCertificateMB(verificationCode);

        setCertificate(response);
      } catch (requestError) {
        setError(handleApiErrorMB(requestError));
      } finally {
        setLoading(false);
      }
    }

    verifyCertificateRequestMB();
  }, [verificationCode]);

  if (loading) {
    return (
      <section className="page-section">
        <p className="page-loading">Verifying certificate...</p>
      </section>
    );
  }

  if (error) {
    return (
      <section className="page-section">
        <div className="error-state">{error}</div>
      </section>
    );
  }

  if (!certificate) {
    return (
      <section className="page-section">
        <div className="empty-state">
          Certificate verification result is unavailable.
        </div>
      </section>
    );
  }

  return (
    <section className="page-section">
      <div className="ui-card">
        <h1>Certificate verification</h1>

        <p>
          <strong>Verification result: </strong>
          <span
            className={
              certificate.is_valid
                ? "status-badge status-verified"
                : "status-badge status-failed"
            }
          >
            {certificate.is_valid ? "Valid" : "Invalid"}
          </span>
        </p>

        <dl className="details-list">
          <dt>Certificate number</dt>
          <dd>{certificate.certificate_number || "—"}</dd>

          <dt>Course</dt>
          <dd>{certificate.course_title || "—"}</dd>

          <dt>Student</dt>
          <dd>{certificate.student_name || "—"}</dd>

          <dt>Issue date</dt>
          <dd>
            {certificate.issued_at
              ? new Date(certificate.issued_at).toLocaleDateString()
              : "—"}
          </dd>

          <dt>Status</dt>
          <dd>{certificate.status || "—"}</dd>
        </dl>

        <p>
          <Link to="/">Return to Hii Learn</Link>
        </p>
      </div>
    </section>
  );
}