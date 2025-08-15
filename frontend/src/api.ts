import axios from "axios";

export async function uploadCsv(
  file: File,
  method: "batch" | "sequential" = "batch"
) {
  const form = new FormData();
  form.append("file", file);
  form.append("method", method);

  const res = await axios.post("/api/upload", form, {
    headers: { "Content-Type": "multipart/form-data" },
  });
  return res.data;
}
