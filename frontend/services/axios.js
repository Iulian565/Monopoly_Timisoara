import axios from 'axios';
import Cookies from 'js-cookie';


import { ManagerRefreshTokenGlobal } from '@/context/ManagerRefreshTokenGlobal'; 

export const api = axios.create({
  baseURL: process.env.NEXT_PUBLIC_API_BASE_URL,
  withCredentials: true, 
});

api.interceptors.request.use((config) => {
  const token = Cookies.get('accessToken');
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

api.interceptors.response.use(
  (response) => response,
  async (error) => {
    const originalRequest = error.config;
    
    
    if (error.response?.status === 401 && !originalRequest._retry) {
      originalRequest._retry = true; 
      

      const newToken = await ManagerRefreshTokenGlobal(); 
      

      if (newToken) {
        originalRequest.headers.Authorization = `Bearer ${newToken}`;
        return api(originalRequest); 
      }
    }
    
    return Promise.reject(error);
  }
);