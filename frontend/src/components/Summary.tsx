import type { UploadSummary } from "../types";

export default function Summary({ data }: { data: UploadSummary }) {
  return (
    <div style={{ marginTop: 24 }}>
      <h2>Upload Summary for {data.filename}</h2>
      <ul>
        <li>
          <strong>Total Rows:</strong> {data.total}
        </li>
        <li>
          <strong>Contacts Created:</strong> {data.contacts_success}
        </li>
        <li>
          <strong>Leads Created:</strong> {data.leads_success}
        </li>
        <li>
          <strong>Duplicates:</strong> {data.duplicates}
        </li>
        <li>
          <strong>Errors:</strong> {data.errors.length}
        </li>
        <li>
          <strong>Runtime:</strong> {data.time.toFixed(2)} seconds
        </li>
      </ul>

      {data.errors.length > 0 && (
        <div style={{ marginTop: 16 }}>
          <h3>Error Details</h3>
          <table style={{ width: "100%", borderCollapse: "collapse" }}>
            <thead>
              <tr>
                <th style={{ borderBottom: "1px solid #ddd", padding: 8 }}>
                  Row
                </th>
                <th style={{ borderBottom: "1px solid #ddd", padding: 8 }}>
                  Email
                </th>
                <th style={{ borderBottom: "1px solid #ddd", padding: 8 }}>
                  Error
                </th>
              </tr>
            </thead>
            <tbody>
              {data.errors.map((e, i) => (
                <tr key={i}>
                  <td style={{ borderBottom: "1px solid #eee", padding: 8 }}>
                    {e.row}
                  </td>
                  <td style={{ borderBottom: "1px solid #eee", padding: 8 }}>
                    {e.email || "-"}
                  </td>
                  <td style={{ borderBottom: "1px solid #eee", padding: 8 }}>
                    {e.error}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
}
