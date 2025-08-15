export type RowError = { row: number; email?: string; error: string };
export type UploadSummary = {
  total: number;
  success: number;
  duplicates: number;
  errors: RowError[];
  time: number;
  filename: string;
};
