import { useState } from "react";
import UploadFile from "./components/UploadFile";
import Summary from "./components/Summary";
import type { UploadSummary } from "./types";

export default function App() {
  const [summary, setSummary] = useState<UploadSummary | null>(null);

  return (
    <div
      style={{
        maxWidth: 900,
        margin: "40px auto",
        padding: 16,
        fontFamily: "system-ui, sans-serif",
      }}
    >
      <h1>HubSpot CSV Importer</h1>
      <p>
        Upload a CSV with columns: <code>name, email, company, phone</code>.
      </p>
      <UploadFile onComplete={setSummary} />
      {summary && <Summary data={summary} />}
    </div>
  );
}
