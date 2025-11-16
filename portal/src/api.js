import axios from 'axios';

const baseURL = import.meta.env.MODE === 'development'
    ? (import.meta.env.VITE_API_URL || 'http://localhost:5000/')
    : 'https://admin-grupo04.proyecto2025.linti.unlp.edu.ar/';

const apiService = axios.create({
    baseURL: baseURL,
    withCredentials: true,
    xsrfCookieName: 'csrf_access_token',
    xsrfHeaderName: 'X-CSRF-TOKEN'
});

apiService.interceptors.request.use(
    config => {
        const csrfToken = document.cookie
            .split('; ')
            .find(row => row.startsWith('csrf_access_token='))
            ?.split('=')[1];

        const methodsRequiringCsrf = ['post', 'put', 'delete', 'patch'];

        if (csrfToken && methodsRequiringCsrf.includes(config.method)) {
            config.headers['X-CSRF-TOKEN'] = csrfToken;
        }
        return config;
    },
    error => {
        return Promise.reject(error);
    }
)

export {apiService, baseURL};
