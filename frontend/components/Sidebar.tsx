"use client";
import type { ChangeEvent } from "react";
import { FilePlus, LayoutDashboard, LogOut } from "lucide-react";

type DatasetMetadata = {
  id: number;
  name: string;
  owner: string;
  uploaded_at: string;
  description?: string;
};

type SidebarProps = {
  datasets: DatasetMetadata[];
  activeDatasetId: number | null;
  onSelectDataset: (dataset: DatasetMetadata) => void;
  onUploadDataset: (file: File, name: string, description: string) => void;
  isUploading: boolean;
  uploadName: string;
  uploadDescription: string;
  onUploadNameChange: (value: string) => void;
  onUploadDescriptionChange: (value: string) => void;
  setUploadFile: (file: File | null) => void;
  status: string;
};

export function Sidebar({
  datasets,
  activeDatasetId,
  onSelectDataset,
  onUploadDataset,
  isUploading,
  uploadName,
  uploadDescription,
  onUploadNameChange,
  onUploadDescriptionChange,
  setUploadFile,
  status,
}: SidebarProps) {
  const handleFileChange = (event: React.ChangeEvent<HTMLInputElement>) => {
    const file = event.target.files?.[0] ?? null;
    setUploadFile(file);
  };

  return (
    <aside className="flex min-h-[calc(100vh-64px)] flex-col rounded-[2rem] border border-slate-200 bg-white p-6 shadow-sm xl:sticky xl:top-10 xl:h-[calc(100vh-4rem)]">
      <div className="mb-6 flex items-center justify-between gap-3">
        <div>
          <p className="text-xs uppercase tracking-[0.35em] text-slate-500">AI Data Analyst</p>
          <h2 className="mt-3 text-2xl font-semibold text-slate-900">Workspace</h2>
        </div>
        <div className="rounded-2xl bg-slate-50 p-3 text-slate-600 shadow-sm">
          <LayoutDashboard className="h-5 w-5" />
        </div>
      </div>

      <button
        type="button"
        onClick={() => document.getElementById("dataset-upload")?.click()}
        className="mb-6 inline-flex w-full items-center justify-center gap-2 rounded-3xl bg-slate-900 px-4 py-3 text-sm font-semibold text-white transition hover:bg-slate-800"
      >
        <FilePlus className="h-4 w-4" />
        New Dataset
      </button>

      <input id="dataset-upload" type="file" accept=".csv" className="hidden" onChange={handleFileChange} />

      <div className="mb-6 rounded-3xl border border-slate-200 bg-slate-50 p-4">
        <label className="mb-2 block text-sm font-medium text-slate-700">Name</label>
        <input
          value={uploadName}
          onChange={(event) => onUploadNameChange(event.target.value)}
          className="w-full rounded-2xl border border-slate-200 bg-white px-4 py-3 text-sm text-slate-900 outline-none focus:border-slate-400"
          placeholder="Sales insights"
        />
        <label className="mt-4 mb-2 block text-sm font-medium text-slate-700">Description</label>
        <textarea
          value={uploadDescription}
          onChange={(event) => onUploadDescriptionChange(event.target.value)}
          className="w-full rounded-2xl border border-slate-200 bg-white px-4 py-3 text-sm text-slate-900 outline-none focus:border-slate-400"
          rows={3}
          placeholder="Short dataset description"
        />
        <button
          type="button"
          onClick={() => {
            const input = document.getElementById("dataset-upload") as HTMLInputElement | null;
            const file = input?.files?.[0] ?? null;
            if (file) onUploadDataset(file, uploadName, uploadDescription);
          }}
          disabled={isUploading}
          className="mt-4 inline-flex w-full items-center justify-center rounded-3xl bg-slate-900 px-4 py-3 text-sm font-semibold text-white transition hover:bg-slate-800 disabled:cursor-not-allowed disabled:opacity-60"
        >
          {isUploading ? "Uploading..." : "Upload dataset"}
        </button>
      </div>

      <div className="mb-4 flex items-center justify-between">
        <h3 className="text-sm font-semibold text-slate-900">Datasets</h3>
        <span className="rounded-full bg-slate-100 px-3 py-1 text-xs font-medium text-slate-500">{datasets.length}</span>
      </div>

      <div className="space-y-3 overflow-y-auto pr-1">
        {datasets.length === 0 ? (
          <p className="text-sm text-slate-500">Upload a dataset to begin analysis.</p>
        ) : (
          datasets.map((dataset) => (
            <button
              key={dataset.id}
              type="button"
              onClick={() => onSelectDataset(dataset)}
              className={`w-full rounded-3xl border px-4 py-4 text-left transition ${
                dataset.id === activeDatasetId
                  ? "border-slate-900 bg-slate-900 text-white"
                  : "border-slate-200 bg-white text-slate-900 hover:border-slate-300"
              }`}
            >
              <span className="block text-sm font-semibold">{dataset.name}</span>
              <span className="mt-1 block text-xs text-slate-500">{dataset.owner}</span>
            </button>
          ))
        )}
      </div>

      <p className="mt-auto pt-6 text-xs text-slate-400">{status || "Dataset list updates after upload."}</p>
    </aside>
  );
}
