export interface RowError {
  row: number;
  email?: string;
  error: string;
}

export interface UploadSummary {
  filename: string;
  total: number;
  contacts_success: number;
  leads_success: number;
  duplicates: number;
  errors: RowError[];
  time: number;
}
