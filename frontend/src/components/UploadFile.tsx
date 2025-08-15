/* eslint-disable @typescript-eslint/no-explicit-any */
import { useState } from "react";
import { uploadCsv } from "../api";
import type { UploadSummary } from "../types";

export default function UploadFile({
  onComplete,
}: {
  onComplete: (s: UploadSummary) => void;
}) {
  const [file, setFile] = useState<File | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const handleUpload = async (method: "batch" | "sequential") => {
    if (!file) {
      setError("Please select a CSV file.");
      return;
    }
    setError(null);
    setLoading(true);
    try {
      const data = await uploadCsv(file, method);
      onComplete({ ...data, filename: file.name });
    } catch (e: any) {
      setError(e?.response?.data?.detail || "Upload failed");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div
      style={{
        border: "1px solid #ddd",
        borderRadius: 12,
        padding: 16,
        marginTop: 16,
      }}
    >
      <input
        type="file"
        accept=".csv"
        onChange={(e) => setFile(e.target.files?.[0] || null)}
      />
      <button disabled={loading} onClick={() => handleUpload("sequential")}>
        {loading ? "Uploading…" : "Upload Sequentially"}
      </button>
      <button disabled={loading} onClick={() => handleUpload("batch")}>
        {loading ? "Uploading…" : "Upload in Batch"}
      </button>
      {error && <p style={{ color: "crimson", marginTop: 8 }}>{error}</p>}
    </div>
  );
}
