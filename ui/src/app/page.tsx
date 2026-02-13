import { PipelineStatus } from "@/components/PipelineStatus";
import { GitBranch, CheckCircle2, AlertCircle, Clock } from "lucide-react";

export default function Home() {
  return (
    <div className="space-y-8">
      <div>
        <h1 className="text-3xl font-bold tracking-tight">Dashboard</h1>
        <p className="text-zinc-500 dark:text-zinc-400">
          Real-time monitoring and performance metrics for the SyncFlow Enterprise Data Pipeline.
        </p>
      </div>

      <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-4">
        {[
          { label: "Total Runs", value: "1,234", icon: GitBranch, change: "+12%" },
          { label: "Success Rate", value: "98.5%", icon: CheckCircle2, text: "text-green-600" },
          { label: "Avg Duration", value: "14m 32s", icon: Clock },
          { label: "Failed Runs", value: "3", icon: AlertCircle, text: "text-red-600" },
        ].map((stat) => (
          <div
            key={stat.label}
            className="rounded-xl border border-zinc-200 bg-white p-6 shadow-sm dark:border-zinc-800 dark:bg-zinc-950"
          >
            <div className="flex items-center justify-between space-y-0 pb-2">
              <h3 className="text-sm font-medium text-zinc-500 dark:text-zinc-400">
                {stat.label}
              </h3>
              <stat.icon className={`h-4 w-4 ${stat.text || "text-zinc-500 dashed"}`} />
            </div>
            <div className="text-2xl font-bold">{stat.value}</div>
            <p className="text-xs text-zinc-500 dark:text-zinc-400">
              {stat.change && <span className="text-green-500">{stat.change}</span>} from last month
            </p>
          </div>
        ))}
      </div>

      <div className="rounded-xl border border-zinc-200 bg-white p-6 shadow-sm dark:border-zinc-800 dark:bg-zinc-950">
        <div className="mb-6">
          <h2 className="text-lg font-semibold">Latest Pipeline Status</h2>
          <p className="text-sm text-zinc-500">Real-time visualization of the current ETL process.</p>
        </div>
        <PipelineStatus />
      </div>

      <div className="grid gap-4 md:grid-cols-2">
        <div className="rounded-xl border border-zinc-200 bg-white p-6 shadow-sm dark:border-zinc-800 dark:bg-zinc-950">
          <h3 className="font-semibold mb-4">Recent Activity</h3>
          <div className="space-y-4">
            {[1, 2, 3].map((i) => (
              <div key={i} className="flex items-center gap-4 border-b border-zinc-100 pb-4 last:border-0 last:pb-0 dark:border-zinc-800">
                <div className="h-8 w-8 rounded-full bg-green-100 flex items-center justify-center dark:bg-green-900/30">
                  <CheckCircle2 className="h-4 w-4 text-green-600 dark:text-green-400" />
                </div>
                <div>
                  <p className="text-sm font-medium">Pipeline execution #202{i} completed</p>
                  <p className="text-xs text-zinc-500">2 hours ago</p>
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
}
