import { useEffect, useRef } from 'react';
import L from 'leaflet';
import type { AttractionItem, HotelOption } from '../types/travel';

interface DestinationMapProps {
  destinationName: string;
  centerLat?: number | null;
  centerLon?: number | null;
  attractions: AttractionItem[];
  hotels: HotelOption[];
  selectedHotelName?: string;
}

export function DestinationMap({
  destinationName,
  centerLat,
  centerLon,
  attractions,
  hotels,
  selectedHotelName,
}: DestinationMapProps) {
  const containerRef = useRef<HTMLDivElement | null>(null);
  const mapRef = useRef<L.Map | null>(null);

  useEffect(() => {
    if (!containerRef.current) return;

    const validLat = centerLat ?? attractions.find((a) => a.latitude)?.latitude ?? 48.8566;
    const validLon = centerLon ?? attractions.find((a) => a.longitude)?.longitude ?? 2.3522;

    if (mapRef.current) {
      mapRef.current.remove();
      mapRef.current = null;
    }

    const map = L.map(containerRef.current).setView([validLat, validLon], 13);
    mapRef.current = map;

    L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
      attribution: '&copy; OpenStreetMap contributors',
      maxZoom: 19,
    }).addTo(map);

    const bounds: [number, number][] = [];

    // Destination center marker
    L.circleMarker([validLat, validLon], {
      radius: 8,
      color: '#101C2C',
      fillColor: '#42D6C3',
      fillOpacity: 0.95,
      weight: 2,
    })
      .addTo(map)
      .bindPopup(`<strong>${destinationName}</strong><br/>Destination Center`);
    bounds.push([validLat, validLon]);

    // Attraction markers
    attractions.forEach((attr) => {
      if (attr.latitude != null && attr.longitude != null) {
        L.circleMarker([attr.latitude, attr.longitude], {
          radius: 7,
          color: '#ffffff',
          fillColor: '#101C2C',
          fillOpacity: 0.95,
          weight: 2,
        })
          .addTo(map)
          .bindPopup(
            `<div style="min-width:160px">
              <strong>${attr.name}</strong><br/>
              <span style="color:#84919C;font-size:12px">${attr.category}</span><br/>
              <span style="font-size:12px">Est. ${attr.estimated_duration_hours}h</span>
            </div>`
          );
        bounds.push([attr.latitude, attr.longitude]);
      }
    });

    // Hotel markers
    hotels.forEach((hotel) => {
      if (hotel.latitude != null && hotel.longitude != null) {
        const isSelected = hotel.name === selectedHotelName;
        L.circleMarker([hotel.latitude, hotel.longitude], {
          radius: isSelected ? 10 : 7,
          color: '#101C2C',
          fillColor: isSelected ? '#42D6C3' : '#84919C',
          fillOpacity: 0.95,
          weight: 2,
        })
          .addTo(map)
          .bindPopup(
            `<div style="min-width:160px">
              <strong>${hotel.name}</strong> ${isSelected ? '(Selected)' : ''}<br/>
              <span style="color:#84919C;font-size:12px">${hotel.accommodation_type}</span><br/>
              <span style="font-size:12px">Est. ${hotel.price_per_night.toFixed(0)}/night</span>
            </div>`
          );
        bounds.push([hotel.latitude, hotel.longitude]);
      }
    });

    if (bounds.length > 1) {
      map.fitBounds(bounds, { padding: [36, 36], maxZoom: 14 });
    }

    return () => {
      map.remove();
      mapRef.current = null;
    };
  }, [destinationName, centerLat, centerLon, attractions, hotels, selectedHotelName]);

  return (
    <div className="space-y-2.5">
      <div
        ref={containerRef}
        className="w-full h-[380px] rounded-[20px] overflow-hidden border border-[#101C2C]/10 shadow-sm"
      />
      <div className="flex flex-wrap items-center gap-5 text-xs text-[#84919C] px-1">
        <span className="flex items-center gap-1.5">
          <span className="w-3 h-3 rounded-full bg-[#101C2C] inline-block" /> Attractions
        </span>
        <span className="flex items-center gap-1.5">
          <span className="w-3 h-3 rounded-full bg-[#42D6C3] inline-block" /> Selected Stay
        </span>
        <span className="flex items-center gap-1.5">
          <span className="w-3 h-3 rounded-full bg-[#84919C] inline-block" /> Alternative Stays
        </span>
      </div>
    </div>
  );
}
