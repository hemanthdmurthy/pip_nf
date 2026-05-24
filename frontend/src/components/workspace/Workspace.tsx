import React, { useState } from 'react';
import CodeEditor from './CodeEditor';
import apiClient from '../../api/client';
import { Play, Send, Terminal, BrainCircuit, Lightbulb, Workflow, Zap, Activity } from 'lucide-react';
import { Button } from '../ui/button';

interface WorkspaceProps {
  problemId: string;
  statement: string;
  examples: string; // JSON string or plain text
  solutionTemplate: string;
}

const LANGUAGE_MAP: Record<string, number> = {
  python: 71,
  cpp: 54,
  java: 62,
  javascript: 63,
};

const Workspace: React.FC<WorkspaceProps> = ({ problemId, statement, examples, solutionTemplate }) => {
  const [language, setLanguage] = useState<string>('python');
  const [code, setCode] = useState<string>(solutionTemplate || '# Write your solution here\n');
  const [output, setOutput] = useState<any>(null);
  const [isExecuting, setIsExecuting] = useState(false);
  const [hint, setHint] = useState<{ type: string, message: string } | null>(null);
  const [isGettingHint, setIsGettingHint] = useState(false);

  const askMentor = async (hintType: string) => {
    setIsGettingHint(true);
    setHint(null);
    try {
      const response = await apiClient.post('/hints/generate', {
        problem_id: problemId,
        source_code: code,
        language: language,
        hint_type: hintType
      });
      setHint({ type: response.data.hint_type, message: response.data.message });
    } catch (err: any) {
      setHint({ type: 'error', message: 'Failed to connect to AI Mentor.' });
    } finally {
      setIsGettingHint(false);
    }
  };

  const handleExecute = async (isSubmit: boolean) => {
    setIsExecuting(true);
    try {
      const response = await apiClient.post('/submissions/execute', {
        problem_id: problemId,
        language_id: LANGUAGE_MAP[language],
        source_code: code,
        is_submit: isSubmit
      });
      setOutput(response.data);
    } catch (err: any) {
      setOutput({
        status: 'Error',
        stderr: err.response?.data?.detail || 'Failed to connect to execution server.',
      });
    } finally {
      setIsExecuting(false);
    }
  };

  return (
    <div className="flex h-[calc(100vh-4rem)] w-full bg-slate-950 text-slate-200">
      {/* Left Panel: Problem Statement */}
      <div className="w-1/3 p-6 overflow-y-auto border-r border-slate-800 bg-slate-900/50">
        <h2 className="text-2xl font-bold mb-4 text-white">Problem Statement</h2>
        <div className="prose prose-invert prose-slate max-w-none mb-8">
          <p className="whitespace-pre-wrap text-slate-300 leading-relaxed">{statement}</p>
        </div>
        
        {examples && (
          <div className="mt-8">
            <h3 className="text-lg font-semibold mb-3 text-slate-200">Examples:</h3>
            <pre className="bg-slate-950 p-4 rounded-lg border border-slate-800 text-sm overflow-x-auto text-emerald-400">
              {examples}
            </pre>
          </div>
        )}
      </div>

      {/* Right Panel: Editor and Output */}
      <div className="w-2/3 flex flex-col">
        {/* Editor Toolbar */}
        <div className="flex items-center justify-between p-3 border-b border-slate-800 bg-slate-900">
          <select 
            className="bg-slate-800 text-slate-200 border border-slate-700 rounded-md px-3 py-1.5 text-sm focus:outline-none focus:ring-2 focus:ring-emerald-500"
            value={language}
            onChange={(e) => setLanguage(e.target.value)}
          >
            <option value="python">Python 3</option>
            <option value="cpp">C++</option>
            <option value="java">Java</option>
            <option value="javascript">JavaScript</option>
          </select>
          
          <div className="flex space-x-3">
            <Button 
              variant="outline" 
              className="bg-slate-800 border-slate-700 hover:bg-slate-700 text-slate-200"
              onClick={() => handleExecute(false)}
              disabled={isExecuting}
            >
              <Play className="w-4 h-4 mr-2 text-emerald-400" />
              Run Code
            </Button>
            <Button 
              className="bg-emerald-600 hover:bg-emerald-500 text-white font-medium"
              onClick={() => handleExecute(true)}
              disabled={isExecuting}
            >
              <Send className="w-4 h-4 mr-2" />
              Submit
            </Button>
          </div>
        </div>

        {/* Monaco Editor */}
        <div className="flex-1 overflow-hidden relative">
          <CodeEditor 
            language={language}
            initialCode={code}
            onChange={(val) => setCode(val || '')}
          />
        </div>

        {/* Output Console */}
        <div className="h-64 border-t border-slate-800 bg-slate-950 flex flex-col shrink-0">
          <div className="px-4 py-2 border-b border-slate-800 flex items-center bg-slate-900 text-slate-300 text-sm font-medium">
            <Terminal className="w-4 h-4 mr-2" />
            Execution Console
          </div>
          <div className="p-4 overflow-y-auto font-mono text-sm flex-1">
            {/* AI Mentor Panel */}
            <div className="mb-4 flex flex-wrap gap-2">
              <span className="text-xs text-slate-500 font-sans flex items-center mr-2">
                <BrainCircuit className="w-3 h-3 mr-1 text-violet-400" /> AI Mentor:
              </span>
              <button onClick={() => askMentor('step')} disabled={isGettingHint} className="px-2 py-1 bg-violet-900/30 text-violet-300 hover:bg-violet-800/40 rounded border border-violet-800/50 text-xs flex items-center transition-all disabled:opacity-50">
                <Lightbulb className="w-3 h-3 mr-1" /> Next Step
              </button>
              <button onClick={() => askMentor('pattern')} disabled={isGettingHint} className="px-2 py-1 bg-indigo-900/30 text-indigo-300 hover:bg-indigo-800/40 rounded border border-indigo-800/50 text-xs flex items-center transition-all disabled:opacity-50">
                <Workflow className="w-3 h-3 mr-1" /> Pattern Analysis
              </button>
              <button onClick={() => askMentor('optimization')} disabled={isGettingHint} className="px-2 py-1 bg-pink-900/30 text-pink-300 hover:bg-pink-800/40 rounded border border-pink-800/50 text-xs flex items-center transition-all disabled:opacity-50">
                <Zap className="w-3 h-3 mr-1" /> Optimize
              </button>
              <button onClick={() => askMentor('complexity')} disabled={isGettingHint} className="px-2 py-1 bg-amber-900/30 text-amber-300 hover:bg-amber-800/40 rounded border border-amber-800/50 text-xs flex items-center transition-all disabled:opacity-50">
                <Activity className="w-3 h-3 mr-1" /> Big O Match
              </button>
            </div>

            {isGettingHint && (
              <div className="flex items-center text-violet-400 animate-pulse text-xs mb-4 p-2 bg-violet-950/20 border border-violet-900/30 rounded">
                <BrainCircuit className="w-4 h-4 mr-2" /> Analyzing code context...
              </div>
            )}

            {hint && !isGettingHint && (
              <div className="mb-4 p-3 rounded border bg-slate-900 border-violet-500/30 text-slate-300 font-sans text-sm shadow-[inset_0_0_15px_rgba(139,92,246,0.05)]">
                <div className="flex items-center gap-2 mb-2 text-violet-400 font-semibold text-xs uppercase tracking-wider">
                  <BrainCircuit className="w-4 h-4" /> 
                  {hint.type === 'error' ? 'System Notice' : `${hint.type} Guidance`}
                </div>
                <p className="leading-relaxed">{hint.message}</p>
              </div>
            )}

            <div className="border-t border-slate-800/50 pt-3 mt-2">
              {!output && !isExecuting && (
                <span className="text-slate-500 italic">Click Run or Submit to see execution output...</span>
              )}
            
            {isExecuting && (
              <div className="flex items-center text-emerald-400 animate-pulse">
                <span className="mr-2">⚡</span> Executing on sandboxed environment...
              </div>
            )}

            {output && !isExecuting && (
              <div className="space-y-3">
                <div className={`font-semibold px-2 py-1 inline-block rounded ${
                  output.status === 'Accepted' ? 'bg-emerald-900/50 text-emerald-400 border border-emerald-800' : 'bg-red-900/50 text-red-400 border border-red-800'
                }`}>
                  Status: {output.status}
                </div>
                
                {output.time !== null && (
                  <div className="text-slate-400 text-xs flex space-x-4">
                    <span>Runtime: {output.time}s</span>
                    <span>Memory: {output.memory}MB</span>
                  </div>
                )}

                {output.compile_output && (
                  <div>
                    <h4 className="text-red-400 mb-1">Compilation Output:</h4>
                    <pre className="text-red-300 whitespace-pre-wrap bg-red-950/30 p-2 rounded border border-red-900/50">{output.compile_output}</pre>
                  </div>
                )}
                
                {output.stderr && (
                  <div>
                    <h4 className="text-red-400 mb-1">Standard Error:</h4>
                    <pre className="text-red-300 whitespace-pre-wrap bg-red-950/30 p-2 rounded border border-red-900/50">{output.stderr}</pre>
                  </div>
                )}

                {output.stdout && (
                  <div>
                    <h4 className="text-slate-300 mb-1">Standard Output:</h4>
                    <pre className="text-emerald-300 whitespace-pre-wrap bg-slate-900 p-3 rounded border border-slate-800">{output.stdout}</pre>
                  </div>
                )}
              </div>
            )}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default Workspace;
