import { Link } from 'react-router-dom';
import { Compass } from 'lucide-react';

export function Footer() {
  const lastTripId = localStorage.getItem('voyageai-last-trip');

  return (
    <footer className="bg-[#101C2C] text-white border-t border-white/10">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-16">
        <div className="grid grid-cols-1 md:grid-cols-12 gap-10 pb-12 border-b border-white/10">
          <div className="md:col-span-5 space-y-4">
            <Link to="/" className="inline-flex items-center gap-3">
              <div className="w-9 h-9 rounded-[12px] bg-white/10 border border-white/15 flex items-center justify-center text-[#42D6C3]">
                <Compass className="w-4.5 h-4.5" strokeWidth={1.8} />
              </div>
              <span className="font-heading text-lg font-bold tracking-tight">
                IntelliTrip <span className="text-[#42D6C3]">AI</span>
              </span>
            </Link>
            <p className="text-sm text-[#84919C] max-w-sm leading-relaxed">
              An intelligent multi-agent travel-planning platform where five specialized AI agents
              collaborate to craft curated, budget-verified journeys.
            </p>
          </div>

          <div className="md:col-span-2 space-y-3">
            <h4 className="text-xs font-semibold uppercase tracking-widest text-white/50">
              Explore
            </h4>
            <ul className="space-y-2.5 text-sm text-[#84919C]">
              <li>
                <a href="/#discover" className="hover:text-[#42D6C3] transition-colors">
                  Discover
                </a>
              </li>
              <li>
                <a href="/#destinations" className="hover:text-[#42D6C3] transition-colors">
                  Destinations
                </a>
              </li>
              <li>
                <a href="/#planner" className="hover:text-[#42D6C3] transition-colors">
                  Trip Planner
                </a>
              </li>
              <li>
                <Link
                  to={lastTripId ? `/manage/${lastTripId}` : '/manage/saved'}
                  className="hover:text-[#42D6C3] transition-colors"
                >
                  My Trips
                </Link>
              </li>
            </ul>
          </div>

          <div className="md:col-span-3 space-y-3">
            <h4 className="text-xs font-semibold uppercase tracking-widest text-white/50">
              Architecture
            </h4>
            <ul className="space-y-2.5 text-sm text-[#84919C]">
              <li>
                <a href="/#how-it-works" className="hover:text-[#42D6C3] transition-colors">
                  Multi-Agent Workflow
                </a>
              </li>
              <li>
                <span className="text-[#84919C]">Budget-Guard Verification</span>
              </li>
              <li>
                <span className="text-[#84919C]">Geographic Clustering</span>
              </li>
              <li>
                <span className="text-[#84919C]">PDF Itinerary Export</span>
              </li>
            </ul>
          </div>

          <div className="md:col-span-2 space-y-3">
            <h4 className="text-xs font-semibold uppercase tracking-widest text-white/50">
              Contact
            </h4>
            <ul className="space-y-2.5 text-sm text-[#84919C]">
              <li>
                <a
                  href="mailto:concierge@intellitrip.ai"
                  className="hover:text-[#42D6C3] transition-colors"
                >
                  concierge@intellitrip.ai
                </a>
              </li>
              <li>
                <a
                  href="https://github.com"
                  target="_blank"
                  rel="noreferrer"
                  className="hover:text-[#42D6C3] transition-colors"
                >
                  GitHub
                </a>
              </li>
              <li>
                <a
                  href="https://x.com"
                  target="_blank"
                  rel="noreferrer"
                  className="hover:text-[#42D6C3] transition-colors"
                >
                  X / Twitter
                </a>
              </li>
            </ul>
          </div>
        </div>

        <div className="pt-8 flex flex-col sm:flex-row items-center justify-between gap-4 text-xs text-[#84919C]">
          <span>&copy; {new Date().getFullYear()} IntelliTrip AI. All rights reserved.</span>
          <span className="text-white/60">
            Midnight Navy &amp; Electric Teal Editorial System
          </span>
        </div>
      </div>
    </footer>
  );
}
