"use client"

import { motion } from "framer-motion"
import { CheckCircle2, Circle, AlertCircle } from "lucide-react"
import { clsx } from "clsx"
import { useEffect, useState } from "react"

type StageStatus = "pending" | "running" | "completed" | "failed"

interface Stage {
    id: string
    name: string
    status: StageStatus
}

interface PipelineData {
    connected: boolean
    stages: Stage[]
    lastUpdated: string
}

export function PipelineStatus() {
    const [data, setData] = useState<PipelineData | null>(null);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState<string | null>(null);

    useEffect(() => {
        const fetchData = async () => {
            try {
                const response = await fetch('/api/pipeline-status');
                if (!response.ok) throw new Error('Failed to fetch status');
                const result = await response.json();
                setData(result);
            } catch (err) {
                setError('Failed to connect to pipeline backend');
                console.error(err);
            } finally {
                setLoading(false);
            }
        };

        fetchData();
        // Poll every 5 seconds
        const interval = setInterval(fetchData, 5000);
        return () => clearInterval(interval);
    }, []);

    if (loading && !data) return <div className="text-zinc-500 text-sm">Loading pipeline status...</div>;
    if (error) return <div className="text-red-500 text-sm flex items-center gap-2"><AlertCircle size={16} /> {error}</div>;

    return (
        <div className="w-full space-y-8">
            <div className="flex items-center justify-between">
                <h2 className="text-xl font-semibold text-zinc-900 dark:text-zinc-100">
                    Pipeline Status
                </h2>
                <span className={clsx(
                    "px-2.5 py-0.5 rounded-full text-xs font-medium",
                    data?.connected ? "bg-emerald-100 text-emerald-800 dark:bg-emerald-900/30 dark:text-emerald-400" : "bg-yellow-100 text-yellow-800"
                )}>
                    {data?.connected ? "Active" : "Disconnected"}
                </span>
            </div>

            <div className="relative">
                {/* Connection Line */}
                <div className="absolute top-5 left-0 w-full h-0.5 bg-zinc-200 dark:bg-zinc-800" />

                <div className="relative grid grid-cols-4 gap-4">
                    {data?.stages.map((stage, index) => (
                        <div key={stage.id} className="flex flex-col items-center gap-3">
                            <motion.div
                                initial={{ scale: 0.8, opacity: 0 }}
                                animate={{ scale: 1, opacity: 1 }}
                                transition={{ delay: index * 0.1 }}
                                className={clsx(
                                    "relative z-10 flex items-center justify-center w-10 h-10 rounded-full border-2 bg-white dark:bg-black transition-colors duration-300",
                                    {
                                        "border-emerald-500 text-emerald-500": stage.status === "completed",
                                        "border-blue-500 text-blue-500": stage.status === "running",
                                        "border-zinc-300 text-zinc-300 dark:border-zinc-700 dark:text-zinc-700": stage.status === "pending",
                                        "border-red-500 text-red-500": stage.status === "failed",
                                    }
                                )}
                            >
                                {stage.status === "completed" ? (
                                    <CheckCircle2 className="w-5 h-5" />
                                ) : stage.status === "running" ? (
                                    <motion.div
                                        animate={{ rotate: 360 }}
                                        transition={{ repeat: Infinity, duration: 2, ease: "linear" }}
                                    >
                                        <Circle className="w-5 h-5 border-t-transparent" />
                                    </motion.div>
                                ) : stage.status === "failed" ? (
                                    <AlertCircle className="w-5 h-5" />
                                ) : (
                                    <Circle className="w-5 h-5" />
                                )}
                            </motion.div>

                            <div className="text-center">
                                <span className={clsx(
                                    "text-sm font-medium",
                                    {
                                        "text-zinc-900 dark:text-zinc-100": stage.status !== "pending",
                                        "text-zinc-500 dark:text-zinc-500": stage.status === "pending",
                                    }
                                )}>
                                    {stage.name}
                                </span>
                            </div>
                        </div>
                    ))}
                </div>
            </div>
            <div className="text-xs text-zinc-400 text-right">
                Last updated: {data?.lastUpdated ? new Date(data.lastUpdated).toLocaleTimeString() : 'Never'}
            </div>
        </div>
    )
}
