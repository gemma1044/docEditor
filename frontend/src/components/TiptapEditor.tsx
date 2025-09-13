import React, { useEffect, useImperativeHandle, forwardRef } from 'react';
import { useEditor, EditorContent } from '@tiptap/react';
import StarterKit from '@tiptap/starter-kit';
// 内联类型定义
interface DocumentType {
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

interface TiptapEditorProps {
  document: DocumentType | null;
  onUpdate?: (content: string) => void;
  editable?: boolean;
  className?: string;
}

export interface TiptapEditorRef {
  getContent: () => string;
  setContent: (content: string) => void;
  focus: () => void;
  getSelection: () => any;
}

const TiptapEditor = forwardRef<TiptapEditorRef, TiptapEditorProps>(({
  document,
  onUpdate,
  editable = true,
  className = ''
}, ref) => {
  const editor = useEditor({
    extensions: [
      StarterKit.configure({
        heading: {
          levels: [1, 2, 3, 4, 5, 6],
        },
        bulletList: {
          keepMarks: true,
          keepAttributes: false,
        },
        orderedList: {
          keepMarks: true,
          keepAttributes: false,
        },
      }),
    ],
    content: document?.content || '',
    editable,
    onUpdate: ({ editor }) => {
      const content = editor.getHTML();
      onUpdate?.(content);
    },
    editorProps: {
      attributes: {
        class: 'prose prose-lg max-w-none focus:outline-none min-h-96 p-6',
      },
    },
    immediatelyRender: false,
  });

  // 暴露方法给父组件
  useImperativeHandle(ref, () => ({
    getContent: () => editor?.getHTML() || '',
    setContent: (content: string) => {
      editor?.commands.setContent(content);
    },
    focus: () => {
      editor?.commands.focus();
    },
    getSelection: () => {
      return editor?.state.selection;
    },
  }), [editor]);

  // 当文档变化时更新编辑器内容
  useEffect(() => {
    if (document && editor && editor.getHTML() !== document.content) {
      editor.commands.setContent(document.content);
    }
  }, [document, editor]);

  // 更新可编辑状态
  useEffect(() => {
    if (editor) {
      editor.setEditable(editable);
    }
  }, [editable, editor]);

  if (!editor) {
    return (
      <div className={`flex items-center justify-center h-96 ${className}`}>
        <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-primary-500"></div>
      </div>
    );
  }

  return (
    <div className={`tiptap-editor ${className}`}>
      {/* 工具栏 */}
      {editable && (
        <div className="border-b border-gray-200 p-3 flex items-center space-x-2 bg-gray-50">
          <button
            onClick={() => editor.chain().focus().toggleBold().run()}
            className={`px-3 py-1 rounded text-sm font-medium transition-colors ${
              editor.isActive('bold')
                ? 'bg-primary-500 text-white'
                : 'bg-white text-gray-700 hover:bg-gray-100'
            }`}
          >
            粗体
          </button>
          
          <button
            onClick={() => editor.chain().focus().toggleItalic().run()}
            className={`px-3 py-1 rounded text-sm font-medium transition-colors ${
              editor.isActive('italic')
                ? 'bg-primary-500 text-white'
                : 'bg-white text-gray-700 hover:bg-gray-100'
            }`}
          >
            斜体
          </button>
          
          <div className="w-px h-6 bg-gray-300"></div>
          
          {[1, 2, 3].map((level) => (
            <button
              key={level}
              onClick={() => editor.chain().focus().toggleHeading({ level: level as any }).run()}
              className={`px-3 py-1 rounded text-sm font-medium transition-colors ${
                editor.isActive('heading', { level })
                  ? 'bg-primary-500 text-white'
                  : 'bg-white text-gray-700 hover:bg-gray-100'
              }`}
            >
              H{level}
            </button>
          ))}
          
          <div className="w-px h-6 bg-gray-300"></div>
          
          <button
            onClick={() => editor.chain().focus().toggleBulletList().run()}
            className={`px-3 py-1 rounded text-sm font-medium transition-colors ${
              editor.isActive('bulletList')
                ? 'bg-primary-500 text-white'
                : 'bg-white text-gray-700 hover:bg-gray-100'
            }`}
          >
            • 列表
          </button>
          
          <button
            onClick={() => editor.chain().focus().toggleOrderedList().run()}
            className={`px-3 py-1 rounded text-sm font-medium transition-colors ${
              editor.isActive('orderedList')
                ? 'bg-primary-500 text-white'
                : 'bg-white text-gray-700 hover:bg-gray-100'
            }`}
          >
            1. 列表
          </button>
          
          <button
            onClick={() => editor.chain().focus().toggleBlockquote().run()}
            className={`px-3 py-1 rounded text-sm font-medium transition-colors ${
              editor.isActive('blockquote')
                ? 'bg-primary-500 text-white'
                : 'bg-white text-gray-700 hover:bg-gray-100'
            }`}
          >
            引用
          </button>
          
          <button
            onClick={() => editor.chain().focus().toggleCodeBlock().run()}
            className={`px-3 py-1 rounded text-sm font-medium transition-colors ${
              editor.isActive('codeBlock')
                ? 'bg-primary-500 text-white'
                : 'bg-white text-gray-700 hover:bg-gray-100'
            }`}
          >
            代码
          </button>
        </div>
      )}
      
      {/* 编辑器内容 */}
      <div className="min-h-96 bg-white">
        <EditorContent editor={editor} />
      </div>
    </div>
  );
});

TiptapEditor.displayName = 'TiptapEditor';

export default TiptapEditor;