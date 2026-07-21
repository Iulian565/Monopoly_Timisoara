import { api } from '@/services/axios';


export const apiGet = async (url, params = {}) => {
  try {
    const response = await api.get(url, { params });
    return response.data; 
  } catch (error) {
    handleApiError(error, 'GET', url);
    throw error;
  }
};


export const apiPost = async (url, data = {}) => {
  try {
    const response = await api.post(url, data);
    return response.data;
  } catch (error) {
    handleApiError(error, 'POST', url);
    throw error;
  }
};


export const apiPut = async (url, data = {}) => {
  try {
    const response = await api.put(url, data);
    return response.data;
  } catch (error) {
    handleApiError(error, 'PUT', url);
    throw error;
  }
};


export const apiPatch = async (url, data = {}) => {
  try {
    const response = await api.patch(url, data);
    return response.data;
  } catch (error) {
    handleApiError(error, 'PATCH', url);
    throw error;
  }
};


export const apiDelete = async (url) => {
  try {
    const response = await api.delete(url);
    return response.data;
  } catch (error) {
    handleApiError(error, 'DELETE', url);
    throw error;
  }
};

function handleApiError(error, method, url) {
  const status = error.response?.status;
  const message = error.response?.data?.message || error.message;
  
  console.error(`[API ERROR] ${method} ${url} | Status: ${status} | Msg: ${message}`);
  
}