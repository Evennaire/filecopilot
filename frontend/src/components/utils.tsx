let config = {
    // baseURL: 'http://101.6.41.93:25050',
    // socketURL: 'ws://101.6.41.93:25050/echo',
    // baseURL: 'http://127.0.0.1:5050',
    // socketURL: 'ws://127.0.0.1:5050/echo',
    
    baseURL: 'http://101.6.42.17:22240/', // ywt backend
    socketURL: 'ws://101.6.42.17:22240/echo',
    database_name: 'test',
    default_database_name: 'test',
};

export const setDatabaseName = (newName) => {
    config.database_name = newName;
};

export const getConfig = () => {
    return config;
};

export interface SrcInfo {
    src_file_name: string;
    src_file_path?: string;
    src_page: string;
    src_row: number;
    src_col: number;
}

// 如果是字符串，太长时截断
export function truncateValue(value: string | number | null, frontLength=5, backLength=3): any {
    if (value === null || value === undefined) return '未知';
    // 数字只保留最多2位小数
    if (typeof value === 'number') {
        // return Number.isInteger(value) ? value : value.toFixed(2);
        return new Intl.NumberFormat('en-US',{maximumFractionDigits:2}).format(value);
    }

    if (value.length > frontLength + backLength) {
        return `${value.slice(0, frontLength)}...${value.slice(-backLength)}`;
    }
    return value;
}

export default config;