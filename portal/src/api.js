import axios from 'axios';

const apiService = axios.create({
    baseURL: import.meta.env.VITE_API_URL || 'https://admin-grupo04.proyecto2025.linti.unlp.edu.ar/',
    withCredentials: true,
    xsrfCookieName: 'csrf_access_token'
});

export { apiService };
