import { create } from 'zustand';

// export enum ProblemUnderstanding {
//   Disabled = 'disabled',
//   Enabled = 'enabled'
// }

// export enum HistoricalAccuracy {
//   Disabled = 'disabled',
//   Enabled = 'enabled'
// }

// export enum CalculationProcess {
//   Disabled = 'disabled',
//   Simple = 'simple',
//   Detailed = 'detailed'
// }

// export enum DataSource {
//   Disabled = 'disabled',
//   Context = 'context',
//   Link = 'link'
// }

// export type DisplayOptions = {
//   problemUnderstanding: ProblemUnderstanding;
//   historicalAccuracy: HistoricalAccuracy;
//   calculationProcess: CalculationProcess;
//   dataSource: DataSource;
// };

// interface DisplayState extends DisplayOptions {
//   setProblemUnderstanding: (value: ProblemUnderstanding) => void;
//   setHistoricalAccuracy: (value: HistoricalAccuracy) => void;
//   setCalculationProcess: (value: CalculationProcess) => void;
//   setDataSource: (value: DataSource) => void;

//   setDisplayMode: <K extends keyof DisplayOptions>(option: K, value: DisplayOptions[K]) => void;
//   logDisplaySettings: () => void;
// }

// export const settingsConfig = [
//   {
//     key: 'problemUnderstanding',
//     label: 'Problem Decomposition',
//     options: ProblemUnderstanding
//   },
//   {
//     key: 'historicalAccuracy',
//     label: 'Historical Accuracy',
//     options: HistoricalAccuracy
//   },
//   {
//     key: 'calculationProcess',
//     label: 'Calculation Process',
//     options: CalculationProcess
//   },
//   {
//     key: 'dataSource',
//     label: 'Data Source',
//     options: DataSource
//   }
// ];

// const useDisplayManager = create<DisplayState>((set, get) => ({
//   problemUnderstanding: ProblemUnderstanding.Disabled,
//   historicalAccuracy: HistoricalAccuracy.Disabled,
//   calculationProcess: CalculationProcess.Disabled,
//   dataSource: DataSource.Disabled,
//   setProblemUnderstanding: (value) => set({ problemUnderstanding: value }),
//   setHistoricalAccuracy: (value) => set({ historicalAccuracy: value }),
//   setCalculationProcess: (value) => set({ calculationProcess: value }),
//   setDataSource: (value) => set({ dataSource: value }),

//   setDisplayMode: (option, value) => set({ [option]: value }),

//   logDisplaySettings: () => {
//     const state = get();
//     console.log(`Current Settings:
//     Problem Decomposition:\t${state.problemUnderstanding},
//     Historical Accuracy:\t\t${state.historicalAccuracy},
//     Calculation Process:\t\t${state.calculationProcess},
//     Data Source:\t\t\t${state.dataSource}`);
//   }
// }));

// export default useDisplayManager;




interface Option {
  value: string;
  label: string;
}

interface SettingOption {
  label: string;
  options: Option[];
}

type SettingsConfigType = {
  [key: string]: SettingOption;
};

export const settingsConfig: SettingsConfigType = {
  problemUnderstanding: {
    label: '任务理解',
    options: [
      { value: 'disabled', label: '关闭' },
      { value: 'enabled', label: '开启' }
    ]
  },
  historicalAccuracy: {
    label: '历史准确率',
    options: [
      { value: 'disabled', label: '关闭' },
      { value: 'enabled', label: '开启' }
    ]
  },
  calculationProcess: {
    label: '计算过程',
    options: [
      { value: 'disabled', label: '关闭' },
      { value: 'basic', label: '基本过程' },
      { value: 'detailed', label: '详细信息' }
    ]
  },
  dataSource: {
    label: '数据来源',
    options: [
      { value: 'disabled', label: '关闭' },
      { value: 'context', label: '上下文' },
      { value: 'file', label: '来源文件' }
    ]
  }
};

// export const settingsConfig = {
//   problemUnderstanding: {
//     label: 'Problem Decomposition',
//     options: ['disabled', 'enabled'] as const
//   },
//   historicalAccuracy: {
//     label: 'Historical Accuracy',
//     options: ['disabled', 'enabled'] as const
//   },
//   calculationProcess: {
//     label: 'Calculation Process',
//     options: ['disabled', 'simple', 'detailed'] as const
//   },
//   dataSource: {
//     label: 'Data Source',
//     options: ['disabled', 'context', 'link'] as const
//   }
// };

// export type DisplayOptions = {
//   [K in keyof typeof settingsConfig]: (typeof settingsConfig[K]['options'][number])['value'];
// };

export type DisplayOptions = {
  problemUnderstanding: 'disabled' | 'enabled';
  historicalAccuracy: 'disabled' | 'enabled';
  calculationProcess: 'disabled' | 'basic' | 'detailed';
  dataSource: 'disabled' | 'context' | 'file';
};

interface DisplayState {
  settings: DisplayOptions;
  setDisplayMode: <K extends keyof DisplayOptions>(option: K, value: DisplayOptions[K]) => void;
  getDisplayMode: (option?: keyof DisplayOptions) => DisplayOptions[keyof DisplayOptions];
  getDisplaySettings: () => DisplayOptions;
  checkCurrentDisplayMode: (option: keyof DisplayOptions, valueList: DisplayOptions[keyof DisplayOptions][]) => boolean;
  logDisplaySettings: () => void;
}

const useDisplayManager = create<DisplayState>((set, get) => ({
  settings: { // default settings
    problemUnderstanding: 'disabled',
    historicalAccuracy: 'disabled',
    calculationProcess: 'disabled',
    dataSource: 'disabled',
  },
  setDisplayMode: (option, value) => set(state => ({ settings: { ...state.settings, [option]: value } })),
  getDisplayMode: (option) => get().settings[option],
  getDisplaySettings: () => get().settings,
  checkCurrentDisplayMode: (option, valueList) => valueList.includes(get().settings[option]),
  logDisplaySettings: () => {
    const settings = get().settings;
    console.log(`Current Settings:
    Problem Decomposition:\t${settings.problemUnderstanding},
    Historical Accuracy:\t${settings.historicalAccuracy},
    Calculation Process:\t${settings.calculationProcess},
    Data Source:\t\t\t${settings.dataSource}`);
  }
}));

export default useDisplayManager;