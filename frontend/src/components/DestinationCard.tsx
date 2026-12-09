import { motion } from 'framer-motion';
import { ArrowRight } from 'lucide-react';

export interface EditorialDestination {
  name: string;
  country: string;
  description: string;
  bestSeason: string;
  image: string;
  spanClass?: string;
}

interface DestinationCardProps {
  destination: EditorialDestination;
  index: number;
  onSelect: (name: string) => void;
}

export function DestinationCard({ destination, index, onSelect }: DestinationCardProps) {
  return (
    <motion.article
      initial={{ opacity: 0, y: 28 }}
      whileInView={{ opacity: 1, y: 0 }}
      viewport={{ once: true, amount: 0.2 }}
      transition={{ duration: 0.6, delay: index * 0.08, ease: [0.22, 1, 0.36, 1] }}
      whileHover={{ y: -5 }}
      onClick={() => onSelect(destination.name)}
      className={`group relative rounded-[22px] overflow-hidden bg-[#101C2C] border border-[#101C2C]/10 shadow-[0_18px_40px_rgba(16,28,44,0.10)] cursor-pointer ${
        destination.spanClass || 'min-h-[380px]'
      }`}
    >
      <img
        src={destination.image}
        alt={`${destination.name}, ${destination.country}`}
        loading="lazy"
        className="absolute inset-0 w-full h-full object-cover transition-transform duration-700 ease-out group-hover:scale-105"
      />

      {/* Editorial Navy Gradient */}
      <div className="absolute inset-0 bg-gradient-to-t from-[#101C2C]/92 via-[#101C2C]/35 to-transparent transition-opacity duration-300" />

      {/* Best Season Subtle Glass Badge */}
      <div className="absolute top-5 left-5 right-5 flex items-center justify-between">
        <span className="px-3.5 py-1.5 rounded-[14px] glass-dark text-[11px] font-medium tracking-wide text-white/90">
          Best: {destination.bestSeason}
        </span>
      </div>

      {/* Bottom Content */}
      <div className="absolute bottom-0 left-0 right-0 p-6 sm:p-7 space-y-2.5">
        <div className="text-xs uppercase tracking-[0.18em] text-[#42D6C3] font-semibold">
          {destination.country}
        </div>
        <h3 className="font-heading text-2xl sm:text-3xl font-bold text-white">
          {destination.name}
        </h3>
        <p className="text-sm text-white/75 leading-relaxed line-clamp-2 max-w-md">
          {destination.description}
        </p>

        <div className="pt-2 inline-flex items-center gap-2 text-sm font-semibold text-[#42D6C3] group-hover:gap-3 transition-all">
          <span>Explore destination</span>
          <ArrowRight className="w-4 h-4" />
        </div>
      </div>
    </motion.article>
  );
}
