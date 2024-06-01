import { create } from 'zustand';

// export enum ProblemDecomposition {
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
//   problemDecomposition: ProblemDecomposition;
//   historicalAccuracy: HistoricalAccuracy;
//   calculationProcess: CalculationProcess;
//   dataSource: DataSource;
// };

// interface DisplayState extends DisplayOptions {
//   setProblemDecomposition: (value: ProblemDecomposition) => void;
//   setHistoricalAccuracy: (value: HistoricalAccuracy) => void;
//   setCalculationProcess: (value: CalculationProcess) => void;
//   setDataSource: (value: DataSource) => void;

//   setDisplayMode: <K extends keyof DisplayOptions>(option: K, value: DisplayOptions[K]) => void;
//   logDisplaySettings: () => void;
// }

// export const settingsConfig = [
//   {
//     key: 'problemDecomposition',
//     label: 'Problem Decomposition',
//     options: ProblemDecomposition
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
//   problemDecomposition: ProblemDecomposition.Disabled,
//   historicalAccuracy: HistoricalAccuracy.Disabled,
//   calculationProcess: CalculationProcess.Disabled,
//   dataSource: DataSource.Disabled,
//   setProblemDecomposition: (value) => set({ problemDecomposition: value }),
//   setHistoricalAccuracy: (value) => set({ historicalAccuracy: value }),
//   setCalculationProcess: (value) => set({ calculationProcess: value }),
//   setDataSource: (value) => set({ dataSource: value }),

//   setDisplayMode: (option, value) => set({ [option]: value }),

//   logDisplaySettings: () => {
//     const state = get();
//     console.log(`Current Settings:
//     Problem Decomposition:\t${state.problemDecomposition},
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
  problemDecomposition: {
    label: '问题分解',
    options: [
      { value: 'disabled', label: '关闭' },
      { value: 'enabled', label: '开启' }
    ]
  },
  historicalAccuracy: {
    label: '历史正确率',
    options: [
      { value: 'disabled', label: '关闭' },
      { value: 'enabled', label: '开启' }
    ]
  },
  calculationProcess: {
    label: '计算过程',
    options: [
      { value: 'disabled', label: '关闭' },
      { value: 'simple', label: '简单' },
      { value: 'detailed', label: '详细' }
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
//   problemDecomposition: {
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
  problemDecomposition: 'disabled' | 'enabled';
  historicalAccuracy: 'disabled' | 'enabled';
  calculationProcess: 'disabled' | 'simple' | 'detailed';
  dataSource: 'disabled' | 'context' | 'link';
};

interface DisplayState {
  settings: DisplayOptions;
  setDisplayMode: <K extends keyof DisplayOptions>(option: K, value: DisplayOptions[K]) => void;
  getDisplayMode: (option: keyof DisplayOptions) => string;
  logDisplaySettings: () => void;
}

const useDisplayManager = create<DisplayState>((set, get) => ({
  settings: {
    problemDecomposition: 'disabled',
    historicalAccuracy: 'disabled',
    calculationProcess: 'disabled',
    dataSource: 'disabled',
  },
  setDisplayMode: (option, value) => set(state => ({ settings: { ...state.settings, [option]: value } })),
  getDisplayMode: (option) => get().settings[option],
  logDisplaySettings: () => {
    const settings = get().settings;
    console.log(`Current Settings:
    Problem Decomposition:\t${settings.problemDecomposition},
    Historical Accuracy:\t${settings.historicalAccuracy},
    Calculation Process:\t${settings.calculationProcess},
    Data Source:\t\t\t${settings.dataSource}`);
  }
}));

export default useDisplayManager;