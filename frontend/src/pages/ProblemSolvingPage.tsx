import { useEffect, useState } from 'react';
import { useParams } from 'react-router-dom';
import Workspace from '../components/workspace/Workspace';
import apiClient from '../api/client';
import { Navbar } from '../components/layout/Navbar';

interface ProblemDetails {
  id: string;
  title: string;
  difficulty: string;
  statement: string;
  examples: string;
  solution_template: string;
}

const ProblemSolvingPage = () => {
  const { id } = useParams<{ id: string }>();
  const [problem, setProblem] = useState<ProblemDetails | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    const fetchProblem = async () => {
      try {
        const response = await apiClient.get(`/problems/${id}`);
        setProblem(response.data);
      } catch (err: any) {
        setError(err.response?.data?.detail || "Failed to load problem details");
      } finally {
        setLoading(false);
      }
    };
    if (id) {
      fetchProblem();
    }
  }, [id]);

  if (loading) {
    return <div className="min-h-screen bg-slate-950 flex items-center justify-center text-slate-300">Loading workspace...</div>;
  }

  if (error || !problem) {
    return <div className="min-h-screen bg-slate-950 flex items-center justify-center text-red-400 text-xl font-semibold">Error: {error || "Problem not found"}</div>;
  }

  return (
    <div className="min-h-screen bg-slate-950 flex flex-col overflow-hidden">
      <Navbar />
      
      {/* Header bar indicating current problem */}
      <div className="bg-slate-900 border-b border-slate-800 px-6 py-3 flex items-center shrink-0">
        <h1 className="text-xl font-semibold text-slate-200 mr-4">{problem.title}</h1>
        <span className={`px-2 py-0.5 rounded text-xs font-medium ${
          problem.difficulty === 'Easy' ? 'bg-emerald-900/40 text-emerald-400 border border-emerald-800/50' : 
          problem.difficulty === 'Medium' ? 'bg-amber-900/40 text-amber-400 border border-amber-800/50' : 
          'bg-rose-900/40 text-rose-400 border border-rose-800/50'
        }`}>
          {problem.difficulty}
        </span>
      </div>

      <Workspace 
        problemId={problem.id}
        statement={problem.statement}
        examples={problem.examples || ""}
        solutionTemplate={problem.solution_template || ""}
      />
    </div>
  );
};

export default ProblemSolvingPage;
