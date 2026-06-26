import axios from 'axios';

const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000';

const api = axios.create({
  baseURL: API_BASE_URL,
  timeout: 30000,
  headers: {
    'Content-Type': 'multipart/form-data',
  },
});

export const analyzeResume = async (file) => {
  const formData = new FormData();
  formData.append('file', file);
  
  const response = await api.post('/upload?include_context=true', formData);
  return response.data;
};

export const matchResume = async (file, jobDescription) => {
  const formData = new FormData();
  formData.append('file', file);
  formData.append('job_description', jobDescription);
  
  const response = await api.post('/match?strict_mode=true', formData);
  return response.data;
};

export const batchMatchResumes = async (files, jobDescription) => {
  const formData = new FormData();
  files.forEach(file => {
    formData.append('files', file);
  });
  formData.append('job_description', jobDescription);
  
  const response = await api.post('/batch-match', formData);
  return response.data;
};

export const analyzeDetailed = async (file) => {
  const formData = new FormData();
  formData.append('file', file);
  
  const response = await api.post('/analyze?strict_mode=true', formData);
  return response.data;
};

export default api;