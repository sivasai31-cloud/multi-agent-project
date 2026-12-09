import { useEffect, useRef, useState } from 'react';
import { motion } from 'framer-motion';
import L from 'leaflet';
import { Search, MapPin, ArrowRight, Compass } from 'lucide-react';
import {
  fetchIndiaDestinations,
  fetchIndiaStatesAndCategories,
} from '../services/api';
import { formatCurrency } from '../utils/formatCurrency';
import type { IndiaDestinationItem } from '../types/travel';

interface ExploreIndiaSectionProps {
  onSelectDestination: (destinationName: string, stateName: string) => void;
}

export function ExploreIndiaSection({ onSelectDestination }: ExploreIndiaSectionProps) {
  const [states, setStates] = useState<string[]>([]);
  const [categories, setCategories] = useState<string[]>([]);
  const [destinations, setDestinations] = useState<IndiaDestinationItem[]>([]);

  const [selectedState, setSelectedState] = useState('All');
  const [selectedCategory, setSelectedCategory] = useState('All');
  const [selectedTag, setSelectedTag] = useState<'popular' | 'hidden_gem' | 'weekend' | 'all'>('popular');
  const [searchQuery, setSearchQuery] = useState('');
  const [showMap, setShowMap] = useState(true);

  const mapContainerRef = useRef<HTMLDivElement | null>(null);
  const mapInstanceRef = useRef<L.Map | null>(null);

  useEffect(() => {
    fetchIndiaStatesAndCategories()
      .then((data) => {
        setStates(data.states);
        setCategories(data.categories);
      })
      .catch(() => {});
  }, []);

  useEffect(() => {
    const timer = setTimeout(() => {
      fetchIndiaDestinations({
        state: selectedState,
        category: selectedCategory,
        search: searchQuery,
        tag: selectedTag,
      })
        .then(setDestinations)
        .catch(() => {});
    }, 150);
    return () => clearTimeout(timer);
  }, [selectedState, selectedCategory, searchQuery, selectedTag]);

  useEffect(() => {
    if (!showMap || !mapContainerRef.current) return;

    if (mapInstanceRef.current) {
      mapInstanceRef.current.remove();
      mapInstanceRef.current = null;
    }

    const map = L.map(mapContainerRef.current).setView([22.5, 79.0], 5);
    mapInstanceRef.current = map;

    L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
      attribution: '&copy; OpenStreetMap contributors',
      maxZoom: 18,
    }).addTo(map);

    const bounds: [number, number][] = [];
    destinations.slice(0, 60).forEach((d) => {
      const marker = L.circleMarker([d.latitude, d.longitude], {
        radius: 6.5,
        color: '#101C2C',
        fillColor: '#42D6C3',
        fillOpacity: 0.92,
        weight: 1.8,
      }).addTo(map);

      marker.bindPopup(
        `<div style="min-width:170px">
          <strong>${d.name}</strong><br/>
          <span style="color:#84919C;font-size:12px">${d.state}</span><br/>
          <span style="font-size:12px">Best: ${d.best_season}</span>
        </div>`
      );
      marker.on('click', () => {
        setSelectedState(d.state);
      });
      bounds.push([d.latitude, d.longitude]);
    });

    if (bounds.length > 1 && selectedState !== 'All') {
      map.fitBounds(bounds, { padding: [36, 36], maxZoom: 9 });
    }

    return () => {
      map.remove();
      mapInstanceRef.current = null;
    };
  }, [destinations, showMap, selectedState]);

  const displayed = destinations.slice(0, 9);

  return (
    <section
      id="incredible-india"
      className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-24 sm:py-28 space-y-10 border-t border-[#101C2C]/10"
    >
      {/* Header */}
      <motion.div
        initial={{ opacity: 0, y: 18 }}
        whileInView={{ opacity: 1, y: 0 }}
        viewport={{ once: true, amount: 0.3 }}
        transition={{ duration: 0.6 }}
        className="flex flex-col lg:flex-row lg:items-end justify-between gap-6"
      >
        <div className="space-y-3 max-w-2xl">
          <div className="text-xs font-semibold uppercase tracking-[0.2em] text-[#84919C]">
            100+ Curated Indian Destinations
          </div>
          <h2 className="font-heading text-4xl sm:text-5xl font-bold text-[#101C2C] dark:text-white leading-[1.08]">
            Explore Incredible India.
          </h2>
          <p className="text-base sm:text-lg text-[#84919C]">
            Discover coastal sanctuaries, Himalayan passes, heritage forts, and regional culinary
            capitals across every state.
          </p>
        </div>

        {/* Discovery Mode Tabs */}
        <div className="flex flex-wrap gap-2">
          {[
            { id: 'popular', label: 'Popular' },
            { id: 'hidden_gem', label: 'Hidden Gems' },
            { id: 'weekend', label: 'Weekend Getaways' },
            { id: 'all', label: 'All States' },
          ].map((tab) => (
            <button
              key={tab.id}
              onClick={() =>
                setSelectedTag(tab.id as 'popular' | 'hidden_gem' | 'weekend' | 'all')
              }
              className={`px-4 py-2 rounded-[12px] text-xs font-semibold transition-all cursor-pointer ${
                selectedTag === tab.id
                  ? 'bg-[#101C2C] text-[#42D6C3]'
                  : 'bg-white border border-[#101C2C]/10 text-[#101C2C] hover:border-[#42D6C3]'
              }`}
            >
              {tab.label}
            </button>
          ))}
        </div>
      </motion.div>

      {/* Search, State Selector & Map Toggle */}
      <div className="grid md:grid-cols-12 gap-4 items-center bg-white dark:bg-[#101C2C] rounded-[20px] border border-[#101C2C]/10 dark:border-white/10 p-4 shadow-sm">
        <div className="md:col-span-5 relative">
          <Search className="w-4 h-4 text-[#84919C] absolute left-3.5 top-1/2 -translate-y-1/2" />
          <input
            type="text"
            value={searchQuery}
            onChange={(e) => {
              setSearchQuery(e.target.value);
              if (e.target.value && selectedTag !== 'all') setSelectedTag('all');
            }}
            placeholder="Search by city, state, or attraction (e.g., Hampi, Ladakh, Fort)..."
            className="w-full pl-10 pr-4 py-2.5 rounded-[12px] bg-[#F5F7F6] dark:bg-[#0B1420] border border-[#101C2C]/10 dark:border-white/10 text-sm text-[#101C2C] dark:text-white outline-none focus:border-[#42D6C3]"
          />
        </div>

        <div className="md:col-span-4">
          <select
            value={selectedState}
            onChange={(e) => {
              setSelectedState(e.target.value);
              if (e.target.value !== 'All') setSelectedTag('all');
            }}
            className="w-full px-4 py-2.5 rounded-[12px] bg-[#F5F7F6] dark:bg-[#0B1420] border border-[#101C2C]/10 dark:border-white/10 text-sm text-[#101C2C] dark:text-white outline-none focus:border-[#42D6C3]"
          >
            <option value="All">All Indian States &amp; Regions</option>
            {states.map((st) => (
              <option key={st} value={st}>
                {st}
              </option>
            ))}
          </select>
        </div>

        <div className="md:col-span-3 flex items-center justify-between md:justify-end gap-3">
          <span className="text-xs text-[#84919C]">
            {destinations.length} match{destinations.length === 1 ? '' : 'es'}
          </span>
          <button
            type="button"
            onClick={() => setShowMap((m) => !m)}
            className="px-3.5 py-2 rounded-[12px] border border-[#101C2C]/15 dark:border-white/15 text-xs font-semibold text-[#101C2C] dark:text-white hover:border-[#42D6C3] inline-flex items-center gap-1.5 cursor-pointer"
          >
            <Compass className="w-3.5 h-3.5 text-[#42D6C3]" />
            {showMap ? 'Hide Map' : 'Show India Map'}
          </button>
        </div>
      </div>

      {/* Category Filter Chips */}
      <div className="flex flex-wrap gap-2">
        <button
          onClick={() => setSelectedCategory('All')}
          className={`px-3.5 py-1.5 rounded-[12px] text-xs font-medium border transition-all cursor-pointer ${
            selectedCategory === 'All'
              ? 'bg-[#101C2C] border-[#101C2C] text-[#42D6C3]'
              : 'bg-white border-[#101C2C]/10 text-[#101C2C]/80 hover:border-[#42D6C3]'
          }`}
        >
          All Categories
        </button>
        {categories.map((cat) => (
          <button
            key={cat}
            onClick={() => {
              setSelectedCategory(cat);
              setSelectedTag('all');
            }}
            className={`px-3.5 py-1.5 rounded-[12px] text-xs font-medium border transition-all cursor-pointer ${
              selectedCategory === cat
                ? 'bg-[#101C2C] border-[#101C2C] text-[#42D6C3]'
                : 'bg-white border-[#101C2C]/10 text-[#101C2C]/80 hover:border-[#42D6C3]'
            }`}
          >
            {cat}
          </button>
        ))}
      </div>

      {/* Interactive India Map */}
      {showMap && (
        <div className="rounded-[22px] overflow-hidden border border-[#101C2C]/10 shadow-sm bg-white p-2">
          <div ref={mapContainerRef} className="w-full h-[340px] rounded-[16px]" />
        </div>
      )}

      {/* Destination Cards Grid */}
      {displayed.length === 0 ? (
        <div className="rounded-[20px] bg-white border border-[#101C2C]/10 p-10 text-center text-sm text-[#84919C]">
          No curated destinations matched that filter — you can still enter any Indian city or
          town directly in the Trip Planner below.
        </div>
      ) : (
        <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-6">
          {displayed.map((dest) => (
            <article
              key={`${dest.state}-${dest.name}`}
              onClick={() => onSelectDestination(dest.name, dest.state)}
              className="group rounded-[20px] overflow-hidden bg-white dark:bg-[#101C2C] border border-[#101C2C]/10 dark:border-white/10 shadow-sm hover:shadow-[0_20px_45px_rgba(16,28,44,0.10)] transition-all duration-300 hover:-translate-y-1 cursor-pointer flex flex-col"
            >
              <div className="relative h-52 overflow-hidden bg-[#101C2C]">
                <img
                  src={dest.image}
                  alt={`${dest.name}, ${dest.state}`}
                  loading="lazy"
                  className="w-full h-full object-cover group-hover:scale-105 transition-transform duration-700"
                />
                <div className="absolute inset-0 bg-gradient-to-t from-[#101C2C]/80 via-transparent to-transparent" />
                <span className="absolute top-3.5 left-3.5 px-3 py-1 rounded-[10px] glass-dark text-[11px] font-medium text-white">
                  {dest.best_season}
                </span>
                <div className="absolute bottom-3.5 left-4 right-4 flex items-end justify-between text-white">
                  <div>
                    <div className="text-[11px] uppercase tracking-[0.16em] text-[#42D6C3] font-semibold">
                      {dest.state}
                    </div>
                    <h3 className="font-heading text-xl font-bold">{dest.name}</h3>
                  </div>
                </div>
              </div>

              <div className="p-5 flex-1 flex flex-col justify-between space-y-4">
                <p className="text-xs text-[#84919C] leading-relaxed line-clamp-2">
                  {dest.description}
                </p>

                <div className="pt-3 border-t border-[#101C2C]/10 flex items-center justify-between text-xs">
                  <span className="text-[#84919C] flex items-center gap-1">
                    <MapPin className="w-3.5 h-3.5 text-[#42D6C3]" />
                    Est. {formatCurrency(dest.estimated_daily_inr, 'INR')}/day
                  </span>
                  <span className="inline-flex items-center gap-1 font-heading font-semibold text-[#101C2C] dark:text-white group-hover:text-[#42D6C3] transition-colors">
                    Explore <ArrowRight className="w-3.5 h-3.5" />
                  </span>
                </div>
              </div>
            </article>
          ))}
        </div>
      )}
    </section>
  );
}
