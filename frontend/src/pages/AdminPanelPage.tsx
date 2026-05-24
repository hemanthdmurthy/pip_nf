import { useEffect, useState } from 'react';
import { Navbar } from '../components/layout/Navbar';
import apiClient from '../api/client';
import { Users, Building2, BrainCircuit, Activity, Trash2, ShieldAlert } from 'lucide-react';
import { Card, CardHeader, CardTitle, CardContent } from '../components/ui/card';
import { Button } from '../components/ui/button';

interface SystemStats {
  total_users: number;
  total_companies: number;
  total_problems: number;
  total_submissions: number;
}

export default function AdminPanelPage() {
  const [stats, setStats] = useState<SystemStats | null>(null);
  const [loading, setLoading] = useState(true);
  const [aiTuningMsg, setAiTuningMsg] = useState("");

  const fetchStats = async () => {
    try {
      const res = await apiClient.get('/admin/stats');
      setStats(res.data);
    } catch (err) {
      console.error("Failed to load admin stats");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchStats();
  }, []);

  const handleTuneAI = async () => {
    setAiTuningMsg("Tuning AI parameters...");
    try {
      const res = await apiClient.post('/admin/ai-tune', { difficulty_scaling_factor: 1.5 });
      setAiTuningMsg(res.data.message);
      setTimeout(() => setAiTuningMsg(""), 3000);
    } catch (err) {
      setAiTuningMsg("Failed to tune AI parameters.");
    }
  };

  const handlePurgeUser = async () => {
    const userId = prompt("Enter User UUID to purge:");
    if (!userId) return;
    try {
      await apiClient.delete(`/admin/users/${userId}`);
      alert("User successfully purged.");
      fetchStats();
    } catch (err: any) {
      alert(err.response?.data?.detail || "Failed to purge user.");
    }
  };

  if (loading) return <div className="min-h-screen bg-slate-950 flex items-center justify-center text-slate-300">Loading admin terminal...</div>;

  return (
    <div className="min-h-screen bg-slate-950 flex flex-col font-sans">
      <Navbar />
      
      <main className="flex-1 max-w-7xl w-full mx-auto p-6 flex flex-col gap-6">
        <div>
          <h1 className="text-2xl font-bold text-red-500 flex items-center gap-2">
            <ShieldAlert className="w-6 h-6" /> System Administration
          </h1>
          <p className="text-sm text-slate-400">Master control panel for platform operations and ML models.</p>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
          <Card className="bg-slate-900/40 border-slate-800">
            <CardContent className="p-4 flex flex-col">
              <span className="text-xs text-slate-500 uppercase font-bold tracking-wider mb-2 flex items-center gap-2"><Users className="w-4 h-4 text-blue-400" /> Users</span>
              <span className="text-2xl font-black text-slate-100">{stats?.total_users || 0}</span>
            </CardContent>
          </Card>
          <Card className="bg-slate-900/40 border-slate-800">
            <CardContent className="p-4 flex flex-col">
              <span className="text-xs text-slate-500 uppercase font-bold tracking-wider mb-2 flex items-center gap-2"><Building2 className="w-4 h-4 text-amber-400" /> Companies</span>
              <span className="text-2xl font-black text-slate-100">{stats?.total_companies || 0}</span>
            </CardContent>
          </Card>
          <Card className="bg-slate-900/40 border-slate-800">
            <CardContent className="p-4 flex flex-col">
              <span className="text-xs text-slate-500 uppercase font-bold tracking-wider mb-2 flex items-center gap-2"><Activity className="w-4 h-4 text-emerald-400" /> Submissions</span>
              <span className="text-2xl font-black text-slate-100">{stats?.total_submissions || 0}</span>
            </CardContent>
          </Card>
          <Card className="bg-slate-900/40 border-slate-800">
            <CardContent className="p-4 flex flex-col">
              <span className="text-xs text-slate-500 uppercase font-bold tracking-wider mb-2 flex items-center gap-2"><BrainCircuit className="w-4 h-4 text-violet-400" /> Problems</span>
              <span className="text-2xl font-black text-slate-100">{stats?.total_problems || 0}</span>
            </CardContent>
          </Card>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          <Card className="bg-slate-900/40 border-slate-800">
            <CardHeader>
              <CardTitle className="text-lg text-slate-200">User Management</CardTitle>
            </CardHeader>
            <CardContent className="flex flex-col gap-4">
              <p className="text-sm text-slate-400">Force purge users from the database. This action is irreversible and cascades to submissions and profiles.</p>
              <Button onClick={handlePurgeUser} variant="destructive" className="w-fit">
                <Trash2 className="w-4 h-4 mr-2" /> Purge User Record
              </Button>
            </CardContent>
          </Card>

          <Card className="bg-slate-900/40 border-slate-800">
            <CardHeader>
              <CardTitle className="text-lg text-slate-200">AI Tuning Controls</CardTitle>
            </CardHeader>
            <CardContent className="flex flex-col gap-4">
              <p className="text-sm text-slate-400">Re-calibrate the internal weights for the Placement Intelligence and Adaptive Difficulty engines.</p>
              <Button onClick={handleTuneAI} className="w-fit bg-violet-600 hover:bg-violet-700">
                <BrainCircuit className="w-4 h-4 mr-2" /> Execute Parameter Calibration
              </Button>
              {aiTuningMsg && <p className="text-xs text-violet-400 animate-pulse">{aiTuningMsg}</p>}
            </CardContent>
          </Card>
        </div>
      </main>
    </div>
  );
}
