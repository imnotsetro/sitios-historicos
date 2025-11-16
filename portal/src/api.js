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

export {apiService, baseURL};
