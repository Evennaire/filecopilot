import { create } from 'zustand';
import { DisplayOptions } from '@/components/display-manager';
import { getConfig } from '@/components/utils';
import axios from 'axios';

interface BehaviorState {
  startTime: number | null;
  endTime: number | null;
  questionId: string | null;
  isCorrect: boolean | null;
  trustValues: Record<string, number> | null;
  comment: string | null;
  clicks: {
    [K in keyof DisplayOptions]: number;
  };
  startQA: (questionId: string) => void;
  endQA: (isCorrect: boolean, trustValues: Record<string, number>, comment?: string) => void;
  incrementClick: (componentType: keyof DisplayOptions) => void;
}

const saveBehaviorRecord = async () => {
  const database_name = getConfig().database_name;
  const baseURL = getConfig().baseURL;
  const record = useBehaviorRecorder.getState();
  axios.post(`${baseURL}/addBehaviorRecord`, {record: record, database_name: database_name }, { headers: { 'Content-Type': 'application/json' }})
  .then((response) => {
      if (response.data['status'] === 200) console.log("new messages saved");
  })
}

const useBehaviorRecorder = create<BehaviorState>((set) => ({
  startTime: null,
  endTime: null,
  questionId: null,
  isCorrect: null,
  trustValues: null,
  comment: null,
  clicks: {
    problemUnderstanding: 0,
    historicalAccuracy: 0,
    calculationProcess: 0,
    dataSource: 0,
  },
  startQA: (questionId) => {
    set({
      startTime: Date.now(),
      endTime: null,
      questionId,
      isCorrect: null,
      trustValues: null,
      comment: null,
    });
  },
  endQA: (isCorrect, trustValues, comment) => {
    set({
      endTime: Date.now(),
      isCorrect,
      trustValues,
      comment,
    });
    saveBehaviorRecord();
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