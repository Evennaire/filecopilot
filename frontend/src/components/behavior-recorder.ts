import { create } from 'zustand';
import { DisplayOptions } from '@/components/display-manager';

interface BehaviorState {
  startTime: number | null;
  endTime: number | null;
  isCorrect: boolean | null;
  trustValues: Record<string, number> | null;
  clicks: {
    [K in keyof DisplayOptions]: number;
  };
  startQA: () => void;
  endQA: (isCorrect: boolean, trustValues: Record<string, number>) => void;
  incrementClick: (componentType: keyof DisplayOptions) => void;
}

const useBehaviorRecorder = create<BehaviorState>((set) => ({
  startTime: null,
  endTime: null,
  isCorrect: null,
  trustValues: null,
  clicks: {
    problemUnderstanding: 0,
    historicalAccuracy: 0,
    calculationProcess: 0,
    dataSource: 0,
  },
  startQA: () => {
    set({
      startTime: Date.now(),
      endTime: null,
      isCorrect: null,
      trustValues: null,
    });
  },
  endQA: (isCorrect, trustValues) => {
    set({
      endTime: Date.now(),
      isCorrect,
      trustValues,
    });
  },
  incrementClick: (componentType) => {
    set((state) => ({
      clicks: {
        ...state.clicks,
        [componentType]: state.clicks[componentType] + 1,
      },
    }));
  },
}));

export default useBehaviorRecorder;