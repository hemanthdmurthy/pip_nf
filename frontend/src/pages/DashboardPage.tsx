import { useEffect, useState } from 'react';
import { Navbar } from '../components/layout/Navbar';
import apiClient from '../api/client';
import { Target, TrendingUp, Flame, CheckCircle, BarChart3, Building2 } from 'lucide-react';
import { Card, CardHeader, CardTitle, CardContent } from '../components/ui/card';

interface DashboardData {
  overall_readiness_score: number;
  company_readiness: { company_name: string; readiness_score: number; probability: string }[];
  topic_mastery: { topic_name: string; mastery_percentage: number }[];
  coding_streak_days: number;
  performance_graph: { date: string; score: number }[];
  activity_heatmap: { date: string; count: number }[];
  total_solved: number;
  easy_solved: number;
  medium_solved: number;
  hard_solved: number;
  accuracy: number;
}

export default function DashboardPage() {
  const [data, setData] = useState<DashboardData | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchDashboard = async () => {
      try {
        const response = await apiClient.get('/analytics/dashboard');
        setData(response.data);
      } catch (err) {
        console.error("Failed to load dashboard data");
      } finally {
        setLoading(false);
      }
    };
    fetchDashboard();
  }, []);

  if (loading) {
    return <div className="min-h-screen bg-slate-950 flex items-center justify-center text-slate-300">Loading placement analytics...</div>;
  }

  if (!data) {
    return <div className="min-h-screen bg-slate-950 flex items-center justify-center text-red-400">Failed to load analytics engine.</div>;
  }

  // Generate 60 days heatmap array
  const today = new Date();
  const heatmapCells = Array.from({ length: 60 }).map((_, i) => {
    const d = new Date(today);
    d.setDate(d.getDate() - (59 - i));
    const dateStr = d.toISOString().split('T')[0];
    const found = data.activity_heatmap.find(h => h.date === dateStr);
    return { date: dateStr, count: found ? found.count : 0 };
  });

  return (
    <div className="min-h-screen bg-slate-950 flex flex-col font-sans">
      <Navbar />
      
      <main className="flex-1 max-w-7xl w-full mx-auto p-6 flex flex-col gap-6">
        <div className="flex items-center justify-between">
          <div>
            <h1 className="text-2xl font-bold text-slate-100">Placement Analytics Engine</h1>
            <p className="text-sm text-slate-400">Track your target readiness and algorithmic mastery.</p>
          </div>
          <div className="flex items-center gap-4">
            <div className="px-4 py-2 bg-emerald-950/30 border border-emerald-900/50 rounded-xl flex items-center gap-2">
              <Target className="w-5 h-5 text-emerald-400" />
              <div className="flex flex-col">
                <span className="text-[10px] text-emerald-500 uppercase font-bold tracking-wider">Overall Readiness</span>
                <span className="text-xl font-bold text-slate-100 leading-none">{data.overall_readiness_score}%</span>
              </div>
            </div>
            <div className="px-4 py-2 bg-amber-950/30 border border-amber-900/50 rounded-xl flex items-center gap-2">
              <Flame className="w-5 h-5 text-amber-400" />
              <div className="flex flex-col">
                <span className="text-[10px] text-amber-500 uppercase font-bold tracking-wider">Active Streak</span>
                <span className="text-xl font-bold text-slate-100 leading-none">{data.coding_streak_days} Days</span>
              </div>
            </div>
          </div>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
          {/* Solving Stats Card */}
          <Card className="bg-slate-900/40 border-slate-800">
            <CardHeader className="pb-2">
              <CardTitle className="text-sm font-semibold flex items-center gap-2 text-slate-300">
                <CheckCircle className="w-4 h-4 text-violet-400" /> Problems Solved
              </CardTitle>
            </CardHeader>
            <CardContent>
              <div className="text-3xl font-black text-slate-100 mb-4">{data.total_solved}</div>
              <div className="flex justify-between items-center text-xs mb-2">
                <span className="text-emerald-400">Easy ({data.easy_solved})</span>
                <span className="text-amber-400">Medium ({data.medium_solved})</span>
                <span className="text-rose-400">Hard ({data.hard_solved})</span>
              </div>
              <div className="w-full h-2 bg-slate-800 rounded-full flex overflow-hidden">
                <div style={{ width: `${(data.easy_solved/Math.max(1, data.total_solved))*100}%` }} className="h-full bg-emerald-500" />
                <div style={{ width: `${(data.medium_solved/Math.max(1, data.total_solved))*100}%` }} className="h-full bg-amber-500" />
                <div style={{ width: `${(data.hard_solved/Math.max(1, data.total_solved))*100}%` }} className="h-full bg-rose-500" />
              </div>
              <div className="mt-4 text-xs text-slate-400 flex justify-between">
                <span>Submission Accuracy</span>
                <span className="font-bold text-slate-200">{data.accuracy}%</span>
              </div>
            </CardContent>
          </Card>

          {/* Company Readiness Card */}
          <Card className="bg-slate-900/40 border-slate-800 md:col-span-2">
            <CardHeader className="pb-2">
              <CardTitle className="text-sm font-semibold flex items-center gap-2 text-slate-300">
                <Building2 className="w-4 h-4 text-blue-400" /> Target Company Probability
              </CardTitle>
            </CardHeader>
            <CardContent>
              <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
                {data.company_readiness.map(company => (
                  <div key={company.company_name} className="p-3 rounded-xl bg-slate-950/50 border border-slate-800">
                    <div className="flex justify-between items-center mb-2">
                      <span className="font-bold text-slate-200">{company.company_name}</span>
                      <span className={`text-[10px] px-1.5 py-0.5 rounded font-bold ${
                        company.probability === 'High' ? 'bg-emerald-900/30 text-emerald-400' :
                        company.probability === 'Medium' ? 'bg-amber-900/30 text-amber-400' :
                        'bg-rose-900/30 text-rose-400'
                      }`}>{company.probability}</span>
                    </div>
                    <div className="flex items-center gap-3">
                      <div className="flex-1 h-1.5 bg-slate-800 rounded-full overflow-hidden">
                        <div style={{ width: `${company.readiness_score}%` }} className={`h-full ${
                          company.readiness_score >= 80 ? 'bg-emerald-500' : company.readiness_score >= 50 ? 'bg-amber-500' : 'bg-rose-500'
                        }`} />
                      </div>
                      <span className="text-xs font-bold text-slate-300">{company.readiness_score}%</span>
                    </div>
                  </div>
                ))}
              </div>
            </CardContent>
          </Card>

          {/* Topic Mastery Matrix */}
          <Card className="bg-slate-900/40 border-slate-800 md:col-span-2">
            <CardHeader className="pb-2">
              <CardTitle className="text-sm font-semibold flex items-center gap-2 text-slate-300">
                <BarChart3 className="w-4 h-4 text-pink-400" /> Structural Mastery Matrix
              </CardTitle>
            </CardHeader>
            <CardContent>
              <div className="grid grid-cols-2 gap-x-6 gap-y-4">
                {data.topic_mastery.map(topic => (
                  <div key={topic.topic_name} className="flex flex-col gap-1">
                    <div className="flex justify-between text-xs">
                      <span className="text-slate-300">{topic.topic_name}</span>
                      <span className="text-slate-400 font-mono">{topic.mastery_percentage}%</span>
                    </div>
                    <div className="w-full h-1 bg-slate-800 rounded-full overflow-hidden">
                      <div style={{ width: `${topic.mastery_percentage}%` }} className="h-full bg-indigo-500" />
                    </div>
                  </div>
                ))}
                {data.topic_mastery.length === 0 && <span className="text-slate-500 text-sm">No topic data available yet.</span>}
              </div>
            </CardContent>
          </Card>

          {/* Activity Heatmap */}
          <Card className="bg-slate-900/40 border-slate-800">
            <CardHeader className="pb-2">
              <CardTitle className="text-sm font-semibold flex items-center gap-2 text-slate-300">
                <TrendingUp className="w-4 h-4 text-orange-400" /> 60-Day Activity Heatmap
              </CardTitle>
            </CardHeader>
            <CardContent>
              <div className="flex flex-wrap gap-1.5 justify-start content-start">
                {heatmapCells.map((cell, idx) => (
                  <div 
                    key={idx} 
                    title={`${cell.date}: ${cell.count} submissions`}
                    className={`w-3.5 h-3.5 rounded-sm ${
                      cell.count === 0 ? 'bg-slate-800/50' :
                      cell.count < 3 ? 'bg-emerald-900' :
                      cell.count < 5 ? 'bg-emerald-700' :
                      'bg-emerald-500'
                    }`} 
                  />
                ))}
              </div>
            </CardContent>
          </Card>
        </div>
      </main>
    </div>
  );
}
