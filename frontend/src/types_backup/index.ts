// API 响应类型
export interface ApiResponse<T> {
  success: boolean;
  data?: T;
  error?: string;
}

// 文档节点类型
export interface DocumentNode {
  id: string;
  type: 'root' | 'heading' | 'paragraph' | 'list' | 'list_item' | 'blockquote' | 'code_block' | 'divider';
  content: string;
  level?: number; // 标题级别 (1-6)
  children: DocumentNode[];
  metadata: Record<string, any>;
  
  // AI 操作相关字段
  last_ai_operation?: string;
  ai_generated?: boolean;
  confidence_score?: number;
}

// 文档类型
export interface Document {
  id: string;
  title: string;
  content: string;
  type: 'markdown' | 'plain_text' | 'html';
  tree: Record<string, any>; // JSON 树结构
  created_at: string;
  updated_at: string;
  author?: string;
  word_count: number;
  node_count: number;
}

// 创建文档请求
export interface CreateDocumentRequest {
  title: string;
  content: string;
  type?: 'markdown' | 'plain_text' | 'html';
  author?: string;
}

// 更新文档请求
export interface UpdateDocumentRequest {
  title?: string;
  content?: string;
  tree?: Record<string, any>;
}

// AI 操作请求
export interface AIOperationRequest {
  operation: 'expand' | 'summarize' | 'refine' | 'generate_title';
  node_id: string;
  context_nodes?: string[];
  instruction?: string;
  options?: Record<string, any>;
}

// AI 操作响应
export interface AIOperationResponse {
  success: boolean;
  result_content: string;
  confidence_score: number;
  tokens_used: number;
  operation_id: string;
  suggested_actions: string[];
}

// 节点操作请求
export interface NodeOperationRequest {
  operation: 'move' | 'delete' | 'insert' | 'update';
  source_node_id: string;
  target_node_id?: string;
  position?: number;
  content?: string;
  metadata?: Record<string, any>;
}

// 应用状态
export interface AppState {
  currentDocument: Document | null;
  documents: Document[];
  selectedNodeId: string | null;
  isAIProcessing: boolean;
  sidebarCollapsed: boolean;
  aiPanelCollapsed: boolean;
}

// 编辑器状态
export interface EditorState {
  content: string;
  isEditing: boolean;
  hasUnsavedChanges: boolean;
  lastSaved: Date | null;
}