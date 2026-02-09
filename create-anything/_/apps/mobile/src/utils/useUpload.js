import * as React from "react";

const BASE_URL = "http://192.168.0.16:8000";

function useUpload() {
  const [loading, setLoading] = React.useState(false);

  const upload = React.useCallback(async (input) => {
    try {
      setLoading(true);

      let response;

      // React Native image picker asset
      if ("reactNativeAsset" in input && input.reactNativeAsset) {
        const asset = input.reactNativeAsset;

        const formData = new FormData();

        formData.append("file", {
          uri: asset.uri,
          name: asset.fileName || "upload.jpg",
          type: asset.mimeType || "image/jpeg",
        });

        response = await fetch(`${BASE_URL}/_create/api/upload/`, {
          method: "POST",
          body: formData,
          headers: {
            "Content-Type": "multipart/form-data",
          },
        });

      } else if ("url" in input) {
        response = await fetch(`${BASE_URL}/_create/api/upload/`, {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
          },
          body: JSON.stringify({ url: input.url }),
        });

      } else if ("base64" in input) {
        response = await fetch(`${BASE_URL}/_create/api/upload/`, {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
          },
          body: JSON.stringify({ base64: input.base64 }),
        });

      } else {
        throw new Error("Invalid upload input");
      }

      if (!response.ok) {
        const text = await response.text();
        throw new Error(`Upload failed: ${text}`);
      }

      const data = await response.json();

      return {
        url: `${BASE_URL}${data.url}`,
        mimeType: data.mimeType || null,
      };

    } catch (err) {
      if (err instanceof Error) {
        return { error: err.message };
      }
      return { error: "Upload failed" };
    } finally {
      setLoading(false);
    }
  }, []);

  return [upload, { loading }];
}

export default useUpload;
export { useUpload };
