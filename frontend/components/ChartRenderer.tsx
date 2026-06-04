"use client";
import { Line, Bar, Scatter } from "react-chartjs-2";
import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  BarElement,
  Title,
  Tooltip,
  Legend,
  Filler,
} from "chart.js";

ChartJS.register(CategoryScale, LinearScale, PointElement, LineElement, BarElement, Title, Tooltip, Legend, Filler);

type DatasetItem = {
  label: string;
  data: number[] | Array<{ x: number | string; y: number }>;
  backgroundColor?: string;
  borderColor?: string;
  fill?: boolean;
};

type ChartPayload = {
  type: string;
  labels: string[];
  datasets: DatasetItem[];
};

export function ChartRenderer({ chart }: { chart: ChartPayload | null }) {
  if (!chart) return null;

  const data = {
    labels: chart.labels,
    datasets: chart.datasets.map((dataset) => ({
      ...dataset,
      backgroundColor: dataset.backgroundColor ?? "rgba(59, 130, 246, 0.15)",
      borderColor: dataset.borderColor ?? "#3b82f6",
      pointBackgroundColor: "#3b82f6",
      pointBorderColor: "#2563eb",
      tension: 0.35,
    })),
  };

  const options = {
    responsive: true,
    maintainAspectRatio: false,
    plugins: {
      legend: { position: "top" as const, labels: { color: "#334155" } },
      title: { display: true, text: `Auto-generated ${chart.type} chart`, color: "#0f172a", font: { size: 16 } },
      tooltip: { enabled: true },
    },
    scales: {
      x: {
        grid: { display: false },
        ticks: { color: "#475569" },
      },
      y: {
        grid: { color: "rgba(148, 163, 184, 0.2)" },
        ticks: { color: "#475569" },
      },
    },
  };

  if (chart.type === "bar" || chart.type === "histogram") {
    return (
      <div className="min-h-[360px]">
        <Bar data={data} options={options} />
      </div>
    );
  }
  if (chart.type === "scatter") {
    return (
      <div className="min-h-[360px]">
        <Scatter data={data} options={options} />
      </div>
    );
  }

  return (
    <div className="min-h-[360px]">
      <Line data={data} options={options} />
    </div>
  );
}
