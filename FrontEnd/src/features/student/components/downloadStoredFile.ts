import apiClientMB from "../../../lib/axios";

function getSafeFilenameMB(
  contentDispositionMB: string | undefined,
  fallbackFilenameMB: string,
): string {
  const encodedMatchMB = contentDispositionMB?.match(
    /filename\*\s*=\s*UTF-8''([^;]+)/i,
  );

  const regularMatchMB = contentDispositionMB?.match(
    /filename\s*=\s*(?:"([^"]+)"|([^;]+))/i,
  );

  let filenameMB = fallbackFilenameMB;

  if (encodedMatchMB?.[1]) {
    try {
      filenameMB = decodeURIComponent(
        encodedMatchMB[1].trim().replace(/^"|"$/g, ""),
      );
    } catch {
      filenameMB = encodedMatchMB[1].trim();
    }
  } else if (regularMatchMB) {
    filenameMB = (
      regularMatchMB[1] ??
      regularMatchMB[2] ??
      fallbackFilenameMB
    ).trim();
  }

  const safeFilenameMB = filenameMB
    .replace(/[\\/:*?"<>|]/g, "_")
    .trim();

  return safeFilenameMB || fallbackFilenameMB;
}

function resolveApiFileUrlMB(fileUrlMB: string): string {
  const configuredBaseUrlMB =
    apiClientMB.defaults.baseURL ?? window.location.origin;

  const apiBaseUrlMB = new URL(
    configuredBaseUrlMB,
    window.location.origin,
  );

  const baseDirectoryMB =
    `${apiBaseUrlMB.toString().replace(/\/+$/, "")}/`;

  const downloadUrlMB = new URL(
    fileUrlMB,
    baseDirectoryMB,
  );

  if (
    downloadUrlMB.protocol !== "http:" &&
    downloadUrlMB.protocol !== "https:"
  ) {
    throw new Error("Unsupported file download URL.");
  }

  if (downloadUrlMB.origin !== apiBaseUrlMB.origin) {
    throw new Error(
      "The file URL does not belong to the configured API server.",
    );
  }

  return downloadUrlMB.toString();
}

export async function downloadStoredFileMB(
  fileUrl: string,
  fallbackFilename: string,
): Promise<void> {
  if (!fileUrl.trim()) {
    throw new Error("The file download URL is missing.");
  }

  const downloadUrlMB = resolveApiFileUrlMB(fileUrl);

  const responseMB = await apiClientMB.get<Blob>(
    downloadUrlMB,
    {
      responseType: "blob",
    },
  );

  const contentDispositionMB = responseMB.headers[
    "content-disposition"
  ] as string | undefined;

  const filenameMB = getSafeFilenameMB(
    contentDispositionMB,
    fallbackFilename,
  );

  const blobUrlMB = window.URL.createObjectURL(
    responseMB.data,
  );

  const downloadLinkMB = document.createElement("a");

  try {
    downloadLinkMB.href = blobUrlMB;
    downloadLinkMB.download = filenameMB;

    document.body.appendChild(downloadLinkMB);
    downloadLinkMB.click();
  } finally {
    downloadLinkMB.remove();

    window.setTimeout(() => {
      window.URL.revokeObjectURL(blobUrlMB);
    }, 1000);
  }
}