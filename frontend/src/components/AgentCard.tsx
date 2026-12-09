import { motion } from 'framer-motion';
import {
  Compass,
  Wallet,
  Building2,
  CalendarDays,
  Layers,
  CheckCircle2,
  Loader2,
  RefreshCw,
  AlertCircle,
} from 'lucide-react';
import type { AgentExecutionState } from '../types/travel';
import { GlassPanel } from './GlassPanel';

const AGENT_ICONS: Record<string, typeof Compass> = {
  DestinationAgent: Compass,
  BudgetAgent: Wallet,
  HotelAgent: Building2,
  ItineraryAgent: CalendarDays,
  CoordinatorAgent: Layers,
};

interface AgentCardProps {
  agent: AgentExecutionState;
  index: number;
}

export function AgentCard({ agent, index }: AgentCardProps) {
  const Icon = AGENT_ICONS[agent.agent_name] || Layers;
  const latestFinding =
    agent.findings.length > 0 ? agent.findings[agent.findings.length - 1] : null;

  const statusText =
    agent.status === 'completed'
      ? 'Completed'
      : agent.status === 'revising'
      ? 'Revising'
      : agent.status === 'running'
      ? 'Active'
      : agent.status === 'error'
      ? 'Attention'
      : 'Standby';

  return (
    <motion.div
      layout
      initial={{ opacity: 0, y: 16 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.45, delay: index * 0.06 }}
    >
      <GlassPanel
        variant="light"
        className={`p-6 h-full flex flex-col justify-between space-y-5 transition-all duration-300 ${
          agent.status === 'running' || agent.status === 'revising'
            ? 'border-[#42D6C3]/60 shadow-[0_18px_45px_rgba(66,214,195,0.12)]'
            : ''
        }`}
      >
        <div className="space-y-4">
          <div className="flex items-start justify-between gap-3">
            <div className="flex items-center gap-3">
              <div className="w-10 h-10 rounded-[14px] bg-[#101C2C] text-[#42D6C3] flex items-center justify-center shrink-0">
                <Icon className="w-4.5 h-4.5" strokeWidth={1.75} />
              </div>
              <div>
                <h3 className="font-heading text-base font-bold text-[#101C2C] dark:text-white">
                  {agent.agent_name.replace('Agent', ' Agent')}
                </h3>
                <p className="text-xs text-[#84919C]">{agent.role}</p>
              </div>
            </div>

            <span
              className={`inline-flex items-center gap-1.5 px-2.5 py-1 rounded-[10px] text-[11px] font-semibold tracking-wide ${
                agent.status === 'completed'
                  ? 'bg-[#42D6C3]/15 text-[#101C2C]'
                  : agent.status === 'running' || agent.status === 'revising'
                  ? 'bg-[#101C2C] text-[#42D6C3]'
                  : 'bg-[#101C2C]/5 text-[#84919C]'
              }`}
            >
              {agent.status === 'completed' && (
                <CheckCircle2 className="w-3 h-3 text-[#42D6C3]" />
              )}
              {agent.status === 'running' && (
                <Loader2 className="w-3 h-3 animate-spin text-[#42D6C3]" />
              )}
              {agent.status === 'revising' && (
                <RefreshCw className="w-3 h-3 animate-spin text-[#42D6C3]" />
              )}
              {agent.status === 'error' && <AlertCircle className="w-3 h-3" />}
              {statusText}
            </span>
          </div>

          <p className="text-xs text-[#84919C] leading-relaxed">{agent.responsibility}</p>

          <div className="pt-1">
            <div className="text-[11px] uppercase tracking-[0.14em] text-[#84919C] font-semibold mb-1.5">
              Latest Finding
            </div>
            <div className="text-xs text-[#101C2C] dark:text-white/90 bg-white/80 dark:bg-[#0B1420]/80 border border-[#101C2C]/10 dark:border-white/10 rounded-[12px] px-3.5 py-2.5 min-h-[44px] flex items-center">
              {latestFinding || 'Awaiting dispatch from Coordinator...'}
            </div>
          </div>
        </div>

        {/* Teal Progress Indicator */}
        <div className="space-y-1.5 pt-2">
          <div className="flex justify-between text-[11px] font-medium">
            <span className="text-[#84919C]">Execution Progress</span>
            <span className="text-[#101C2C] font-semibold">{agent.progress}%</span>
          </div>
          <div className="w-full h-1.5 rounded-full bg-[#101C2C]/10 overflow-hidden">
            <motion.div
              className="h-full rounded-full bg-[#42D6C3]"
              initial={{ width: 0 }}
              animate={{ width: `${agent.progress}%` }}
              transition={{ duration: 0.4, ease: 'easeOut' }}
            />
          </div>
        </div>
      </GlassPanel>
    </motion.div>
  );
}
