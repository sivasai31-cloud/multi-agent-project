import { useEffect, useState } from 'react';
import { useParams, useNavigate, Link } from 'react-router-dom';
import { motion } from 'framer-motion';
import { ArrowRight, Loader2, MessageSquare, AlertCircle } from 'lucide-react';
import { getTripPlan } from '../services/api';
import { AgentCard } from '../components/AgentCard';
import { GlassPanel } from '../components/GlassPanel';
import type { AgentExecutionState, AgentMessage } from '../types/travel';

const AGENT_ORDER = [
  'DestinationAgent',
  'BudgetAgent',
  'HotelAgent',
  'ItineraryAgent',
  'CoordinatorAgent',
];

export function AgentDashboardPage() {
  const { tripId } = useParams<{ tripId: string }>();
  const navigate = useNavigate();

  const [agentStates, setAgentStates] = useState<Record<string, AgentExecutionState>>({});
  const [messages, setMessages] = useState<AgentMessage[]>([]);
  const [status, setStatus] = useState<string>('running');
  const [revisionCount, setRevisionCount] = useState<number>(0);
  const [destination, setDestination] = useState<string>('');
  const [error, setError] = useState<string>('');

  useEffect(() => {
    if (!tripId) return;
    let active = true;

    getTripPlan(tripId)
      .then((data) => {
        if (!active) return;
        setStatus(data.status || 'running');
        setAgentStates(data.agent_states || {});
        setMessages(data.agent_messages || []);
        setRevisionCount(data.revision_count || 0);
        setDestination(data.request?.destination || data.destination_plan?.destination_name || '');
      })
      .catch((err) => {
        if (active) setError(err.message);
      });

    const es = new EventSource(`/api/trips/${tripId}/stream`);
    es.addEventListener('agent_update', (evt) => {
      if (!active) return;
      const payload = JSON.parse((evt as MessageEvent).data);
      if (payload.agent_states) setAgentStates(payload.agent_states);
      if (payload.revision_count !== undefined) setRevisionCount(payload.revision_count);
      if (payload.latest_messages) {
        setMessages((prev) => {
          const seen = new Set(prev.map((m) => `${m.timestamp}-${m.sender}-${m.content}`));
          const merged = [...prev];
          for (const m of payload.latest_messages as AgentMessage[]) {
            const key = `${m.timestamp}-${m.sender}-${m.content}`;
            if (!seen.has(key)) {
              seen.add(key);
              merged.push(m);
            }
          }
          return merged;
        });
      }
    });

    es.addEventListener('completed', () => {
      if (!active) return;
      setStatus('completed');
      es.close();
      getTripPlan(tripId).then((data) => {
        if (!active) return;
        setAgentStates(data.agent_states || {});
        setMessages(data.agent_messages || []);
        setRevisionCount(data.revision_count || 0);
      });
    });

    es.addEventListener('error', () => {
      es.close();
    });

    return () => {
      active = false;
      es.close();
    };
  }, [tripId]);

  const isCompleted = status === 'completed';

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 pt-28 pb-20 space-y-10">
      <motion.div
        initial={{ opacity: 0, y: 16 }}
        animate={{ opacity: 1, y: 0 }}
        className="flex flex-col md:flex-row md:items-end justify-between gap-6"
      >
        <div className="space-y-2">
          <div className="text-xs font-semibold uppercase tracking-[0.2em] text-[#84919C]">
            Live Multi-Agent Execution
          </div>
          <h1 className="font-heading text-3xl sm:text-5xl font-bold text-[#101C2C] dark:text-white">
            A Team Working Behind Your Journey.
          </h1>
          <p className="text-sm text-[#84919C]">
            {destination ? `Destination: ${destination} · ` : ''}
            Trip ID <span className="font-semibold text-[#101C2C]">{tripId}</span> · Revision
            cycles: <span className="font-semibold text-[#101C2C]">{revisionCount}</span>
          </p>
        </div>

        <div>
          {isCompleted ? (
            <button
              onClick={() => navigate(`/results/${tripId}`)}
              className="group inline-flex items-center gap-2.5 px-6 py-3.5 rounded-[16px] bg-[#101C2C] text-white text-sm font-heading font-semibold hover:shadow-[0_0_28px_rgba(66,214,195,0.28)] border border-[#42D6C3]/40 transition-all cursor-pointer"
            >
              View Complete Travel Plan
              <ArrowRight className="w-4 h-4 text-[#42D6C3] group-hover:translate-x-0.5 transition-transform" />
            </button>
          ) : (
            <GlassPanel variant="light" className="px-5 py-3 rounded-[14px] inline-flex items-center gap-2.5 text-sm font-medium text-[#101C2C]">
              <Loader2 className="w-4 h-4 animate-spin text-[#42D6C3]" />
              Agents collaborating in real time...
            </GlassPanel>
          )}
        </div>
      </motion.div>

      {error && (
        <div className="flex items-center gap-2.5 p-4 rounded-[16px] bg-[#101C2C] text-white text-sm">
          <AlertCircle className="w-4 h-4 text-[#42D6C3]" />
          <span>{error}</span>
          <Link to="/plan" className="underline text-[#42D6C3] ml-2">
            Start a new trip
          </Link>
        </div>
      )}

      {/* Five Agent Glass Cards */}
      <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-6">
        {AGENT_ORDER.map((key, idx) => {
          const agent = agentStates[key];
          if (!agent) return null;
          return <AgentCard key={key} agent={agent} index={idx} />;
        })}
      </div>

      {/* Inter-Agent Collaboration Log */}
      <div className="rounded-[24px] bg-white dark:bg-[#101C2C] border border-[#101C2C]/10 dark:border-white/10 p-6 sm:p-8 shadow-[0_20px_50px_rgba(16,28,44,0.05)] space-y-5">
        <div className="flex items-center justify-between border-b border-[#101C2C]/10 dark:border-white/10 pb-4">
          <h2 className="font-heading text-lg font-bold text-[#101C2C] dark:text-white flex items-center gap-2.5">
            <MessageSquare className="w-4.5 h-4.5 text-[#42D6C3]" />
            Inter-Agent Collaboration Log
          </h2>
          <span className="text-xs text-[#84919C]">{messages.length} message(s)</span>
        </div>

        <div className="space-y-3 max-h-80 overflow-y-auto pr-1">
          {messages.length === 0 ? (
            <p className="text-sm text-[#84919C]">Awaiting initial dispatch from Coordinator...</p>
          ) : (
            messages.map((m, i) => (
              <div
                key={i}
                className="flex flex-col sm:flex-row sm:items-center justify-between gap-2 p-4 rounded-[14px] bg-[#F5F7F6] dark:bg-[#0B1420] border border-[#101C2C]/10 dark:border-white/10 text-xs"
              >
                <div className="space-y-1">
                  <div className="flex items-center gap-2 flex-wrap">
                    <span className="font-heading font-bold text-[#101C2C] dark:text-white">{m.sender}</span>
                    <span className="text-[#84919C]">→</span>
                    <span className="font-semibold text-[#101C2C]/80 dark:text-white/80">{m.recipient}</span>
                    <span className="px-2 py-0.5 rounded-[8px] bg-[#101C2C] text-[#42D6C3] text-[10px] font-semibold uppercase tracking-wider">
                      {m.message_type.replace('_', ' ')}
                    </span>
                  </div>
                  <p className="text-[#101C2C]/80 dark:text-white/80 leading-relaxed">{m.content}</p>
                </div>
                <span className="text-[11px] text-[#84919C] shrink-0">
                  {new Date(m.timestamp).toLocaleTimeString()}
                </span>
              </div>
            ))
          )}
        </div>
      </div>
    </div>
  );
}
