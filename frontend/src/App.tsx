import React, { useState, useEffect } from 'react';
import './index.css';

function App() {
  const [documents, setDocuments] = useState<any[]>([]);
  const [currentDoc, setCurrentDoc] = useState<any>(null);
  const [status, setStatus] = useState('连接中...');

  useEffect(() => {
    loadDocuments();
  }, []);

  const loadDocuments = async () => {
    try {
      const response = await fetch('/api/documents/');
      if (response.ok) {
        const docs = await response.json();
        setDocuments(docs);
        setStatus('连接成功');
        if (docs.length > 0) {
          setCurrentDoc(docs[0]);
        }
      } else {
        setStatus('连接失败');
      }
    } catch (error) {
      setStatus('连接错误');
      console.error('Error:', error);
    }
  };

  const createDocument = async () => {
    try {
      const response = await fetch('/api/documents/', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          title: '新文档 ' + new Date().toLocaleTimeString(),
          content: '<h1>新文档</h1><p>开始编写你的内容...</p>',
          type: 'html'
        })
      });
      if (response.ok) {
        loadDocuments();
      }
    } catch (error) {
      console.error('Create error:', error);
    }
  };

  return (
    <div className="h-screen flex bg-white">
      {/* 左侧文档库 */}
      <div className="w-80 bg-gray-50 border-r border-gray-200 flex flex-col">
        <div className="p-4 border-b border-gray-200">
          <div className="flex items-center justify-between mb-4">
            <h2 className="text-lg font-semibold text-gray-900">📚 文档库</h2>
            <button
              onClick={createDocument}
              className="px-3 py-1.5 bg-blue-500 text-white rounded-lg hover:bg-blue-600 transition-colors"
            >
              + 新建
            </button>
          </div>
          <div className="text-sm text-gray-600">状态: {status}</div>
        </div>
        
        <div className="flex-1 overflow-y-auto p-4">
          {documents.length === 0 ? (
            <div className="text-center text-gray-500 mt-8">
              <p>暂无文档</p>
              <p className="text-sm mt-2">点击"新建"创建第一个文档</p>
            </div>
          ) : (
            <div className="space-y-2">
              {documents.map((doc: any) => (
                <div
                  key={doc.id}
                  onClick={() => setCurrentDoc(doc)}
                  className={`p-3 rounded-lg cursor-pointer transition-colors ${
                    currentDoc?.id === doc.id
                      ? 'bg-blue-100 border border-blue-200'
                      : 'bg-white hover:bg-gray-100 border border-gray-200'
                  }`}
                >
                  <h3 className="font-medium text-gray-900 truncate">{doc.title}</h3>
                  <p className="text-sm text-gray-500 mt-1">
                    {new Date(doc.updated_at).toLocaleDateString()} • {doc.word_count} 字
                  </p>
                </div>
              ))}
            </div>
          )}
        </div>
      </div>
      
      {/* 中间编辑器 */}
      <div className="flex-1 flex flex-col">
        <div className="h-14 border-b border-gray-200 bg-white flex items-center justify-between px-6">
          <h1 className="text-lg font-semibold text-gray-900">
            {currentDoc ? currentDoc.title : 'AI 文档编辑器'}
          </h1>
          <div className="flex items-center space-x-2">
            <span className="text-sm text-gray-500">
              {currentDoc ? `${currentDoc.word_count} 字` : '选择文档开始编辑'}
            </span>
          </div>
        </div>
        
        <div className="flex-1 p-6 bg-white overflow-y-auto">
          {currentDoc ? (
            <div className="max-w-4xl mx-auto">
              <div 
                className="prose prose-lg max-w-none"
                dangerouslySetInnerHTML={{ __html: currentDoc.content }}
              />
            </div>
          ) : (
            <div className="flex items-center justify-center h-full text-gray-500">
              <div className="text-center">
                <div className="text-6xl mb-4">📝</div>
                <h2 className="text-xl font-medium mb-2">欢迎使用 AI 文档编辑器</h2>
                <p>从左侧选择文档开始编辑，或创建新文档</p>
              </div>
            </div>
          )}
        </div>
      </div>
      
      {/* 右侧AI助手 */}
      <div className="w-80 bg-gray-50 border-l border-gray-200 flex flex-col">
        <div className="p-4 border-b border-gray-200">
          <div className="flex items-center space-x-2">
            <div className="text-2xl">🤖</div>
            <h2 className="text-lg font-semibold text-gray-900">AI 助手</h2>
          </div>
        </div>
        
        <div className="flex-1 p-4">
          {currentDoc ? (
            <div className="space-y-4">
              <div>
                <h3 className="text-sm font-medium text-gray-700 mb-3">快速操作</h3>
                <div className="grid grid-cols-2 gap-2">
                  <button className="p-3 bg-white border border-gray-200 rounded-lg hover:bg-gray-50 transition-colors">
                    <div className="text-blue-500 text-xl mb-1">✨</div>
                    <span className="text-xs text-gray-600">扩写</span>
                  </button>
                  <button className="p-3 bg-white border border-gray-200 rounded-lg hover:bg-gray-50 transition-colors">
                    <div className="text-green-500 text-xl mb-1">📄</div>
                    <span className="text-xs text-gray-600">总结</span>
                  </button>
                  <button className="p-3 bg-white border border-gray-200 rounded-lg hover:bg-gray-50 transition-colors">
                    <div className="text-purple-500 text-xl mb-1">⚙️</div>
                    <span className="text-xs text-gray-600">润色</span>
                  </button>
                  <button className="p-3 bg-white border border-gray-200 rounded-lg hover:bg-gray-50 transition-colors">
                    <div className="text-orange-500 text-xl mb-1">🏷️</div>
                    <span className="text-xs text-gray-600">生成标题</span>
                  </button>
                </div>
              </div>
              
              <div>
                <h3 className="text-sm font-medium text-gray-700 mb-2">文档统计</h3>
                <div className="bg-white border border-gray-200 rounded-lg p-3 space-y-2">
                  <div className="flex justify-between text-sm">
                    <span className="text-gray-600">字数</span>
                    <span className="font-medium">{currentDoc.word_count}</span>
                  </div>
                  <div className="flex justify-between text-sm">
                    <span className="text-gray-600">类型</span>
                    <span className="font-medium">{currentDoc.type}</span>
                  </div>
                  <div className="flex justify-between text-sm">
                    <span className="text-gray-600">最后更新</span>
                    <span className="font-medium">
                      {new Date(currentDoc.updated_at).toLocaleDateString()}
                    </span>
                  </div>
                </div>
              </div>
            </div>
          ) : (
            <div className="flex flex-col items-center justify-center h-64 text-gray-500">
              <div className="text-4xl mb-4">🤖</div>
              <p className="text-sm text-center">选择文档以使用 AI 助手</p>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}

export default App;