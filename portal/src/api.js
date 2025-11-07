import axios from 'axios';

const apiService = axios.create({
    baseURL: 'http://localhost:5000/',
    withCredentials: true, // True=jwt cookies se enviaran con cada peticion
    xsrfCookieName: 'csrf_access_token',
});

export { apiService };
