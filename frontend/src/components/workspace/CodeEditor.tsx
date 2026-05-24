import React from 'react';
import Editor from '@monaco-editor/react';

interface CodeEditorProps {
  language: string;
  initialCode: string;
  onChange: (value: string | undefined) => void;
}

const CodeEditor: React.FC<CodeEditorProps> = ({ language, initialCode, onChange }) => {
  return (
    <div className="h-full w-full rounded-md overflow-hidden border border-slate-700 bg-[#1e1e1e]">
      <Editor
        height="100%"
        theme="vs-dark"
        language={language}
        value={initialCode}
        onChange={onChange}
        options={{
          minimap: { enabled: false },
          fontSize: 14,
          lineNumbers: 'on',
          scrollBeyondLastLine: false,
          automaticLayout: true,
          padding: { top: 16, bottom: 16 },
        }}
        loading={<div className="flex justify-center items-center h-full text-slate-400">Loading editor...</div>}
      />
    </div>
  );
};

export default CodeEditor;
