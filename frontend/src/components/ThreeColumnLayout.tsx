import React, { useState, useRef, useCallback } from 'react';
import { 
  FileText, 
  Plus, 
  Search, 
  MoreVertical, 
  ChevronLeft, 
  ChevronRight,
  Bot,
  Sparkles,
  Save,
  Settings
} from 'lucide-react';
import TiptapEditor, { TiptapEditorRef } from './TiptapEditor';
// 临时内联类型定义，避免模块导入问题
interface Document {
  id: string;
  title: string;
  content: string;
  type: 'markdown' | 'plain_text' | 'html';
  tree: Record<string, any>;
  created_at: string;
  updated_at: string;
  author?: string;
  word_count: number;
  node_count: number;
}

interface CreateDocumentRequest {
  title: string;
  content: string;
  type?: 'markdown' | 'plain_text' | 'html';
  author?: string;
}

// 临时简化API函数
const documentApi = {
  async getDocuments(): Promise<Document[]> {
    const response = await fetch('/api/documents/');
    if (!response.ok) throw new Error('Failed to fetch documents');
    return response.json();
  },

  async createDocument(data: CreateDocumentRequest): Promise<Document> {
    const response = await fetch('/api/documents/', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(data)
    });
    if (!response.ok) throw new Error('Failed to create document');
    return response.json();
  },

  async updateDocument(id: string, data: Partial<CreateDocumentRequest>): Promise<Document> {
    const response = await fetch(`/api/documents/${id}`, {
      method: 'PUT',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(data)
    });
    if (!response.ok) throw new Error('Failed to update document');
    return response.json();
  }
};

const aiApi = {
  async performOperation(documentId: string, request: any): Promise<any> {
    const response = await fetch(`/api/ai/${documentId}/operate`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(request)
    });
    if (!response.ok) throw new Error('AI operation failed');
    return response.json();
  }
};

// 文档库侧边栏组件
const DocumentSidebar: React.FC<{
  documents: Document[];
  currentDocument: Document | null;
  onSelectDocument: (doc: Document) => void;
  onCreateDocument: () => void;
  collapsed: boolean;
  onToggleCollapse: () => void;
}> = ({ documents, currentDocument, onSelectDocument, onCreateDocument, collapsed, onToggleCollapse }) => {
  const [searchTerm, setSearchTerm] = useState('');
  
  const filteredDocuments = documents.filter(doc =>
    doc.title.toLowerCase().includes(searchTerm.toLowerCase()) ||
    doc.content.toLowerCase().includes(searchTerm.toLowerCase())
  );

  if (collapsed) {
    return (
      <div className="w-12 bg-gray-100 border-r border-gray-200 flex flex-col items-center py-4">
        <button
          onClick={onToggleCollapse}
          className="p-2 hover:bg-gray-200 rounded-lg transition-colors"
        >
          <ChevronRight className="w-5 h-5 text-gray-600" />
        </button>
        
        <button
          onClick={onCreateDocument}
          className="mt-4 p-2 hover:bg-gray-200 rounded-lg transition-colors"
        >
          <Plus className="w-5 h-5 text-gray-600" />
        </button>
        
        <div className="mt-4 space-y-2">
          {documents.slice(0, 5).map((doc) => (
            <button
              key={doc.id}
              onClick={() => onSelectDocument(doc)}
              className={`p-2 rounded-lg transition-colors ${
                currentDocument?.id === doc.id
                  ? 'bg-primary-100 text-primary-600'
                  : 'hover:bg-gray-200 text-gray-600'
              }`}
              title={doc.title}
            >
              <FileText className="w-5 h-5" />
            </button>
          ))}
        </div>
      </div>
    );
  }

  return (
    <div className="w-80 bg-gray-50 border-r border-gray-200 flex flex-col">
      {/* 头部 */}
      <div className="p-4 border-b border-gray-200">
        <div className="flex items-center justify-between mb-4">
          <h2 className="text-lg font-semibold text-gray-900">文档库</h2>
          <div className="flex items-center space-x-2">
            <button
              onClick={onCreateDocument}
              className="p-2 hover:bg-gray-200 rounded-lg transition-colors"
            >
              <Plus className="w-5 h-5 text-gray-600" />
            </button>
            <button
              onClick={onToggleCollapse}
              className="p-2 hover:bg-gray-200 rounded-lg transition-colors"
            >
              <ChevronLeft className="w-5 h-5 text-gray-600" />
            </button>
          </div>
        </div>
        
        {/* 搜索框 */}
        <div className="relative">
          <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 w-4 h-4 text-gray-400" />
          <input
            type="text"
            placeholder="搜索文档..."
            value={searchTerm}
            onChange={(e) => setSearchTerm(e.target.value)}
            className="w-full pl-9 pr-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-transparent"
          />
        </div>
      </div>
      
      {/* 文档列表 */}
      <div className="flex-1 overflow-y-auto custom-scrollbar">
        {filteredDocuments.length > 0 ? (
          <div className="p-2">
            {filteredDocuments.map((doc) => (
              <button
                key={doc.id}
                onClick={() => onSelectDocument(doc)}
                className={`w-full p-3 text-left rounded-lg transition-colors mb-2 ${
                  currentDocument?.id === doc.id
                    ? 'bg-primary-100 border border-primary-200'
                    : 'bg-white hover:bg-gray-100 border border-gray-200'
                }`}
              >
                <div className="flex items-start justify-between">
                  <div className="flex-1 min-w-0">
                    <h3 className="text-sm font-medium text-gray-900 truncate">
                      {doc.title || '无标题文档'}
                    </h3>
                    <p className="text-xs text-gray-500 mt-1 line-clamp-2">
                      {doc.content.replace(/<[^>]*>/g, '').slice(0, 100)}...
                    </p>
                    <div className="flex items-center justify-between mt-2">
                      <span className="text-xs text-gray-400">
                        {new Date(doc.updated_at).toLocaleDateString()}
                      </span>
                      <span className="text-xs text-gray-400">
                        {doc.word_count} 字
                      </span>
                    </div>
                  </div>
                  <button className="ml-2 p-1 hover:bg-gray-200 rounded">
                    <MoreVertical className="w-4 h-4 text-gray-400" />
                  </button>
                </div>
              </button>
            ))}
          </div>
        ) : (
          <div className="flex flex-col items-center justify-center h-64 text-gray-500">
            <FileText className="w-12 h-12 mb-4" />
            <p className="text-sm">暂无文档</p>
          </div>
        )}
      </div>
    </div>
  );
};

// AI 助手面板组件
const AIAssistantPanel: React.FC<{
  currentDocument: Document | null;
  collapsed: boolean;
  onToggleCollapse: () => void;
  onAIOperation: (operation: string, nodeId?: string) => void;
}> = ({ currentDocument, collapsed, onToggleCollapse, onAIOperation }) => {
  const [selectedText, setSelectedText] = useState('');
  const [isProcessing, setIsProcessing] = useState(false);

  if (collapsed) {
    return (
      <div className="w-12 bg-gray-100 border-l border-gray-200 flex flex-col items-center py-4">
        <button
          onClick={onToggleCollapse}
          className="p-2 hover:bg-gray-200 rounded-lg transition-colors"
        >
          <ChevronLeft className="w-5 h-5 text-gray-600" />
        </button>
        
        <div className="mt-4">
          <Bot className="w-6 h-6 text-primary-500" />
        </div>
      </div>
    );
  }

  return (
    <div className="w-80 bg-gray-50 border-l border-gray-200 flex flex-col">
      {/* 头部 */}
      <div className="p-4 border-b border-gray-200">
        <div className="flex items-center justify-between">
          <div className="flex items-center space-x-2">
            <Bot className="w-6 h-6 text-primary-500" />
            <h2 className="text-lg font-semibold text-gray-900">AI 助手</h2>
          </div>
          <button
            onClick={onToggleCollapse}
            className="p-2 hover:bg-gray-200 rounded-lg transition-colors"
          >
            <ChevronRight className="w-5 h-5 text-gray-600" />
          </button>
        </div>
      </div>
      
      {/* AI 操作面板 */}
      <div className="flex-1 p-4">
        {currentDocument ? (
          <div className="space-y-4">
            <div>
              <h3 className="text-sm font-medium text-gray-700 mb-3">快速操作</h3>
              <div className="grid grid-cols-2 gap-2">
                <button
                  onClick={() => onAIOperation('expand')}
                  disabled={isProcessing}
                  className="p-3 bg-white border border-gray-200 rounded-lg hover:bg-gray-50 transition-colors disabled:opacity-50"
                >
                  <Sparkles className="w-5 h-5 text-blue-500 mx-auto mb-1" />
                  <span className="text-xs text-gray-600">扩写</span>
                </button>
                
                <button
                  onClick={() => onAIOperation('summarize')}
                  disabled={isProcessing}
                  className="p-3 bg-white border border-gray-200 rounded-lg hover:bg-gray-50 transition-colors disabled:opacity-50"
                >
                  <FileText className="w-5 h-5 text-green-500 mx-auto mb-1" />
                  <span className="text-xs text-gray-600">总结</span>
                </button>
                
                <button
                  onClick={() => onAIOperation('refine')}
                  disabled={isProcessing}
                  className="p-3 bg-white border border-gray-200 rounded-lg hover:bg-gray-50 transition-colors disabled:opacity-50"
                >
                  <Settings className="w-5 h-5 text-purple-500 mx-auto mb-1" />
                  <span className="text-xs text-gray-600">润色</span>
                </button>
                
                <button
                  onClick={() => onAIOperation('generate_title')}
                  disabled={isProcessing}
                  className="p-3 bg-white border border-gray-200 rounded-lg hover:bg-gray-50 transition-colors disabled:opacity-50"
                >
                  <FileText className="w-5 h-5 text-orange-500 mx-auto mb-1" />
                  <span className="text-xs text-gray-600">生成标题</span>
                </button>
              </div>
            </div>
            
            {selectedText && (
              <div>
                <h3 className="text-sm font-medium text-gray-700 mb-2">选中文本</h3>
                <div className="p-3 bg-white border border-gray-200 rounded-lg">
                  <p className="text-sm text-gray-600 line-clamp-3">{selectedText}</p>
                </div>
              </div>
            )}
            
            <div>
              <h3 className="text-sm font-medium text-gray-700 mb-2">文档统计</h3>
              <div className="bg-white border border-gray-200 rounded-lg p-3">
                <div className="flex justify-between text-sm">
                  <span className="text-gray-600">字数</span>
                  <span className="font-medium">{currentDocument.word_count}</span>
                </div>
                <div className="flex justify-between text-sm mt-1">
                  <span className="text-gray-600">节点数</span>
                  <span className="font-medium">{currentDocument.node_count}</span>
                </div>
                <div className="flex justify-between text-sm mt-1">
                  <span className="text-gray-600">最后更新</span>
                  <span className="font-medium">
                    {new Date(currentDocument.updated_at).toLocaleDateString()}
                  </span>
                </div>
              </div>
            </div>
          </div>
        ) : (
          <div className="flex flex-col items-center justify-center h-64 text-gray-500">
            <Bot className="w-12 h-12 mb-4" />
            <p className="text-sm">选择文档以使用 AI 助手</p>
          </div>
        )}
      </div>
    </div>
  );
};

// 主布局组件
const ThreeColumnLayout: React.FC = () => {
  const [documents, setDocuments] = useState<Document[]>([]);
  const [currentDocument, setCurrentDocument] = useState<Document | null>(null);
  const [sidebarCollapsed, setSidebarCollapsed] = useState(false);
  const [aiPanelCollapsed, setAiPanelCollapsed] = useState(false);
  const [hasUnsavedChanges, setHasUnsavedChanges] = useState(false);
  const editorRef = useRef<TiptapEditorRef>(null);

  // 加载文档列表
  const loadDocuments = useCallback(async () => {
    try {
      const docs = await documentApi.getDocuments();
      setDocuments(docs);
      if (docs.length > 0 && !currentDocument) {
        setCurrentDocument(docs[0]);
      }
    } catch (error) {
      console.error('加载文档失败:', error);
    }
  }, [currentDocument]);

  // 创建新文档
  const handleCreateDocument = useCallback(async () => {
    try {
      const newDoc: CreateDocumentRequest = {
        title: '新文档',
        content: '<h1>新文档</h1><p>开始编写你的内容...</p>',
        type: 'markdown'
      };
      
      const createdDoc = await documentApi.createDocument(newDoc);
      setDocuments(prev => [createdDoc, ...prev]);
      setCurrentDocument(createdDoc);
    } catch (error) {
      console.error('创建文档失败:', error);
    }
  }, []);

  // 选择文档
  const handleSelectDocument = useCallback((doc: Document) => {
    if (hasUnsavedChanges) {
      const confirmed = window.confirm('有未保存的更改，确定要切换文档吗？');
      if (!confirmed) return;
    }
    
    setCurrentDocument(doc);
    setHasUnsavedChanges(false);
  }, [hasUnsavedChanges]);

  // 保存文档
  const handleSaveDocument = useCallback(async () => {
    if (!currentDocument || !editorRef.current) return;
    
    try {
      const content = editorRef.current.getContent();
      const updatedDoc = await documentApi.updateDocument(currentDocument.id, {
        content
      });
      
      setCurrentDocument(updatedDoc);
      setDocuments(prev => prev.map(doc => 
        doc.id === updatedDoc.id ? updatedDoc : doc
      ));
      setHasUnsavedChanges(false);
    } catch (error) {
      console.error('保存文档失败:', error);
    }
  }, [currentDocument]);

  // 处理编辑器内容变化
  const handleEditorUpdate = useCallback((content: string) => {
    setHasUnsavedChanges(true);
  }, []);

  // 处理 AI 操作
  const handleAIOperation = useCallback(async (operation: string, nodeId?: string) => {
    if (!currentDocument) return;
    
    try {
      const request = {
        operation: operation as any,
        node_id: nodeId || 'root',
      };
      
      const response = await aiApi.performOperation(currentDocument.id, request);
      
      // 根据操作类型更新编辑器内容
      if (editorRef.current) {
        const currentContent = editorRef.current.getContent();
        editorRef.current.setContent(currentContent + response.result_content);
      }
    } catch (error) {
      console.error('AI 操作失败:', error);
    }
  }, [currentDocument]);

  // 初始化加载
  React.useEffect(() => {
    loadDocuments();
  }, [loadDocuments]);

  // 自动保存
  React.useEffect(() => {
    if (hasUnsavedChanges) {
      const timer = setTimeout(handleSaveDocument, 2000);
      return () => clearTimeout(timer);
    }
  }, [hasUnsavedChanges, handleSaveDocument]);

  return (
    <div className="h-screen flex bg-white">
      {/* 左侧文档库 */}
      <DocumentSidebar
        documents={documents}
        currentDocument={currentDocument}
        onSelectDocument={handleSelectDocument}
        onCreateDocument={handleCreateDocument}
        collapsed={sidebarCollapsed}
        onToggleCollapse={() => setSidebarCollapsed(!sidebarCollapsed)}
      />
      
      {/* 中间编辑器 */}
      <div className="flex-1 flex flex-col">
        {/* 头部工具栏 */}
        <div className="h-14 border-b border-gray-200 bg-white flex items-center justify-between px-6">
          <div className="flex items-center space-x-4">
            <h1 className="text-lg font-semibold text-gray-900">
              {currentDocument?.title || 'AI 文档编辑器'}
            </h1>
            {hasUnsavedChanges && (
              <span className="text-xs text-amber-600 bg-amber-100 px-2 py-1 rounded">
                未保存
              </span>
            )}
          </div>
          
          <div className="flex items-center space-x-2">
            <button
              onClick={handleSaveDocument}
              disabled={!hasUnsavedChanges}
              className="flex items-center space-x-2 px-3 py-1.5 bg-primary-500 text-white rounded-lg hover:bg-primary-600 transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
            >
              <Save className="w-4 h-4" />
              <span className="text-sm">保存</span>
            </button>
          </div>
        </div>
        
        {/* 编辑器内容 */}
        <div className="flex-1 overflow-hidden">
          <TiptapEditor
            ref={editorRef}
            document={currentDocument}
            onUpdate={handleEditorUpdate}
            className="h-full"
          />
        </div>
      </div>
      
      {/* 右侧 AI 助手 */}
      <AIAssistantPanel
        currentDocument={currentDocument}
        collapsed={aiPanelCollapsed}
        onToggleCollapse={() => setAiPanelCollapsed(!aiPanelCollapsed)}
        onAIOperation={handleAIOperation}
      />
    </div>
  );
};

export default ThreeColumnLayout;