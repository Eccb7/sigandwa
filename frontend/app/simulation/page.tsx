'use client';

import { useQuery } from '@tanstack/react-query';
import { simulationAPI } from '@/lib/api';
import { 
  TrendingUp, 
  TrendingDown, 
  AlertTriangle, 
  DollarSign, 
  Users, 
  Home, 
  Zap, 
  Activity, 
  Shield, 
  Swords,
  ChevronLeft,
  ChevronRight,
  Maximize2,
  BarChart3
} from 'lucide-react';
import { useState, useMemo } from 'react';
import type { RiskAssessment } from '@/lib/types';

// Category Icons
function getCategoryIcon(category: string) {
  switch (category.toLowerCase()) {
    case 'economic': return DollarSign;
    case 'social': return Users;
    case 'political': return Home;
    case 'environmental': return Zap;
    case 'military': return Swords;
    case 'religious': return Shield;
    default: return Activity;
  }
}

// Number formatting for large values
function formatLargeNumber(num: number): string {
  if (num >= 1e12) return `${(num / 1e12).toFixed(2)}T`;
  if (num >= 1e9) return `${(num / 1e9).toFixed(2)}B`;
  if (num >= 1e6) return `${(num / 1e6).toFixed(2)}M`;
  if (num >= 1e3) return `${(num / 1e3).toFixed(1)}K`;
  return num.toFixed(1);
}

interface SlideIndicatorProps {
  indicator: any;
  isExpanded?: boolean;
}

function SlideIndicator({ indicator, isExpanded = false }: SlideIndicatorProps) {
  const Icon = getCategoryIcon(indicator.name.includes('Christian') || indicator.name.includes('Religious') || indicator.name.includes('Secularization') || indicator.name.includes('Apostasy') || indicator.name.includes('Prophetic') ? 'religious' : 'social');
  const formattedValue = indicator.value >= 100 ? formatLargeNumber(indicator.value) : indicator.value.toFixed(2);
  const outOfTen = indicator.extra_data?.scale_max === 10;

  return (
    <div className={`bg-white rounded-xl border-2 shadow-lg transition-all duration-300 ${isExpanded ? 'p-8' : 'p-6'} hover:shadow-2xl`}>
      <div className="flex items-start justify-between mb-4">
        <div className="flex items-center gap-4">
          <div className="p-4 rounded-xl text-slate-700 bg-slate-100">
            <Icon className="w-8 h-8" />
          </div>
          <div>
            <h3 className={`font-bold text-slate-900 ${isExpanded ? 'text-2xl' : 'text-lg'}`}>
              {indicator.name}
            </h3>
            <p className="text-sm text-slate-500 mt-1">{indicator.description}</p>
          </div>
        </div>
      </div>
      
      <div className="flex items-baseline gap-3 mb-4">
        <span className={`font-bold ${isExpanded ? 'text-5xl' : 'text-4xl'} text-slate-900`}>
          {formattedValue}
        </span>
        {outOfTen && (
          <span className="text-lg text-slate-500">/ 10</span>
        )}
      </div>

      <div className="flex items-center justify-between text-sm text-slate-600">
        <span className="flex items-center gap-2">
          <BarChart3 className="w-4 h-4" />
          {new Date(indicator.timestamp).toLocaleDateString()}
        </span>
        {indicator.data_source && <span>Named source: {indicator.data_source}</span>}
      </div>
    </div>
  );
}

interface CategorySlideProps {
  category: string;
  indicators: any[];
  onIndicatorClick: (indicator: any) => void;
}

function CategorySlide({ category, indicators, onIndicatorClick }: CategorySlideProps) {
  const Icon = getCategoryIcon(category);

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-50 via-white to-slate-100 p-8">
      {/* Category Header */}
      <div className="max-w-7xl mx-auto mb-12">
        <div className="flex items-center justify-between mb-6">
          <div className="flex items-center gap-6">
            <div className="p-6 rounded-2xl bg-slate-700 shadow-2xl">
              <Icon className="w-16 h-16 text-white" />
            </div>
            <div>
              <h1 className="text-5xl font-bold text-slate-900 mb-2 capitalize">
                {category} Indicators
              </h1>
              <p className="text-xl text-slate-600">
                {indicators.length} readings, entered by hand and not yet checked against their sources
              </p>
            </div>
          </div>
        </div>
      </div>

      {/* Indicators Grid */}
      <div className="max-w-7xl mx-auto grid grid-cols-1 lg:grid-cols-2 gap-6">
        {indicators.map((indicator, idx) => (
          <div key={idx} onClick={() => onIndicatorClick(indicator)} className="cursor-pointer">
            <SlideIndicator indicator={indicator} />
          </div>
        ))}
      </div>
    </div>
  );
}

const label = (condition: string) => condition.replace(/_/g, ' ');

function RiskAssessmentSlide({ riskData }: { riskData: RiskAssessment }) {
  return (
    <div className="min-h-screen bg-gradient-to-br from-purple-900 via-indigo-900 to-slate-900 p-8">
      <div className="max-w-7xl mx-auto">
        <div className="text-center mb-12">
          <h1 className="text-5xl font-bold text-white mb-6">Patterns and Current Indicators</h1>
          <p className="text-lg text-white/80 max-w-3xl mx-auto">{riskData.message}</p>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-8 mb-12">
          {riskData.top_risks.map((match) => (
            <div key={match.pattern_id} className="bg-white/10 rounded-2xl p-8 border-2 border-white/20">
              <h3 className="text-2xl font-bold text-white mb-2">{match.pattern_name}</h3>
              <p className="text-white/70 mb-6">
                {match.evidence.length} of {match.total_preconditions} preconditions measured
              </p>
              <ul className="space-y-3">
                {match.evidence.map((item) => (
                  <li key={item.precondition} className="flex justify-between gap-4 text-white">
                    <span>
                      <span className="capitalize">{label(item.precondition)}</span>
                      <span className="block text-sm text-white/60">
                        from {Object.keys(item.indicators).join(', ')}
                      </span>
                    </span>
                    <span className="font-bold">{Math.round(item.strength * 100)}% of scale</span>
                  </li>
                ))}
              </ul>
              {match.unmeasured_preconditions.length > 0 && (
                <p className="mt-4 text-sm text-white/60">
                  Not measured: {match.unmeasured_preconditions.map(label).join(', ')}
                </p>
              )}
            </div>
          ))}
        </div>

        {riskData.patterns_not_measurable.length > 0 && (
          <div className="bg-white/10 rounded-2xl p-6 border border-white/20 text-white/80">
            No current indicator measures these patterns: {riskData.patterns_not_measurable.join('; ')}
          </div>
        )}
      </div>
    </div>
  );
}

export default function SimulationPage() {
  const [currentSlide, setCurrentSlide] = useState(0);
  const [selectedIndicator, setSelectedIndicator] = useState<any>(null);

  const { data: indicatorsData, isLoading: indicatorsLoading, error: indicatorsError } = useQuery({
    queryKey: ['world-indicators'],
    queryFn: async () => {
      const response = await simulationAPI.getIndicators();
      return response.data;
    },
  });

  const { data: riskData, isLoading: riskLoading, error: riskError } = useQuery({
    queryKey: ['risk-assessment'],
    queryFn: async () => {
      const response = await simulationAPI.getRiskAssessment();
      return response.data;
    },
  });

  // Organize indicators by category
  const categorizedIndicators = useMemo(() => {
    if (!indicatorsData?.by_category) return [];
    return Object.entries(indicatorsData.by_category).map(([category, indicators]) => ({
      category,
      indicators: indicators as any[]
    }));
  }, [indicatorsData]);

  const totalSlides = categorizedIndicators.length + (riskData ? 1 : 0);

  const goToNextSlide = () => {
    setCurrentSlide((prev) => (prev + 1) % totalSlides);
    setSelectedIndicator(null);
  };

  const goToPrevSlide = () => {
    setCurrentSlide((prev) => (prev - 1 + totalSlides) % totalSlides);
    setSelectedIndicator(null);
  };

  if (indicatorsLoading || riskLoading) {
    return (
      <div className="flex items-center justify-center min-h-screen bg-gradient-to-br from-slate-900 to-slate-800">
        <div className="text-center">
          <div className="animate-spin rounded-full h-20 w-20 border-t-4 border-b-4 border-blue-500 mx-auto mb-6"></div>
          <p className="text-2xl text-white font-semibold">Loading World Simulation...</p>
          <p className="text-slate-400 mt-2">Analyzing civilizational indicators</p>
        </div>
      </div>
    );
  }

  if (indicatorsError || riskError) {
    return (
      <div className="flex items-center justify-center min-h-screen bg-gradient-to-br from-red-900 to-slate-900">
        <div className="text-center max-w-2xl px-8">
          <AlertTriangle className="w-20 h-20 text-red-400 mx-auto mb-6" />
          <h1 className="text-4xl font-bold text-white mb-4">Simulation Data Unavailable</h1>
          <p className="text-xl text-slate-300 mb-6">
            Unable to load world simulation data. The backend service may be unavailable.
          </p>
          <button 
            onClick={() => window.location.reload()}
            className="px-8 py-4 bg-blue-600 hover:bg-blue-700 text-white rounded-xl font-semibold transition-colors"
          >
            Retry
          </button>
        </div>
      </div>
    );
  }

  return (
    <div className="relative min-h-screen bg-slate-50">
      {/* Slide Content */}
      <div className="relative">
        {/* Risk Assessment Slide (First Slide) */}
        {currentSlide === 0 && riskData && (
          <RiskAssessmentSlide riskData={riskData} />
        )}

        {/* Category Slides */}
        {currentSlide > 0 && categorizedIndicators[currentSlide - 1] && (
          <CategorySlide 
            category={categorizedIndicators[currentSlide - 1].category}
            indicators={categorizedIndicators[currentSlide - 1].indicators}
            onIndicatorClick={setSelectedIndicator}
          />
        )}
      </div>

      {/* Navigation Controls */}
      <div className="fixed bottom-8 left-1/2 transform -translate-x-1/2 z-50">
        <div className="bg-slate-900/90 backdrop-blur-lg rounded-full px-8 py-4 shadow-2xl border border-slate-700">
          <div className="flex items-center gap-6">
            <button
              onClick={goToPrevSlide}
              className="p-3 rounded-full bg-slate-800 hover:bg-slate-700 text-white transition-all hover:scale-110"
              aria-label="Previous slide"
            >
              <ChevronLeft className="w-6 h-6" />
            </button>
            
            <div className="flex items-center gap-4">
              <span className="text-white font-bold text-lg">
                {currentSlide + 1} / {totalSlides}
              </span>
              <div className="flex gap-2">
                {Array.from({ length: totalSlides }).map((_, idx) => (
                  <button
                    key={idx}
                    onClick={() => setCurrentSlide(idx)}
                    className={`h-2 rounded-full transition-all ${
                      idx === currentSlide 
                        ? 'w-8 bg-blue-500' 
                        : 'w-2 bg-slate-600 hover:bg-slate-500'
                    }`}
                    aria-label={`Go to slide ${idx + 1}`}
                  />
                ))}
              </div>
            </div>

            <button
              onClick={goToNextSlide}
              className="p-3 rounded-full bg-slate-800 hover:bg-slate-700 text-white transition-all hover:scale-110"
              aria-label="Next slide"
            >
              <ChevronRight className="w-6 h-6" />
            </button>
          </div>
        </div>
      </div>

      {/* Slide Counter (Top Right) */}
      <div className="fixed top-8 right-8 z-40">
        <div className="bg-slate-900/90 backdrop-blur-lg rounded-xl px-6 py-3 shadow-xl border border-slate-700">
          <div className="text-white text-sm font-medium">
            {currentSlide === 0 ? 'Patterns' : categorizedIndicators[currentSlide - 1]?.category.toUpperCase()}
          </div>
        </div>
      </div>

      {/* Expanded Indicator Modal */}
      {selectedIndicator && (
        <div 
          className="fixed inset-0 bg-black/80 backdrop-blur-sm flex items-center justify-center z-50 p-8"
          onClick={() => setSelectedIndicator(null)}
        >
          <div 
            className="max-w-4xl w-full"
            onClick={(e) => e.stopPropagation()}
          >
            <SlideIndicator indicator={selectedIndicator} isExpanded />
            <button
              onClick={() => setSelectedIndicator(null)}
              className="mt-6 w-full py-4 bg-slate-800 hover:bg-slate-700 text-white rounded-xl font-semibold transition-colors"
            >
              Close
            </button>
          </div>
        </div>
      )}
    </div>
  );
}
