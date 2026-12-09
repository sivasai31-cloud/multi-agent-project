import { useState } from 'react';
import { motion } from 'framer-motion';
import { Compass, Wallet, Building2, CalendarDays, Layers, ArrowRight } from 'lucide-react';
import { Hero } from '../components/Hero';
import { DestinationCard, type EditorialDestination } from '../components/DestinationCard';
import { ExploreIndiaSection } from '../components/ExploreIndiaSection';
import { GlassPanel } from '../components/GlassPanel';
import { TripPlannerForm } from '../components/TripPlannerForm';

const DESTINATIONS: EditorialDestination[] = [
  {
    name: 'Bali',
    country: 'Indonesia',
    description:
      'Terraced emerald rice paddies, cliffside ocean temples, and tranquil wellness retreats in Ubud and Uluwatu.',
    bestSeason: 'April – October',
    image:
      'https://images.unsplash.com/photo-1537996194471-e657df975ab4?auto=format&fit=crop&w=1200&q=80',
    spanClass: 'md:col-span-7 min-h-[420px]',
  },
  {
    name: 'Switzerland',
    country: 'Europe',
    description:
      'Panoramic alpine rail routes, mirror-still glacial lakes, and storybook villages nestled beneath snow-dusted peaks.',
    bestSeason: 'June – September',
    image:
      'https://images.unsplash.com/photo-1530122037265-a5f1f91d3b99?auto=format&fit=crop&w=1000&q=80',
    spanClass: 'md:col-span-5 min-h-[420px]',
  },
  {
    name: 'Goa',
    country: 'India',
    description:
      'Sun-warmed Arabian Sea coves, Portuguese-era heritage quarters, and vibrant coastal culinary traditions.',
    bestSeason: 'November – February',
    image:
      'https://images.unsplash.com/photo-1512343879784-a960bf40e7f2?auto=format&fit=crop&w=1000&q=80',
    spanClass: 'md:col-span-4 min-h-[380px]',
  },
  {
    name: 'Japan',
    country: 'East Asia',
    description:
      'Quiet Kyoto cedar shrines, high-speed rail precision, and Michelin-caliber regional gastronomy.',
    bestSeason: 'March – May & Oct – Nov',
    image:
      'https://images.unsplash.com/photo-1493976040374-85c8e12f0c0e?auto=format&fit=crop&w=1200&q=80',
    spanClass: 'md:col-span-8 min-h-[380px]',
  },
  {
    name: 'Manali',
    country: 'Himachal, India',
    description:
      'High-altitude cedar forests, crisp Himalayan passes, and riverside boutique chalets in the Kullu Valley.',
    bestSeason: 'March – June & Oct – Dec',
    image:
      'https://images.unsplash.com/photo-1626621341517-bbf3d9990a23?auto=format&fit=crop&w=1000&q=80',
    spanClass: 'md:col-span-6 min-h-[380px]',
  },
  {
    name: 'Maldives',
    country: 'Indian Ocean',
    description:
      'Private coral atolls, overwater timber villas, and luminous turquoise lagoons designed for pure stillness.',
    bestSeason: 'November – April',
    image:
      'https://images.unsplash.com/photo-1514282401047-d79a71a590e8?auto=format&fit=crop&w=1200&q=80',
    spanClass: 'md:col-span-6 min-h-[380px]',
  },
];

const ARCHITECTURE_AGENTS = [
  {
    num: '01',
    name: 'Destination Agent',
    subtitle: 'Discovers your perfect destination.',
    detail: 'Resolves real weather, seasonal suitability, and curated cultural or outdoor attractions.',
    icon: Compass,
  },
  {
    num: '02',
    name: 'Budget Agent',
    subtitle: 'Optimizes your spending.',
    detail: 'Models transport, lodging, dining, and a 10% emergency reserve—preventing silent overruns.',
    icon: Wallet,
  },
  {
    num: '03',
    name: 'Hotel Agent',
    subtitle: 'Finds suitable accommodation.',
    detail: 'Compares boutique stays, resorts, and hotels by nightly rate, amenities, and proximity.',
    icon: Building2,
  },
  {
    num: '04',
    name: 'Itinerary Agent',
    subtitle: 'Organizes every day.',
    detail: 'Clusters sights geographically into balanced morning, afternoon, and evening schedules.',
    icon: CalendarDays,
  },
  {
    num: '05',
    name: 'Coordinator Agent',
    subtitle: 'Brings everything together.',
    detail: 'Reconciles specialist outputs, triggers cost revisions when needed, and finalizes your plan.',
    icon: Layers,
  },
];

export function LandingPage() {
  const [selectedDestination, setSelectedDestination] = useState('Munnar');
  const [selectedState, setSelectedState] = useState('Kerala');

  const scrollTo = (id: string) => {
    document.getElementById(id)?.scrollIntoView({ behavior: 'smooth' });
  };

  const handleSelectDestination = (name: string, stateName: string = '') => {
    setSelectedDestination(name);
    setSelectedState(stateName);
    scrollTo('planner');
  };

  return (
    <div className="bg-[#F5F7F6] dark:bg-[#0B1420] text-[#101C2C] dark:text-[#F5F7F6] transition-colors duration-200">
      {/* Cinematic Full-Screen Hero */}
      <Hero
        onPlanClick={() => scrollTo('planner')}
        onExploreClick={() => scrollTo('destinations')}
      />

      {/* Destination Discovery Section */}
      <section id="destinations" className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-24 sm:py-32 space-y-14">
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          whileInView={{ opacity: 1, y: 0 }}
          viewport={{ once: true, amount: 0.3 }}
          transition={{ duration: 0.65 }}
          className="flex flex-col md:flex-row md:items-end justify-between gap-6"
        >
          <div className="space-y-3 max-w-2xl">
            <div className="text-xs font-semibold uppercase tracking-[0.2em] text-[#84919C]">
              Curated Destinations
            </div>
            <h2 className="font-heading text-4xl sm:text-5xl font-bold text-[#101C2C] dark:text-white leading-[1.08]">
              Somewhere Worth Going.
            </h2>
            <p className="text-base sm:text-lg text-[#84919C]">
              Discover places that match your travel style.
            </p>
          </div>
          <button
            onClick={() => scrollTo('planner')}
            className="inline-flex items-center gap-2 text-sm font-semibold text-[#101C2C] dark:text-white hover:text-[#42D6C3] transition-colors cursor-pointer self-start md:self-auto"
          >
            Or enter any destination <ArrowRight className="w-4 h-4 text-[#42D6C3]" />
          </button>
        </motion.div>

        {/* Asymmetrical Editorial Grid */}
        <div className="grid grid-cols-1 md:grid-cols-12 gap-6">
          {DESTINATIONS.map((dest, idx) => (
            <DestinationCard
              key={dest.name}
              destination={dest}
              index={idx}
              onSelect={handleSelectDestination}
            />
          ))}
        </div>
      </section>

      {/* Explore Incredible India Section */}
      <ExploreIndiaSection
        onSelectDestination={(name, stateName) => handleSelectDestination(name, stateName)}
      />

      {/* How IntelliTrip Works */}
      <section id="how-it-works" className="bg-[#101C2C] text-white py-24 sm:py-32">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 space-y-16">
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            whileInView={{ opacity: 1, y: 0 }}
            viewport={{ once: true, amount: 0.3 }}
            transition={{ duration: 0.65 }}
            className="max-w-2xl space-y-3"
          >
            <div className="text-xs font-semibold uppercase tracking-[0.2em] text-[#42D6C3]">
              Multi-Agent Architecture
            </div>
            <h2 className="font-heading text-4xl sm:text-5xl font-bold leading-[1.08]">
              Travel Planning, Reimagined.
            </h2>
            <p className="text-base sm:text-lg text-[#84919C]">
              Five independent specialists exchange findings, validate costs, and refine your
              schedule through a central Coordinator.
            </p>
          </motion.div>

          {/* 5 Minimal Glass Cards with Connecting Line */}
          <div className="relative">
            <div className="hidden lg:block absolute top-14 left-8 right-8 h-px bg-white/15 z-0" />
            <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-5 gap-5 relative z-10">
              {ARCHITECTURE_AGENTS.map((agent, idx) => {
                const Icon = agent.icon;
                return (
                  <motion.div
                    key={agent.num}
                    initial={{ opacity: 0, y: 22 }}
                    whileInView={{ opacity: 1, y: 0 }}
                    viewport={{ once: true, amount: 0.2 }}
                    transition={{ duration: 0.55, delay: idx * 0.08 }}
                    whileHover={{ y: -4 }}
                  >
                    <GlassPanel
                      variant="dark"
                      className="p-6 h-full flex flex-col justify-between space-y-5 hover:border-[#42D6C3]/50 transition-colors"
                    >
                      <div className="space-y-4">
                        <div className="flex items-center justify-between">
                          <div className="w-10 h-10 rounded-[12px] bg-white/10 border border-white/15 flex items-center justify-center text-[#42D6C3]">
                            <Icon className="w-4.5 h-4.5" strokeWidth={1.7} />
                          </div>
                          <span className="font-heading text-xs font-bold tracking-widest text-[#42D6C3]">
                            {agent.num}
                          </span>
                        </div>
                        <div>
                          <h3 className="font-heading text-lg font-bold text-white">
                            {agent.name}
                          </h3>
                          <p className="text-xs font-medium text-[#42D6C3] mt-1">
                            {agent.subtitle}
                          </p>
                        </div>
                      </div>
                      <p className="text-xs text-[#84919C] leading-relaxed">{agent.detail}</p>
                    </GlassPanel>
                  </motion.div>
                );
              })}
            </div>
          </div>

          {/* Animated Collaboration Flow Strip */}
          <GlassPanel variant="dark" className="p-6 sm:p-8">
            <div className="flex flex-col lg:flex-row lg:items-center justify-between gap-6">
              <div className="space-y-1">
                <div className="text-xs uppercase tracking-[0.18em] text-[#42D6C3] font-semibold">
                  Closed-Loop Reconciliation
                </div>
                <p className="text-sm text-white/80 max-w-2xl">
                  Hotel costs feed directly into the Budget Agent. If total expenses exceed your
                  target, the Coordinator requests cheaper stays and free/low-cost activities before
                  approving the final itinerary.
                </p>
              </div>
              <div className="flex items-center gap-3 text-xs font-medium text-white/75 shrink-0">
                <span className="px-3 py-1.5 rounded-[10px] border border-white/15">Dispatch</span>
                <span className="w-4 h-px bg-[#42D6C3]" />
                <span className="px-3 py-1.5 rounded-[10px] border border-white/15">Parallel Research</span>
                <span className="w-4 h-px bg-[#42D6C3]" />
                <span className="px-3 py-1.5 rounded-[10px] border border-[#42D6C3] text-[#42D6C3]">
                  Validate &amp; Revise
                </span>
              </div>
            </div>
          </GlassPanel>
        </div>
      </section>

      {/* Interactive Trip Planner Section */}
      <section id="planner" className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-24 sm:py-32 space-y-12">
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          whileInView={{ opacity: 1, y: 0 }}
          viewport={{ once: true, amount: 0.3 }}
          transition={{ duration: 0.65 }}
          className="max-w-2xl space-y-3"
        >
          <div className="text-xs font-semibold uppercase tracking-[0.2em] text-[#84919C]">
            Personalized Planning
          </div>
          <h2 className="font-heading text-4xl sm:text-5xl font-bold text-[#101C2C] dark:text-white leading-[1.08]">
            Let&apos;s Design Your Next Journey.
          </h2>
          <p className="text-base sm:text-lg text-[#84919C]">
            Configure your route, dates, budget, and preferences. Watch your live brief update as
            you plan.
          </p>
        </motion.div>

        <TripPlannerForm
          initialDestination={selectedDestination}
          initialState={selectedState}
        />
      </section>
    </div>
  );
}
