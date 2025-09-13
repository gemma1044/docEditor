import { useState, useEffect } from 'react';

// 简单的测试组件
function App() {
  const [status, setStatus] = useState('Loading...');
  const [documents, setDocuments] = useState([]);

  useEffect(() => {
    console.log('App started');
    checkConnection();
  }, []);

  const checkConnection = async () => {
    try {
      console.log('Checking backend connection via proxy...');
      console.log('Current window location:', window.location.href);
      
      const response = await fetch('/api/health');
      if (response.ok) {
        const data = await response.json();
        setStatus('Backend connected: ' + data.status);
        console.log('Backend connected:', data);
        
        // 获取文档
        const docsResponse = await fetch('/api/documents/');
        if (docsResponse.ok) {
          const docs = await docsResponse.json();
          setDocuments(docs);
          console.log('Documents loaded:', docs.length);
        }
      } else {
        setStatus('Backend connection failed: ' + response.status);
        console.log('Response status:', response.status);
      }
    } catch (error: any) {
      console.error('Connection error:', error);
      setStatus('Connection error: ' + error.message);
    }
  };

  const createTestDocument = async () => {
    try {
      const response = await fetch('/api/documents/', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          title: '前端测试文档 ' + new Date().toLocaleTimeString(),
          content: '这是一个从前端界面创建的测试文档。'
        })
      });
      
      if (response.ok) {
        console.log('Document created');
        checkConnection(); // 刷新文档列表
      }
    } catch (error: any) {
      console.error('Create document error:', error);
    }
  };

  return (
    <div style={{ padding: '20px', fontFamily: 'Arial, sans-serif' }}>
      <h1>🚀 AI文档编辑器</h1>
      
      <div style={{ marginBottom: '20px', padding: '10px', backgroundColor: '#f0f0f0', borderRadius: '5px' }}>
        <strong>状态:</strong> {status}
      </div>

      <div style={{ marginBottom: '20px' }}>
        <button 
          onClick={createTestDocument}
          style={{ 
            padding: '10px 20px', 
            backgroundColor: '#007bff', 
            color: 'white', 
            border: 'none', 
            borderRadius: '5px',
            cursor: 'pointer'
          }}
        >
          创建测试文档
        </button>
        
        <button 
          onClick={checkConnection}
          style={{ 
            marginLeft: '10px',
            padding: '10px 20px', 
            backgroundColor: '#28a745', 
            color: 'white', 
            border: 'none', 
            borderRadius: '5px',
            cursor: 'pointer'
          }}
        >
          刷新状态
        </button>
      </div>

      <div>
        <h3>📚 文档列表 ({documents.length})</h3>
        {documents.length === 0 ? (
          <p>暂无文档</p>
        ) : (
          <ul style={{ listStyle: 'none', padding: 0 }}>
            {documents.map((doc: any) => (
              <li 
                key={doc.id} 
                style={{ 
                  padding: '10px', 
                  margin: '5px 0', 
                  backgroundColor: '#f8f9fa', 
                  borderRadius: '5px',
                  border: '1px solid #dee2e6'
                }}
              >
                <strong>{doc.title}</strong>
                <br />
                <small>
                  创建时间: {new Date(doc.created_at).toLocaleString()} | 
                  字数: {doc.word_count} | 
                  类型: {doc.type}
                </small>
                <div style={{ marginTop: '5px', fontSize: '14px', color: '#666' }}>
                  {doc.content.substring(0, 100)}...
                </div>
              </li>
            ))}
          </ul>
        )}
      </div>

      <div style={{ marginTop: '30px', fontSize: '12px', color: '#666' }}>
        <p>开发模式 - Frontend: localhost:5174 | Backend: localhost:8000</p>
      </div>
    </div>
  );
}

export default App;