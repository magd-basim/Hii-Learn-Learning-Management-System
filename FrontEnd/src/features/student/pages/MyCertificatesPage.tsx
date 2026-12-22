import { useEffect, useState } from "react";
import { Link } from "react-router-dom";

import { getMyCertificatesMB } from "../api/studentApi";

import type {
  CertificateMB,
} from "../types/studentTypes";

import { handleApiErrorMB } from "../../../lib/axios";

import {
  downloadStoredFileMB,
} from "../components/downloadStoredFile";

import "../student-workspace.css";

function formatCertificateDateMB(value: string): string {
  const dateMB = new Date(value);

  if (Number.isNaN(dateMB.getTime())) {
    return "Date unavailable";
  }

  return dateMB.toLocaleDateString(undefined, {
    year: "numeric",
    month: "long",
    day: "numeric",
  });
}

export default function MyCertificatesPageMB() {
  const [certificates, setCertificates] = useState<
    CertificateMB[]
  >([]);

  const [downloadingId, setDownloadingId] =
    useState<number | null>(null);

  const [error, setError] = useState("");
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    let isMountedMB = true;

    async function loadMyCertificatesMB() {
      setIsLoading(true);
      setError("");

      try {
        const responseMB = await getMyCertificatesMB();

        if (isMountedMB) {
          setCertificates(
            [...responseMB].sort(
              (firstMB, secondMB) =>
                new Date(secondMB.issued_at).getTime() -
                new Date(firstMB.issued_at).getTime(),
            ),
          );
        }
      } catch (requestError) {
        if (isMountedMB) {
          setError(handleApiErrorMB(requestError));
        }
      } finally {
        if (isMountedMB) {
          setIsLoading(false);
        }
      }
    }

    void loadMyCertificatesMB();

    return () => {
      isMountedMB = false;
    };
  }, []);

  async function handleDownloadCertificateMB(
    certificateMB: CertificateMB,
  ) {
    if (certificateMB.status !== "active") {
      setError("Revoked certificates cannot be downloaded.");
      return;
    }

    try {
      setDownloadingId(certificateMB.id);
      setError("");

      await downloadStoredFileMB(
        certificateMB.certificate_file_url,
        `${certificateMB.certificate_number}.pdf`,
      );
    } catch (requestError) {
      setError(handleApiErrorMB(requestError));
    } finally {
      setDownloadingId(null);
    }
  }

  const activeCertificatesMB = certificates.filter(
    (certificateMB) =>
      certificateMB.status === "active",
  );

  const revokedCertificatesMB = certificates.filter(
    (certificateMB) =>
      certificateMB.status === "revoked",
  );

  if (isLoading) {
    return (
      <section className="student-page">
        <header className="student-page-heading">
          <div>
            <span className="student-eyebrow">
              ACHIEVEMENTS
            </span>

            <h1>My certificates</h1>

            <p>Loading your issued certificates...</p>
          </div>
        </header>

        <div
          className="student-course-grid"
          aria-label="Loading certificates"
          aria-busy="true"
        >
          {Array.from({ length: 2 }).map((_, indexMB) => (
            <div
              className="student-course-card student-skeleton-card"
              key={indexMB}
            >
              <span />
              <span />
              <span />
            </div>
          ))}
        </div>
      </section>
    );
  }

  return (
    <section className="student-page">
      <header className="student-page-heading">
        <div>
          <span className="student-eyebrow">
            ACHIEVEMENTS
          </span>

          <h1>My certificates</h1>

          <p>
            Access your issued course certificates and verify
            their authenticity.
          </p>
        </div>

        <Link
          className="student-secondary-action"
          to="/student/progress"
        >
          View learning progress
        </Link>
      </header>

      {error && (
        <div className="student-alert" role="alert">
          <strong>Certificate action could not be completed.</strong>
          <p>{error}</p>
        </div>
      )}

      <section
        className="student-stats-grid"
        aria-label="Certificate summary"
      >
        <article className="student-stat-card">
          <span
            className="student-stat-symbol"
            aria-hidden="true"
          >
            C
          </span>

          <div>
            <p>Total certificates</p>
            <strong>{certificates.length}</strong>
          </div>
        </article>

        <article className="student-stat-card student-stat-card-accent">
          <span
            className="student-stat-symbol"
            aria-hidden="true"
          >
            A
          </span>

          <div>
            <p>Active certificates</p>
            <strong>{activeCertificatesMB.length}</strong>
          </div>
        </article>

        <article className="student-stat-card">
          <span
            className="student-stat-symbol"
            aria-hidden="true"
          >
            R
          </span>

          <div>
            <p>Revoked certificates</p>
            <strong>{revokedCertificatesMB.length}</strong>
          </div>
        </article>

        <article className="student-stat-card">
          <span
            className="student-stat-symbol"
            aria-hidden="true"
          >
            V
          </span>

          <div>
            <p>Available verifications</p>
            <strong>{activeCertificatesMB.length}</strong>
          </div>
        </article>
      </section>

      {certificates.length === 0 ? (
        <div className="student-empty-state">
          <span aria-hidden="true">C</span>

          <h2>No certificates issued yet</h2>

          <p>
            Certificates will appear here when they are issued
            for your completed courses.
          </p>

          <Link
            className="student-primary-action"
            to="/student/courses"
          >
            View my courses
          </Link>
        </div>
      ) : (
        <>
          <section className="student-content-section">
            <div className="student-section-heading">
              <div>
                <h2>Issued certificates</h2>

                <p>
                  Your certificates, ordered by issue date.
                </p>
              </div>
            </div>

            <div className="student-course-grid">
              {certificates.map((certificateMB) => {
                const isActiveMB =
                  certificateMB.status === "active";

                return (
                  <article
                    className="student-course-card"
                    key={certificateMB.id}
                  >
                    <div className="student-course-card-content">
                      <div className="student-course-card-top">
                        <span className="student-course-label">
                          HII LEARN CERTIFICATE
                        </span>

                        <span
                          className={`student-enrollment-status ${
                            isActiveMB
                              ? "student-enrollment-status-active"
                              : "student-enrollment-status-pending"
                          }`}
                        >
                          {isActiveMB
                            ? "Active"
                            : "Revoked"}
                        </span>
                      </div>

                      <div
                        className="student-stat-symbol"
                        aria-hidden="true"
                      >
                        C
                      </div>

                      <h2>
                        Certificate of completion
                      </h2>

                      <div className="student-progress-block">
                        <span className="student-course-label">
                          CERTIFICATE NUMBER
                        </span>

                        <strong>
                          {certificateMB.certificate_number}
                        </strong>
                      </div>

                      <div className="student-course-details">
                        <span>
                          Course ID:{" "}
                          <strong>
                            {certificateMB.course_id}
                          </strong>
                        </span>

                        <span>
                          Enrollment ID:{" "}
                          <strong>
                            {certificateMB.enrollment_id}
                          </strong>
                        </span>
                      </div>

                      <div className="student-progress-block">
                        <span className="student-course-label">
                          ISSUE DATE
                        </span>

                        <strong>
                          {formatCertificateDateMB(
                            certificateMB.issued_at,
                          )}
                        </strong>
                      </div>

                      {isActiveMB ? (
                        <>
                          <button
                            type="button"
                            className="student-primary-action"
                            disabled={downloadingId !== null}
                            onClick={() =>
                              void handleDownloadCertificateMB(
                                certificateMB,
                              )
                            }
                          >
                            {downloadingId === certificateMB.id
                              ? "Downloading..."
                              : "Download certificate"}
                          </button>

                          <Link
                            className="student-secondary-action"
                            to={`/certificates/verify/${encodeURIComponent(
                              certificateMB.verification_code,
                            )}`}
                          >
                            Verify certificate
                          </Link>
                        </>
                      ) : (
                        <div className="student-alert">
                          <strong>
                            This certificate is revoked.
                          </strong>

                          {certificateMB.revocation_reason && (
                            <p>
                              {certificateMB.revocation_reason}
                            </p>
                          )}

                          {certificateMB.revoked_at && (
                            <p>
                              Revoked on:{" "}
                              {formatCertificateDateMB(
                                certificateMB.revoked_at,
                              )}
                            </p>
                          )}
                        </div>
                      )}
                    </div>
                  </article>
                );
              })}
            </div>
          </section>
        </>
      )}
    </section>
  );
}