'use client';

import { useQuery } from '@tanstack/react-query';
import { chronologyAPI } from '@/lib/api';
import type { ChronologyEvent } from '@/lib/types';
import { yearsBetween } from '@/lib/utils';
import { ChevronRight, Filter, Search } from 'lucide-react';
import { useState, useMemo } from 'react';
import dynamic from 'next/dynamic';
import EventCard from '@/components/EventCard';

const D3Timeline = dynamic(() => import('@/components/D3Timeline'), {
  ssr: false,
  loading: () => <div className="h-[600px] bg-slate-100 animate-pulse rounded-lg"></div>
});

const PAGE_SIZE = 100;

export default function TimelinePage() {
  const [searchQuery, setSearchQuery] = useState('');
  const [displayLimit, setDisplayLimit] = useState(PAGE_SIZE);
  const [selectedEra, setSelectedEra] = useState<string>('');
  const [selectedType, setSelectedType] = useState<string>('');
  const [showVisualization, setShowVisualization] = useState(true);

  const { data: events, isLoading, error } = useQuery({
    queryKey: ['timeline-events'],
    queryFn: async () => {
      const response = await chronologyAPI.getEvents();
      return response.data as ChronologyEvent[];
    },
  });

  // Filter and sort events
  const filteredEvents = useMemo(() => {
    if (!events) return [];
    
    let filtered = events;

    if (searchQuery) {
      const query = searchQuery.toLowerCase();
      filtered = filtered.filter(e => 
        e.name.toLowerCase().includes(query) ||
        e.description?.toLowerCase().includes(query) ||
        e.key_actors?.some(actor => actor.toLowerCase().includes(query))
      );
    }

    if (selectedEra) {
      filtered = filtered.filter(e => e.era === selectedEra);
    }

    if (selectedType) {
      filtered = filtered.filter(e => e.event_type === selectedType);
    }

    return filtered.sort((a, b) => a.year_start - b.year_start);
  }, [events, searchQuery, selectedEra, selectedType]);

  // Get unique eras and types for filters
  const eras = useMemo(() => {
    if (!events) return [];
    return Array.from(new Set(events.map(e => e.era))).sort();
  }, [events]);

  const eventTypes = useMemo(() => {
    if (!events) return [];
    return Array.from(new Set(events.map(e => e.event_type))).sort();
  }, [events]);

  if (isLoading) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="text-center">
          <div className="inline-block animate-spin rounded-full h-8 w-8 border-b-2 border-slate-900"></div>
          <p className="mt-2 text-sm text-slate-600">Loading timeline...</p>
        </div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="bg-red-50 border border-red-200 rounded-lg p-4">
        <p className="text-red-800">Error loading timeline data. Please ensure the backend is running.</p>
      </div>
    );
  }

  const sortedEvents = events?.sort((a, b) => a.year_start - b.year_start) || [];

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="border-b border-slate-200 pb-5">
        <h1 className="text-3xl font-bold leading-tight text-slate-900">
          Historical Timeline
        </h1>
        <p className="mt-2 text-sm text-slate-600">
          Complete chronology from Creation ({sortedEvents[0]?.year_start}) to Present ({sortedEvents[sortedEvents.length - 1]?.year_start})
        </p>
      </div>

      {/* Search and Filters */}
      <div className="bg-white rounded-lg shadow-sm border border-slate-200 p-4">
        <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
          <div className="md:col-span-2">
            <div className="relative">
              <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 text-slate-400 w-5 h-5" />
              <input
                type="text"
                placeholder="Search events, actors..."
                value={searchQuery}
                onChange={(e) => setSearchQuery(e.target.value)}
                className="w-full pl-10 pr-4 py-2 border border-slate-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
              />
            </div>
          </div>
          
          <div>
            <select
              value={selectedEra}
              onChange={(e) => setSelectedEra(e.target.value)}
              className="w-full px-4 py-2 border border-slate-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
            >
              <option value="">All Eras</option>
              {eras.map(era => (
                <option key={era} value={era}>{era}</option>
              ))}
            </select>
          </div>
          
          <div>
            <select
              value={selectedType}
              onChange={(e) => setSelectedType(e.target.value)}
              className="w-full px-4 py-2 border border-slate-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
            >
              <option value="">All Types</option>
              {eventTypes.map(type => (
                <option key={type} value={type}>{type}</option>
              ))}
            </select>
          </div>
        </div>

        <div className="mt-4 flex items-center justify-between">
          <button
            onClick={() => {
              setSearchQuery('');
              setSelectedEra('');
              setSelectedType('');
            }}
            className="text-sm text-blue-600 hover:text-blue-800 font-medium"
          >
            Clear Filters
          </button>
          <button
            onClick={() => setShowVisualization(!showVisualization)}
            className="px-4 py-2 bg-blue-50 text-blue-700 rounded-lg hover:bg-blue-100 transition-colors text-sm font-medium"
          >
            {showVisualization ? 'Hide' : 'Show'} Visualization
          </button>
        </div>
      </div>

      {/* D3 Interactive Timeline */}
      {showVisualization && (
        <D3Timeline events={filteredEvents} />
      )}

      {/* Stats */}
      <div className="bg-white shadow rounded-lg p-6">
        <div className="grid grid-cols-1 gap-5 sm:grid-cols-4">
          <div>
            <dt className="text-sm font-medium text-slate-500">Total Events</dt>
            <dd className="mt-1 text-3xl font-semibold text-slate-900">{sortedEvents.length}</dd>
          </div>
          <div>
            <dt className="text-sm font-medium text-slate-500">Filtered Results</dt>
            <dd className="mt-1 text-3xl font-semibold text-slate-900">{filteredEvents.length}</dd>
          </div>
          <div>
            <dt className="text-sm font-medium text-slate-500">Time Span</dt>
            <dd className="mt-1 text-3xl font-semibold text-slate-900">
              {sortedEvents.length > 0
                ? yearsBetween(sortedEvents[0].year_start, sortedEvents[sortedEvents.length - 1].year_start)
                : 0} years
            </dd>
          </div>
          <div>
            <dt className="text-sm font-medium text-slate-500">Pivotal Events</dt>
            <dd className="mt-1 text-3xl font-semibold text-slate-900">
              {sortedEvents.filter(e => e.is_pivotal).length}
            </dd>
          </div>
        </div>
      </div>

      {/* Timeline */}
      <div className="bg-white shadow rounded-lg p-6">
        <div className="flex justify-between items-center mb-6">
          <h2 className="text-lg font-medium text-slate-900">
            Chronological Events
          </h2>
          <span className="text-sm text-slate-500">
            {filteredEvents.length} {filteredEvents.length === 1 ? 'event' : 'events'}
          </span>
        </div>
        <div className="space-y-4">
          {filteredEvents.slice(0, displayLimit).map((event) => (
            <EventCard key={event.id} event={event} />
          ))}
          {filteredEvents.length > displayLimit && (
            <button
              onClick={() => setDisplayLimit((limit) => limit + PAGE_SIZE)}
              className="w-full py-2 text-sm text-blue-600 hover:text-blue-700 font-medium"
            >
              Show more ({filteredEvents.length - displayLimit} remaining)
            </button>
          )}
          {filteredEvents.length === 0 && (
            <div className="text-center py-12 text-slate-500">
              No events match your filters. Try adjusting your search criteria.
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
