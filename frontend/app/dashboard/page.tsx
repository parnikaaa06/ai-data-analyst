"use client";

import { useEffect, useMemo, useState } from "react";
import { useRouter } from "next/navigation";
import { Sidebar } from "../../components/Sidebar";
import { ChatWindow } from "../../components/ChatWindow";

const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

type DatasetMetadata = {
  id: number;
  name: string;
  owner: string;
  uploaded_at: string;
  description?: string;
};

type DatasetPreview = {
  schema: Array<{ name: string; dtype: string }>;
  preview: Array<Record<string, any>>;
};

type ChartPayload = {
  type: string;
  labels: string[];
  datasets: Array<{ label: string; data: number[] | Array<{ x: number | string; y: number }>; backgroundColor?: string; borderColor?: string; fill?: boolean }>;
};

type Insight = {
  title: string;
  detail: string;
  confidence?: number;
};

type ChatMessage = {
  id: string;
  role: "user" | "ai";
  text: string;
  chart?: ChartPayload;
  insights?: Insight[];
  recommendation?: string;
  confidence?: number;
};

export default function DashboardPage() {
  const router = useRouter();
  const [token, setToken] = useState<string | null>(null);
  const [datasets, setDatasets] = useState<DatasetMetadata[]>([]);
  const [activeDataset, setActiveDataset] = useState<DatasetMetadata | null>(null);
  const [selectedPreview, setSelectedPreview] = useState<DatasetPreview | null>(null);
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [query, setQuery] = useState("Show revenue by region for the last 3 months");
  const [status, setStatus] = useState("Choose a dataset to begin your analysis.");
  const [isLoading, setIsLoading] = useState(false);
  const [isUploading, setIsUploading] = useState(false);
  const [uploadName, setUploadName] = useState("Sales Insights");
  const [uploadDescription, setUploadDescription] = useState("Company sales snapshot.");

  useEffect(() => {
    if (typeof window === "undefined") return;
    const storedToken = window.localStorage.getItem("ai_data_analyst_token");
    if (!storedToken) {
      router.push("/login");
      return;
    }
    setToken(storedToken);
    loadDatasets(storedToken);
  }, [router]);

  const loadDatasets = async (authToken: string) => {
    try {
      const response = await fetch(`${API_URL}/datasets`, {
        headers: { Authorization: `Bearer ${authToken}` },
      });
      if (!response.ok) {
        router.push("/login");
        return;
      }
      const items = await response.json();
      setDatasets(items);
      setStatus(items.length ? "Select a dataset to continue." : "Upload a dataset to begin.");
    } catch (error) {
      setStatus("Unable to load datasets. Confirm the backend is running.");
    }
  };

  const loadDatasetPreview = async (dataset: DatasetMetadata, authToken: string) => {
    try {
      const response = await fetch(`${API_URL}/datasets/${dataset.id}/preview`, {
        headers: { Authorization: `Bearer ${authToken}` },
      });
      if (!response.ok) {
        setStatus("Unable to load dataset preview.");
        return;
      }
      const data = await response.json();
      setSelectedPreview(data);
    } catch (error) {
      setStatus("Unable to load dataset preview.");
    }
  };

  const handleSelectDataset = async (dataset: DatasetMetadata) => {
    if (!token) return;
    setActiveDataset(dataset);
    setStatus(`Active dataset: ${dataset.name}`);
    await loadDatasetPreview(dataset, token);
    setMessages([]);
  };

  const handleUploadDataset = async (file: File, name: string, description: string) => {
    if (!token) {
      setStatus("Login is required to upload datasets.");
      return;
    }
    setIsUploading(true);
    setStatus("Uploading dataset...");

    const formData = new FormData();
    formData.append("name", name);
    formData.append("description", description);
    formData.append("file", file);

    try {
      const response = await fetch(`${API_URL}/datasets/upload`, {
        method: "POST",
        headers: { Authorization: `Bearer ${token}` },
        body: formData,
      });
      if (!response.ok) {
        const error = await response.json();
        setStatus(`Upload failed: ${error.detail || response.statusText}`);
        setIsUploading(false);
        return;
      }
      const data = await response.json();
      setStatus("Dataset uploaded successfully.");
      await loadDatasets(token);
      setActiveDataset(data.dataset);
      await loadDatasetPreview(data.dataset, token);
      setIsUploading(false);
    } catch (error) {
      setStatus("Upload failed. Confirm the backend is running.");
      setIsUploading(false);
    }
  };

  const handleSendQuery = async () => {
    if (!activeDataset) {
      setStatus("Select a dataset before asking a question.");
      return;
    }
    if (!token) {
      setStatus("Login is required to send queries.");
      return;
    }
    if (!query.trim()) {
      setStatus("Type a question to continue.");
      return;
    }

    const userMessage: ChatMessage = {
      id: `${Date.now()}-user`,
      role: "user",
      text: query.trim(),
    };
    setMessages((current) => [...current, userMessage]);
    setQuery("");
    setIsLoading(true);
    setStatus("Generating insights...");

    try {
      const response = await fetch(`${API_URL}/chat`, {
        method: "POST",
        headers: {
          Authorization: `Bearer ${token}`,
          "Content-Type": "application/json",
        },
        body: JSON.stringify({ dataset_id: activeDataset.id, message: query.trim(), conversation_history: [] }),
      });
      if (!response.ok) {
        const error = await response.json();
        setStatus(`Query failed: ${error.detail || response.statusText}`);
        setIsLoading(false);
        return;
      }
      const body = await response.json();
      const aiMessage: ChatMessage = {
        id: `${Date.now()}-ai`,
        role: "ai",
        text: body.answer || "No answer returned.",
        chart: body.chart,
        insights: body.insights,
        recommendation: body.recommendation,
        confidence: body.insights?.[0]?.confidence,
      };
      setMessages((current) => [...current, aiMessage]);
      setStatus("Analysis ready.");
    } catch (error) {
      setStatus("Query failed. Confirm the backend is running.");
    } finally {
      setIsLoading(false);
    }
  };

  const handleLogout = () => {
    if (typeof window === "undefined") return;
    window.localStorage.removeItem("ai_data_analyst_token");
    router.push("/login");
  };

  const previewRows = useMemo(() => selectedPreview?.preview ?? [], [selectedPreview]);

  return (
    <main className="min-h-screen bg-slate-50 px-4 py-8">
      <div className="mx-auto flex max-w-[1600px] flex-col gap-8">
        <div className="rounded-[2rem] border border-slate-200 bg-white p-6 shadow-sm">
          <div className="flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
            <div>
              <p className="text-xs uppercase tracking-[0.4em] text-slate-500">SaaS Analytics</p>
              <h1 className="mt-3 text-3xl font-semibold text-slate-900">Conversational Data Intelligence</h1>
              <p className="mt-3 max-w-2xl text-sm leading-7 text-slate-600">
                Upload a dataset, ask AI questions, and receive chart-backed analysis with insights and recommendations.
              </p>
            </div>
            <button
              type="button"
              onClick={handleLogout}
              className="inline-flex items-center justify-center rounded-3xl border border-slate-200 bg-slate-50 px-5 py-3 text-sm font-semibold text-slate-700 transition hover:bg-slate-100"
            >
              Sign out
            </button>
          </div>
        </div>

        <div className="grid gap-6 xl:grid-cols-[280px_1fr]">
          <Sidebar
            datasets={datasets}
            activeDatasetId={activeDataset?.id ?? null}
            onSelectDataset={handleSelectDataset}
            onUploadDataset={handleUploadDataset}
            isUploading={isUploading}
            uploadName={uploadName}
            uploadDescription={uploadDescription}
            onUploadNameChange={setUploadName}
            onUploadDescriptionChange={setUploadDescription}
            setUploadFile={() => undefined}
            status={status}
          />

          <div className="flex min-h-[calc(100vh-4rem)] flex-col gap-6">
            <ChatWindow
              messages={messages}
              query={query}
              onQueryChange={setQuery}
              onSend={handleSendQuery}
              isLoading={isLoading}
              activeDatasetName={activeDataset?.name}
            />

            {previewRows.length > 0 && (
              <section className="rounded-[2rem] border border-slate-200 bg-white p-6 shadow-sm">
                <div className="mb-4 flex flex-wrap items-center justify-between gap-4">
                  <div>
                    <h2 className="text-xl font-semibold text-slate-900">Dataset Preview</h2>
                    <p className="text-sm text-slate-500">Visualize sample rows from the active dataset.</p>
                  </div>
                  <span className="rounded-full bg-slate-50 px-3 py-2 text-sm text-slate-600">{activeDataset?.name}</span>
                </div>
                <div className="overflow-x-auto">
                  <table className="min-w-full text-sm text-slate-700">
                    <thead>
                      <tr>
                        {Object.keys(previewRows[0]).map((column) => (
                          <th key={column} className="whitespace-nowrap border-b border-slate-200 px-4 py-3 text-left font-medium text-slate-600">
                            {column}
                          </th>
                        ))}
                      </tr>
                    </thead>
                    <tbody>
                      {previewRows.slice(0, 5).map((row, rowIndex) => (
                        <tr key={rowIndex} className={rowIndex % 2 === 0 ? "bg-slate-50" : "bg-white"}>
                          {Object.values(row).map((value, cellIndex) => (
                            <td key={cellIndex} className="whitespace-nowrap border-b border-slate-100 px-4 py-3">{String(value)}</td>
                          ))}
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </section>
            )}
          </div>
        </div>
      </div>
    </main>
  );
}
