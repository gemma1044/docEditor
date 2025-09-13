import axios, { AxiosResponse } from 'axios';
import {
  Document,
  CreateDocumentRequest,
  UpdateDocumentRequest,
  AIOperationRequest,
  AIOperationResponse,
  NodeOperationRequest,
  ApiResponse
} from '../types';

// API 基础配置
const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000';

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
  timeout: 30000, // 30秒超时
});

// 请求拦截器
api.interceptors.request.use(
  (config) => {
    // 可以在这里添加认证 token
    const token = localStorage.getItem('authToken');
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

// 响应拦截器
api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      // 处理未授权错误
      localStorage.removeItem('authToken');
      window.location.href = '/login';
    }
    return Promise.reject(error);
  }
);

// 文档 API
export const documentApi = {
  // 获取所有文档
  async getDocuments(): Promise<Document[]> {
    const response: AxiosResponse<Document[]> = await api.get('/api/documents/');
    return response.data;
  },

  // 获取单个文档
  async getDocument(id: string): Promise<Document> {
    const response: AxiosResponse<Document> = await api.get(`/api/documents/${id}`);
    return response.data;
  },

  // 创建文档
  async createDocument(data: CreateDocumentRequest): Promise<Document> {
    const response: AxiosResponse<Document> = await api.post('/api/documents/', data);
    return response.data;
  },

  // 更新文档
  async updateDocument(id: string, data: UpdateDocumentRequest): Promise<Document> {
    const response: AxiosResponse<Document> = await api.put(`/api/documents/${id}`, data);
    return response.data;
  },

  // 删除文档
  async deleteDocument(id: string): Promise<boolean> {
    await api.delete(`/api/documents/${id}`);
    return true;
  },

  // 解析文档内容
  async parseDocument(content: string, type: 'markdown' | 'plain_text' = 'markdown'): Promise<any> {
    const response = await api.post('/api/documents/parse', {
      content,
      type
    });
    return response.data;
  }
};

// AI 操作 API
export const aiApi = {
  // 执行 AI 操作
  async performOperation(documentId: string, request: AIOperationRequest): Promise<AIOperationResponse> {
    const response: AxiosResponse<AIOperationResponse> = await api.post(
      `/api/ai/${documentId}/operate`,
      request
    );
    return response.data;
  },

  // 批量 AI 操作
  async batchOperations(documentId: string, operations: AIOperationRequest[]): Promise<AIOperationResponse[]> {
    const response: AxiosResponse<AIOperationResponse[]> = await api.post(
      `/api/ai/${documentId}/batch`,
      { operations }
    );
    return response.data;
  },

  // 获取 AI 操作历史
  async getOperationHistory(documentId: string): Promise<any[]> {
    const response = await api.get(`/api/ai/${documentId}/history`);
    return response.data;
  }
};

// 节点操作 API
export const nodeApi = {
  // 执行节点操作
  async performOperation(documentId: string, request: NodeOperationRequest): Promise<Document> {
    const response: AxiosResponse<Document> = await api.post(
      `/api/documents/${documentId}/nodes`,
      request
    );
    return response.data;
  },

  // 获取节点上下文
  async getNodeContext(documentId: string, nodeId: string): Promise<any> {
    const response = await api.get(`/api/documents/${documentId}/nodes/${nodeId}/context`);
    return response.data;
  }
};

// 工具函数
export const apiUtils = {
  // 处理 API 错误
  handleApiError(error: any): string {
    if (error.response?.data?.error) {
      return error.response.data.error;
    } else if (error.response?.data?.detail) {
      return error.response.data.detail;
    } else if (error.message) {
      return error.message;
    } else {
      return '发生了未知错误';
    }
  },

  // 检查 API 连接
  async checkConnection(): Promise<boolean> {
    try {
      await api.get('/api/health');
      return true;
    } catch {
      return false;
    }
  }
};

export default api;