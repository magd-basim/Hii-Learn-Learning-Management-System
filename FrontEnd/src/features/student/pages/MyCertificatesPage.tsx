import { useEffect, useState } from "react";
import { Link } from "react-router-dom";

import { getMyCertificatesMB } from "../api/studentApi";
import type { CertificateMB } from "../types/studentTypes";

import { handleApiErrorMB } from "../../../lib/axios";
import { downloadStoredFileMB } from "../components/downloadStoredFile";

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
        const response = await getMyCertificatesMB();

        if (isMountedMB) {
          setCertificates(response);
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
    certificate: CertificateMB,
  ) {
    try {
      setDownloadingId(certificate.id);
      setError("");

      await downloadStoredFileMB(
        certificate.certificate_file_url,
        `${certificate.certificate_number}.pdf`,
      );
    } catch (requestError) {
      setError(handleApiErrorMB(requestError));
    } finally {
      setDownloadingId(null);
    }
  }

  if (isLoading) {
    return <p>Loading certificates...</p>;
  }

  return (
    <section className="page-section">
      <h1>My Certificates</h1>

      {error && (
        <p className="form-error">
          {error}
        </p>
      )}

      {!error && certificates.length === 0 && (
        <p>
          No certificates have been issued to you yet.
        </p>
      )}

      <div className="data-list">
        {certificates.map((certificate) => (
          <article
            className="data-card"
            key={certificate.id}
          >
            <h2>{certificate.certificate_number}</h2>

            <p>
              Course ID: {certificate.course_id}
            </p>

            <p>
              Issued at:{" "}
              {new Date(
                certificate.issued_at,
              ).toLocaleDateString()}
            </p>

            <p>
              Status: {certificate.status}
            </p>

            {certificate.status === "active" && (
              <>
                <button
                  type="button"
                  className="ui-button"
                  disabled={downloadingId !== null}
                  onClick={() =>
                    void handleDownloadCertificateMB(
                      certificate,
                    )
                  }
                >
                  {downloadingId === certificate.id
                    ? "Downloading..."
                    : "Download certificate"}
                </button>

                <p>
                  <Link
                    to={`/certificates/verify/${certificate.verification_code}`}
                  >
                    Public verification
                  </Link>
                </p>
              </>
            )}

            {certificate.status === "revoked" && (
              <p className="form-error">
                This certificate has been revoked.
              </p>
            )}
          </article>
        ))}
      </div>
    </section>
  );
}