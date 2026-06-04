"use client";
import { useState } from "react";
import { ChartRenderer } from "./ChartRenderer";
import { Download, Sparkles } from "lucide-react";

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

type AnalysisMessage = {
  id: string;
  role: "user" | "ai";
  text: string;
  chart?: ChartPayload;
  insights?: Insight[];
  recommendation?: string;
  confidence?: number;
};

type AnalysisCardProps = {
  message: AnalysisMessage;
};

export function AnalysisCard({ message }: AnalysisCardProps) {
  const [explanation, setExplanation] = useState<string>("");

  const handleExplain = () => {
    if (!message.chart) {
      setExplanation("No chart available to explain.");
      return;
    }

    const base = `This ${message.chart.type} chart is generated from the dataset response.`;
    const details = {
      line: "It visualizes values over time so you can see trends, seasonality, and momentum.",
      bar: "It compares values across categories so you can identify top-performing segments.",
      scatter: "It plots paired values to reveal relationships or correlations between two variables.",
      histogram: "It shows the distribution of values to surface common ranges and outliers.",
    }[message.chart.type] ?? "It summarizes the requested data in chart form. ";

    const insightText = message.insights?.length
      ? ` ${message.insights.length} insight${message.insights.length === 1 ? "" : "s"} were extracted to support this view.`
      : "";

    setExplanation(`${base} ${details}${insightText}`);
  };

  const handleDownload = () => {
    const report = [`Answer: ${message.text}`];
    if (message.recommendation) report.push(`Recommendation: ${message.recommendation}`);
    if (message.insights?.length) report.push("Insights:", ...message.insights.map((item) => `- ${item.title}: ${item.detail}`));
    if (message.confidence !== undefined) report.push(`Confidence: ${Math.round(message.confidence * 100)}%`);
    const blob = new Blob([report.join("\n")], { type: "text/plain;charset=utf-8" });
    const url = URL.createObjectURL(blob);
    const link = document.createElement("a");
    link.href = url;
    link.download = `ai-analysis-${message.id}.txt`;
    link.click();
    URL.revokeObjectURL(url);
  };

  return (
    <div className="space-y-5 text-slate-900">
      <div className="space-y-3">
        <p className="text-base leading-7">{message.text}</p>
        <div className="flex flex-wrap items-center gap-3 text-sm text-slate-500">
          <span className="rounded-full bg-slate-100 px-3 py-1">Confidence: {message.confidence !== undefined ? `${Math.round(message.confidence * 100)}%` : "Estimated"}</span>
          {message.recommendation && <span className="rounded-full bg-slate-100 px-3 py-1">Recommendation included</span>}
        </div>
      </div>

      {message.chart && (
        <div className="overflow-hidden rounded-3xl border border-slate-200 bg-white shadow-sm p-4">
          <ChartRenderer chart={message.chart} />
        </div>
      )}

      {message.insights?.length ? (
        <div className="rounded-3xl border border-slate-200 bg-slate-50 p-4">
          <div className="mb-3 flex items-center justify-between">
            <div>
              <p className="text-sm font-semibold text-slate-900">Insights</p>
              <p className="text-sm text-slate-500">Key takeaways extracted from the dataset.</p>
            </div>
            <Sparkles className="h-5 w-5 text-slate-400" />
          </div>
          <ul className="space-y-3 text-sm text-slate-700">
            {message.insights.map((item, index) => (
              <li key={index} className="rounded-3xl bg-white p-4 shadow-sm">
                <p className="font-semibold text-slate-900">{item.title}</p>
                <p className="mt-1 text-slate-500">{item.detail}</p>
              </li>
            ))}
          </ul>
        </div>
      ) : null}

      {message.recommendation ? (
        <div className="rounded-3xl border border-slate-200 bg-slate-50 p-4 text-sm text-slate-700">
          <p className="font-semibold text-slate-900">Recommendation</p>
          <p className="mt-2">{message.recommendation}</p>
        </div>
      ) : null}

      <div className="flex flex-wrap gap-3">
        <button
          type="button"
          onClick={handleExplain}
          className="rounded-3xl border border-slate-200 bg-slate-100 px-4 py-2 text-sm font-semibold text-slate-700 transition hover:bg-slate-200"
        >
          Explain this chart
        </button>
        <button
          type="button"
          onClick={handleDownload}
          className="inline-flex items-center gap-2 rounded-3xl bg-slate-900 px-4 py-2 text-sm font-semibold text-white transition hover:bg-slate-800"
        >
          <Download className="h-4 w-4" />
          Download report
        </button>
      </div>

      {explanation && (
        <div className="rounded-3xl border border-slate-200 bg-slate-50 p-4 text-sm text-slate-600">
          {explanation}
        </div>
      )}
    </div>
  );
}
