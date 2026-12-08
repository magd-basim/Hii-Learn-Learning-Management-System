import apiClientMB from "../../../lib/axios";

export async function downloadStoredFileMB(
  fileUrl: string,
  fallbackFilename: string,
): Promise<void> {
  const downloadUrl = new URL(
    fileUrl,
    apiClientMB.defaults.baseURL ??
      window.location.origin,
  ).toString();

  const response = await apiClientMB.get<Blob>(
    downloadUrl,
    {
      responseType: "blob",
    },
  );

  const contentDisposition = response.headers[
    "content-disposition"
  ] as string | undefined;

  const encodedFilename = contentDisposition?.match(
    /filename\*=UTF-8''([^;]+)/i,
  )?.[1];

  const regularFilename = contentDisposition?.match(
    /filename="?([^";]+)"?/i,
  )?.[1];

  const filename = encodedFilename
    ? decodeURIComponent(encodedFilename)
    : regularFilename ?? fallbackFilename;

  const blobUrl = window.URL.createObjectURL(
    response.data,
  );

  const downloadLink = document.createElement("a");

  downloadLink.href = blobUrl;
  downloadLink.download = filename;

  document.body.appendChild(downloadLink);
  downloadLink.click();
  downloadLink.remove();

  window.setTimeout(() => {
    window.URL.revokeObjectURL(blobUrl);
  }, 1000);
}