let config = {
    baseURL: 'http://101.6.41.93:25050',
    socketURL: 'ws://101.6.41.93:25050/echo',
    /* baseURL: 'http://127.0.0.1:5050',
    socketURL: 'ws://127.0.0.1:5050/echo', */
    database_name: 'test',
    default_database_name: 'test',
};

export const setDatabaseName = (newName) => {
    config.database_name = newName;
};

export const getConfig = () => {
    return config;
};

export default config;