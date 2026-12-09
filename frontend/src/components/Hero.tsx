import { motion, useScroll, useTransform } from 'framer-motion';
import { ArrowRight, ChevronDown } from 'lucide-react';
import { GlassPanel } from './GlassPanel';

interface HeroProps {
  onPlanClick: () => void;
  onExploreClick: () => void;
}

export function Hero({ onPlanClick, onExploreClick }: HeroProps) {
  const { scrollY } = useScroll();
  const bgY = useTransform(scrollY, [0, 700], [0, 90]);

  return (
    <section
      id="discover"
      className="relative min-h-screen flex items-center overflow-hidden bg-[#101C2C]"
    >
      {/* Full-screen Cinematic Coastal Photography with Subtle Scale & Parallax */}
      <motion.div
        style={{ y: bgY }}
        initial={{ scale: 1.05 }}
        animate={{ scale: 1.0 }}
        transition={{ duration: 1.8, ease: [0.22, 1, 0.36, 1] }}
        className="absolute inset-0 z-0"
      >
        <img
          src="https://images.unsplash.com/photo-1533105079780-92b9be482077?auto=format&fit=crop&w=2000&q=85"
          alt="Aerial coastal destination with turquoise water, mountains, and coastal architecture"
          className="w-full h-full object-cover object-center"
        />
        <div className="absolute inset-0 bg-gradient-to-b from-[#101C2C]/80 via-[#101C2C]/50 to-[#101C2C]/90" />
        <div className="absolute inset-0 bg-gradient-to-r from-[#101C2C]/85 via-[#101C2C]/40 to-transparent" />
      </motion.div>

      <div className="relative z-10 max-w-7xl mx-auto w-full px-4 sm:px-6 lg:px-8 pt-28 pb-20">
        <div className="max-w-3xl space-y-8">
          {/* Floating Glass Panel (blur-to-clear transition) */}
          <motion.div
            initial={{ opacity: 0, filter: 'blur(10px)', y: 12 }}
            animate={{ opacity: 1, filter: 'blur(0px)', y: 0 }}
            transition={{ duration: 0.7, delay: 0.15, ease: 'easeOut' }}
            className="inline-block"
          >
            <GlassPanel variant="dark" className="px-4 py-2 rounded-[14px] inline-flex items-center gap-2.5">
              <span className="w-2 h-2 rounded-full bg-[#42D6C3]" />
              <span className="text-xs sm:text-sm font-medium tracking-wide text-white/90">
                Powered by 5 collaborative AI agents
              </span>
            </GlassPanel>
          </motion.div>

          {/* Main Headline */}
          <motion.h1
            initial={{ opacity: 0, y: 24 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.8, delay: 0.25, ease: [0.22, 1, 0.36, 1] }}
            className="font-heading text-5xl sm:text-6xl md:text-7xl xl:text-[84px] font-bold text-white leading-[1.04] tracking-tight"
          >
            Your Journey.
            <br />
            <span className="text-[#42D6C3]">Perfectly Planned.</span>
          </motion.h1>

          {/* Supporting Text */}
          <motion.p
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.75, delay: 0.42, ease: [0.22, 1, 0.36, 1] }}
            className="text-base sm:text-lg text-white/80 max-w-xl leading-relaxed font-normal"
          >
            Five intelligent agents. One seamless journey. Discover destinations, optimize your
            budget and experience travel planned around you.
          </motion.p>

          {/* CTA Buttons */}
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.75, delay: 0.56, ease: [0.22, 1, 0.36, 1] }}
            className="flex flex-wrap items-center gap-4 pt-2"
          >
            <button
              onClick={onPlanClick}
              className="group inline-flex items-center gap-2.5 px-7 py-4 rounded-[16px] bg-[#42D6C3] text-[#101C2C] font-heading font-bold text-sm sm:text-base hover:shadow-[0_0_32px_rgba(66,214,195,0.45)] transition-all cursor-pointer"
            >
              Plan Your Journey
              <ArrowRight className="w-4.5 h-4.5 group-hover:translate-x-1 transition-transform" />
            </button>

            <button
              onClick={onExploreClick}
              className="px-7 py-4 rounded-[16px] glass-dark text-white font-heading font-semibold text-sm sm:text-base hover:border-[#42D6C3]/60 transition-all cursor-pointer"
            >
              Explore Destinations
            </button>
          </motion.div>
        </div>
      </div>

      {/* Subtle Scroll Indicator */}
      <motion.button
        onClick={onExploreClick}
        initial={{ opacity: 0 }}
        animate={{ opacity: 1 }}
        transition={{ delay: 1.0, duration: 0.8 }}
        aria-label="Scroll to destinations"
        className="absolute bottom-8 left-1/2 -translate-x-1/2 z-10 flex flex-col items-center gap-1.5 text-white/60 hover:text-[#42D6C3] transition-colors cursor-pointer"
      >
        <span className="text-[11px] uppercase tracking-[0.2em]">Scroll</span>
        <motion.div
          animate={{ y: [0, 5, 0] }}
          transition={{ repeat: Infinity, duration: 2, ease: 'easeInOut' }}
        >
          <ChevronDown className="w-4 h-4" />
        </motion.div>
      </motion.button>
    </section>
  );
}
