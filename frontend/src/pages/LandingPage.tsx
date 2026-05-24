import React, { useState, useEffect } from "react"
import { useAppStore } from "../store/useAppStore"
import { DashboardShell } from "../components/layout/DashboardShell"
import AssessmentPage from "./AssessmentPage"
import ArenaPage from "./ArenaPage"
import DSABuddyDashboard from "./DSABuddyDashboard"
import { Button } from "../components/ui/button"
import { Card, CardHeader, CardTitle, CardContent } from "../components/ui/card"
import { Input, Select } from "../components/ui/form"
import { ProgressRing } from "../components/ui/chart"
import { Loader } from "../components/ui/loader"
import axios from "axios"
import { 
  Shield, 
  Sparkles, 
  Code2, 
  ArrowRight,
  History as HistoryIcon
} from "lucide-react"

export default function LandingPage() {
  const { 
    user, 
    token, 
    setAuth, 
    setSystemStatus,
    addToast,
    submissions
  } = useAppStore()

  // Routing and Tab UI States
  const [currentTab, setCurrentTab] = useState("analytics")
  const [isLogin, setIsLogin] = useState(true)
  const [loading, setLoading] = useState(false)
  
  // Auth Form State
  const [email, setEmail] = useState("")
  const [password, setPassword] = useState("")
  const [isSuperuser, setIsSuperuser] = useState(false)

  // Onboarding Wizard State
  const [isOnboarded, setIsOnboarded] = useState(false)
  const [skillLevel, setSkillLevel] = useState("Beginner")
  const [prepGoal, setPrepGoal] = useState("FAANG Interview Prep")
  const [weeklyHours, setWeeklyHours] = useState(10)
  const [selectedCompanies, setSelectedCompanies] = useState<string[]>([])
  const [companySearchQuery, setCompanySearchQuery] = useState("")

  // Company Intelligence States
  const [companiesList, setCompaniesList] = useState<any[]>([])
  const [selectedCompany, setSelectedCompany] = useState<any>(null)
  const [companyReadiness, setCompanyReadiness] = useState<any>(null)
  const [activeReportModal, setActiveReportModal] = useState<any | null>(null)

  // Unified API Axios Config
  const api = axios.create({
    baseURL: "http://localhost:8000/api/v1",
    headers: token ? { Authorization: `Bearer ${token}` } : {}
  })

  const handleSelectCompany = async (company: any) => {
    setSelectedCompany(company)
    try {
      const readinessRes = await api.get(`/companies/${company.id}/readiness`)
      setCompanyReadiness(readinessRes.data)
    } catch (err) {
      setCompanyReadiness(null)
    }
  }

  const fetchCompanies = async () => {
    try {
      const res = await api.get("/companies")
      setCompaniesList(res.data)
      if (res.data.length > 0) {
        handleSelectCompany(res.data[0])
      }
    } catch (err) {
      addToast({
        title: "Company Fetch Failed",
        description: "Could not load corporate intelligence from database.",
        type: "error"
      })
    }
  }

  useEffect(() => {
    if (token && user) {
      if (currentTab === "companies" || (!isOnboarded && companiesList.length === 0)) {
        fetchCompanies()
      }
    }
  }, [currentTab, token, user, isOnboarded])

  // Poll system health and fetch dashboard data
  useEffect(() => {
    let interval: any
    
    const checkHealthAndLoad = async () => {
      try {
        const res = await axios.get("http://localhost:8000/api/v1/health")
        setSystemStatus(res.data.database_connected, res.data.redis_connected)
      } catch (err) {
        setSystemStatus(false, false)
      }

      if (token && user) {
        loadDashboardData()
      }
    }

    checkHealthAndLoad()
    interval = setInterval(checkHealthAndLoad, 10000)
    return () => clearInterval(interval)
  }, [token, user])

  // Fetch student profile & user analytics
  const loadDashboardData = async () => {
    try {
      // 1. Get profile data
      const profRes = await api.get("/profiles/me")
      setIsOnboarded(true)
      
      // Parse companies
      if (profRes.data.preferred_companies) {
        setSelectedCompanies(profRes.data.preferred_companies.split(","))
      }
    } catch (err: any) {
      if (err.response && err.response.status === 404) {
        setIsOnboarded(false) // Trigger Onboarding Wizard
      }
    }

    try {
      // 2. Get user analytics
      await api.get("/users/me") // returns user object which can carry analytics relations
    } catch (err) {}
  }

  // Handle Authentication (Signup / Login)
  const handleAuth = async (e: React.FormEvent) => {
    e.preventDefault()
    setLoading(true)
    
    try {
      if (isLogin) {
        // OAuth2 Password Flow
        const params = new URLSearchParams()
        params.append("username", email)
        params.append("password", password)

        const res = await axios.post("http://localhost:8000/api/v1/auth/login", params, {
          headers: { "Content-Type": "application/x-www-form-urlencoded" }
        })

        const accessToken = res.data.access_token
        
        // Fetch profile
        const userRes = await axios.get("http://localhost:8000/api/v1/users/me", {
          headers: { Authorization: `Bearer ${accessToken}` }
        })

        setAuth(userRes.data, accessToken)
        addToast({
          title: "Logged In Successfully",
          description: `Welcome back, ${userRes.data.email}!`,
          type: "success"
        })
      } else {
        // Signup Flow
        await axios.post("http://localhost:8000/api/v1/users", {
          email,
          password,
          is_superuser: isSuperuser,
          is_active: true
        })

        addToast({
          title: "Account Created",
          description: "Please log in with your credentials.",
          type: "success"
        })
        setIsLogin(true)
      }
    } catch (err: any) {
      const errorMsg = err.response?.data?.detail || "Authentication request failed."
      addToast({
        title: "Authentication Error",
        description: errorMsg,
        type: "error"
      })
    } finally {
      setLoading(false)
    }
  }

  // Handle Onboarding Completion
  const handleOnboarding = async (e: React.FormEvent) => {
    e.preventDefault()
    setLoading(true)

    try {
      const preferredCompaniesStr = selectedCompanies.join(",")
      await api.post("/profiles", {
        skill_level: skillLevel,
        prep_goal: prepGoal,
        weekly_hours: Number(weeklyHours),
        preferred_companies: preferredCompaniesStr
      })

      setIsOnboarded(true)
      addToast({
        title: "Onboarding Met!",
        description: "Your student dashboard has been personalized successfully.",
        type: "success"
      })
    } catch (err: any) {
      addToast({
        title: "Onboarding Error",
        description: "Could not create student settings profile.",
        type: "error"
      })
    } finally {
      setLoading(false)
    }
  }

  // Toggle targeted companies selection
  const handleCompanyToggle = (company: string) => {
    if (selectedCompanies.includes(company)) {
      setSelectedCompanies(selectedCompanies.filter(c => c !== company))
    } else {
      if (selectedCompanies.length >= 10) {
        addToast({ title: "Limit reached", description: "You can select up to 10 preferred companies.", type: "error" })
        return
      }
      setSelectedCompanies([...selectedCompanies, company])
    }
  }

  // ----------------------------------------------------
  // RENDER GUEST INTERFACE (LOGIN/SIGNUP)
  // ----------------------------------------------------
  if (!token || !user) {
    return (
      <div className="flex min-h-screen bg-slate-950 items-center justify-center p-4 relative overflow-hidden font-sans">
        {/* Glow Radial Orbs */}
        <div className="absolute top-1/4 left-1/4 w-[350px] h-[350px] bg-primary/10 rounded-full blur-[100px] pointer-events-none" />
        <div className="absolute bottom-1/4 right-1/4 w-[300px] h-[300px] bg-indigo-500/5 rounded-full blur-[100px] pointer-events-none" />

        <div className="max-w-md w-full relative z-10 transition-all duration-500 hover:scale-[1.01]">
          <Card className="border-white/10 bg-slate-900/40 backdrop-blur-xl shadow-2xl rounded-2xl p-6">
            <CardHeader className="text-center pb-6">
              <div className="mx-auto w-12 h-12 rounded-2xl bg-primary/10 flex items-center justify-center text-primary mb-4 border border-primary/20">
                <Shield className="w-6 h-6 animate-pulse" />
              </div>
              <CardTitle className="text-2xl font-bold bg-gradient-to-r from-violet-200 to-indigo-200 bg-clip-text text-transparent">
                {isLogin ? "Welcome Back" : "Placement Intel Portal"}
              </CardTitle>
              <p className="text-slate-400 text-xs mt-2">
                {isLogin ? "Log in to access your recruitment profile" : "Create a student account to initiate recruitment onboarding"}
              </p>
            </CardHeader>
            <CardContent>
              <form onSubmit={handleAuth} className="flex flex-col gap-4">
                <Input
                  label="Email Address"
                  type="email"
                  placeholder="name@placementintelportal.com"
                  value={email}
                  onChange={(e) => setEmail(e.target.value)}
                  required
                />
                
                <Input
                  label="Security Password"
                  type="password"
                  placeholder="••••••••••••"
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                  required
                />

                {!isLogin && (
                  <div className="flex items-center gap-3 bg-white/[0.02] border border-white/5 p-3 rounded-xl">
                    <input
                      type="checkbox"
                      id="superuser"
                      checked={isSuperuser}
                      onChange={(e) => setIsSuperuser(e.target.checked)}
                      className="rounded border-white/10 text-primary focus:ring-0 bg-transparent cursor-pointer w-4 h-4"
                    />
                    <label htmlFor="superuser" className="text-xs text-slate-300 font-semibold cursor-pointer">
                      Provision Superuser Privileges (Admin Role)
                    </label>
                  </div>
                )}

                <Button 
                  type="submit" 
                  className="w-full py-2.5 rounded-xl font-bold transition-all duration-300 shadow-[0_0_15px_rgba(99,102,241,0.2)] mt-2"
                  disabled={loading}
                >
                  {loading ? <Loader size="sm" /> : (isLogin ? "Sign In Securely" : "Provision Profile")}
                </Button>
              </form>

              <div className="text-center mt-6 border-t border-white/5 pt-4">
                <button
                  onClick={() => setIsLogin(!isLogin)}
                  className="text-xs text-slate-400 hover:text-slate-200 transition-colors"
                >
                  {isLogin ? "Don't have an account? Sign Up" : "Already have an account? Sign In"}
                </button>
              </div>
            </CardContent>
          </Card>
        </div>
      </div>
    )
  }

  // ----------------------------------------------------
  // RENDER ONBOARDING WIZARD
  // ----------------------------------------------------
  if (!isOnboarded) {
    return (
      <div className="flex min-h-screen bg-slate-950 items-center justify-center p-4 relative overflow-hidden font-sans">
        <div className="absolute top-1/4 left-1/4 w-[400px] h-[400px] bg-primary/10 rounded-full blur-[120px] pointer-events-none" />
        
        <div className="max-w-xl w-full relative z-10">
          <Card className="border-white/10 bg-slate-900/40 backdrop-blur-xl shadow-2xl rounded-3xl p-8">
            <CardHeader className="text-center pb-6">
              <div className="mx-auto w-12 h-12 rounded-2xl bg-gradient-to-br from-violet-500/20 to-indigo-500/20 flex items-center justify-center text-primary mb-4 border border-primary/20">
                <Sparkles className="w-6 h-6 text-indigo-400" />
              </div>
              <CardTitle className="text-2xl font-bold bg-gradient-to-r from-slate-100 to-indigo-200 bg-clip-text text-transparent">
                Student Profile Onboarding
              </CardTitle>
              <p className="text-slate-400 text-xs mt-2">
                Personalize your algorithmic tracking and placement target benchmarks
              </p>
            </CardHeader>
            <CardContent>
              <form onSubmit={handleOnboarding} className="flex flex-col gap-6">
                
                {/* 1. Skill & Goals */}
                <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                  <Select
                    label="Current Skill Level"
                    value={skillLevel}
                    onChange={(e) => setSkillLevel(e.target.value)}
                  >
                    <option value="Beginner" className="bg-slate-950">Beginner (Basic Syntax)</option>
                    <option value="Intermediate" className="bg-slate-950">Intermediate (Data Structures)</option>
                    <option value="Advanced" className="bg-slate-950">Advanced (Dynamic Prog)</option>
                  </Select>

                  <Select
                    label="Preparation Goals"
                    value={prepGoal}
                    onChange={(e) => setPrepGoal(e.target.value)}
                  >
                    <option value="FAANG Interview Prep" className="bg-slate-950">FAANG Placement Prep</option>
                    <option value="Standard Placement exam" className="bg-slate-950">Campus Placements</option>
                    <option value="General Skills Building" className="bg-slate-950">General Problem Solving</option>
                  </Select>
                </div>

                {/* 2. Preparation Hours */}
                <div className="flex flex-col gap-2">
                  <label className="text-[10px] font-semibold text-slate-400 tracking-wider uppercase">
                    Weekly Preparation Hours: <span className="text-primary font-bold text-xs ml-1">{weeklyHours} hours</span>
                  </label>
                  <input
                    type="range"
                    min="5"
                    max="40"
                    step="5"
                    value={weeklyHours}
                    onChange={(e) => setWeeklyHours(Number(e.target.value))}
                    className="w-full accent-primary bg-slate-800 rounded-lg cursor-pointer h-2"
                  />
                  <div className="flex justify-between text-[9px] text-slate-500 px-1">
                    <span>5 hrs (Casual)</span>
                    <span>20 hrs (Rigorous)</span>
                    <span>40 hrs (Maximum)</span>
                  </div>
                </div>

                {/* 3. Preferred Companies Target */}
                <div className="flex flex-col gap-3">
                  <div className="flex justify-between items-center">
                    <label className="text-[10px] font-semibold text-slate-400 tracking-wider uppercase">
                      Preferred Companies Tags (Select top 10)
                    </label>
                    <span className="text-[10px] font-bold text-primary">{selectedCompanies.length}/10 Selected</span>
                  </div>
                  
                  {/* Search Bar */}
                  <div className="relative">
                    <input 
                      type="text"
                      placeholder="Search or add a company (e.g. Uber, Stripe)..."
                      value={companySearchQuery}
                      onChange={(e) => setCompanySearchQuery(e.target.value)}
                      className="w-full bg-slate-900/50 border border-white/10 rounded-lg px-4 py-2 text-sm text-slate-200 placeholder:text-slate-500 focus:outline-none focus:border-primary/50 transition-colors"
                    />
                  </div>

                  <div className="flex flex-wrap gap-2 max-h-[150px] overflow-y-auto pr-2 pb-2 custom-scrollbar">
                    {companiesList.length > 0 ? (
                      <>
                        {companiesList
                          .filter(c => c.name.toLowerCase().includes(companySearchQuery.toLowerCase()))
                          .map((company) => {
                            const isSelected = selectedCompanies.includes(company.name)
                            return (
                              <button
                                key={company.id}
                                type="button"
                                onClick={() => handleCompanyToggle(company.name)}
                                className={`px-3 py-2 rounded-xl border text-xs font-semibold tracking-wide transition-all duration-300 cursor-pointer text-center ${
                                  isSelected 
                                    ? "bg-primary/20 border-primary text-primary shadow-[0_0_10px_rgba(99,102,241,0.15)]"
                                    : "border-white/5 bg-slate-900/20 text-slate-400 hover:border-white/10 hover:text-slate-200"
                                }`}
                              >
                                {company.name}
                              </button>
                            )
                        })}
                        
                        {/* Add Custom Company Button if no exact match found */}
                        {companySearchQuery.trim() !== "" && !companiesList.some(c => c.name.toLowerCase() === companySearchQuery.trim().toLowerCase()) && (
                           <button
                            type="button"
                            onClick={() => {
                              handleCompanyToggle(companySearchQuery.trim());
                              setCompanySearchQuery("");
                            }}
                            className="px-3 py-2 rounded-xl border border-dashed border-primary/50 bg-primary/5 text-xs font-semibold tracking-wide text-primary hover:bg-primary/10 transition-colors"
                          >
                            + Add "{companySearchQuery.trim()}"
                          </button>
                        )}
                      </>
                    ) : (
                      <div className="text-xs text-slate-500 italic w-full text-center py-4">
                        <Loader size="sm" />
                        <span className="mt-2 block">Loading companies database...</span>
                      </div>
                    )}
                  </div>
                </div>

                <Button 
                  type="submit" 
                  className="w-full py-2.5 rounded-xl font-bold mt-4 shadow-[0_0_15px_rgba(99,102,241,0.2)]"
                  disabled={loading}
                >
                  {loading ? <Loader size="sm" /> : (
                    <span className="flex items-center justify-center gap-2">
                      Initialize Placement Portal <ArrowRight className="w-4 h-4" />
                    </span>
                  )}
                </Button>
              </form>
            </CardContent>
          </Card>
        </div>
      </div>
    )
  }

  // ----------------------------------------------------
  // RENDER MASTER DASHBOARD
  // ----------------------------------------------------
  return (
    <DashboardShell currentTab={currentTab} setCurrentTab={setCurrentTab}>
      
      {currentTab === "analytics" && (
        <DSABuddyDashboard />
      )}

      {currentTab === "companies" && (
        <div className="flex flex-col gap-6">
          {/* Header Title */}
          <div>
            <h1 className="text-2xl font-bold text-slate-100">Company Intelligence Desk</h1>
            <p className="text-slate-400 text-xs mt-1">Review AI-readable interview profiles, targeted coding trends, and calculate your target readiness mappings.</p>
          </div>

          <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
            
            {/* Left Column: Company Cards Selectors */}
            <div className="flex flex-col gap-4 lg:col-span-1">
              <span className="text-[10px] font-bold text-slate-400 uppercase tracking-wider px-1">Target Corporations</span>
              {companiesList.length === 0 ? (
                <div className="flex items-center justify-center p-8 bg-slate-900/10 border border-white/5 rounded-2xl">
                  <Loader size="sm" />
                </div>
              ) : (
                <div className="flex flex-col gap-4">
                  {/* Preferred Companies Partition */}
                  {companiesList.filter((c) => selectedCompanies.includes(c.name)).length > 0 && (
                    <div className="flex flex-col gap-2.5">
                      <span className="text-[9px] font-bold text-indigo-400 uppercase tracking-widest px-1">Your Selected Targets</span>
                      {companiesList
                        .filter((c) => selectedCompanies.includes(c.name))
                        .map((comp) => {
                          const isSelected = selectedCompany?.id === comp.id
                          const brandColors = 
                            comp.name === "Google" ? "bg-red-500/10 text-red-400 border-red-500/20" :
                            comp.name === "Meta" ? "bg-blue-500/10 text-blue-400 border-blue-500/20" :
                            "bg-orange-500/10 text-orange-400 border-orange-500/20"
                          
                          return (
                            <Card 
                              key={comp.id}
                              onClick={() => handleSelectCompany(comp)}
                              className={`border transition-all duration-300 rounded-2xl cursor-pointer hover:border-white/20 active:scale-[0.99] ${
                                isSelected 
                                  ? "bg-slate-900/35 border-primary shadow-[0_0_15px_rgba(99,102,241,0.15)]" 
                                  : "bg-slate-900/10 border-white/5 text-slate-300"
                              }`}
                            >
                              <CardContent className="p-4 flex items-center gap-4">
                                <div className={`w-10 h-10 rounded-xl flex items-center justify-center font-bold text-sm border ${brandColors}`}>
                                  {comp.name[0]}
                                </div>
                                <div className="flex flex-col">
                                  <span className="font-bold text-slate-100">{comp.name}</span>
                                  <span className="text-[10px] text-slate-400 mt-0.5 line-clamp-1">{comp.insight_summary}</span>
                                </div>
                              </CardContent>
                            </Card>
                          )
                        })}
                    </div>
                  )}

                  {/* Other Industry Matches Partition */}
                  {companiesList.filter((c) => !selectedCompanies.includes(c.name)).length > 0 && (
                    <div className="flex flex-col gap-2.5">
                      <span className="text-[9px] font-bold text-slate-500 uppercase tracking-widest px-1 mt-2">Other Industry Matchings</span>
                      {companiesList
                        .filter((c) => !selectedCompanies.includes(c.name))
                        .map((comp) => {
                          const isSelected = selectedCompany?.id === comp.id
                          const brandColors = 
                            comp.name === "Google" ? "bg-red-500/10 text-red-400 border-red-500/20" :
                            comp.name === "Meta" ? "bg-blue-500/10 text-blue-400 border-blue-500/20" :
                            "bg-orange-500/10 text-orange-400 border-orange-500/20"
                          
                          return (
                            <Card 
                              key={comp.id}
                              onClick={() => handleSelectCompany(comp)}
                              className={`border transition-all duration-300 rounded-2xl cursor-pointer hover:border-white/20 active:scale-[0.99] ${
                                isSelected 
                                  ? "bg-slate-900/35 border-primary shadow-[0_0_15px_rgba(99,102,241,0.15)]" 
                                  : "bg-slate-900/10 border-white/5 text-slate-300"
                              }`}
                            >
                              <CardContent className="p-4 flex items-center gap-4">
                                <div className={`w-10 h-10 rounded-xl flex items-center justify-center font-bold text-sm border ${brandColors}`}>
                                  {comp.name[0]}
                                </div>
                                <div className="flex flex-col">
                                  <span className="font-bold text-slate-100">{comp.name}</span>
                                  <span className="text-[10px] text-slate-400 mt-0.5 line-clamp-1">{comp.insight_summary}</span>
                                </div>
                              </CardContent>
                            </Card>
                          )
                        })}
                    </div>
                  )}
                </div>
              )}
            </div>

            {/* Right Column: AI Insights Desk */}
            <div className="lg:col-span-2 flex flex-col gap-6">
              {!selectedCompany ? (
                <div className="flex flex-col items-center justify-center py-20 bg-slate-900/10 border border-white/5 rounded-3xl text-slate-500 text-xs">
                  Select a corporation to display algorithmic preparation models.
                </div>
              ) : (
                <div className="flex flex-col gap-6">
                  
                  {/* Master Corporate Insight Card */}
                  <Card className="border-white/10 bg-slate-900/20 backdrop-blur-md rounded-3xl p-6">
                    <div className="flex flex-col sm:flex-row justify-between items-start sm:items-center gap-4 border-b border-white/5 pb-4">
                      <div className="flex items-center gap-4">
                        <div className={`w-12 h-12 rounded-2xl flex items-center justify-center font-black text-lg border ${
                          selectedCompany.name === "Google" ? "bg-red-500/15 text-red-400 border-red-500/30" :
                          selectedCompany.name === "Meta" ? "bg-blue-500/15 text-blue-400 border-blue-500/30" :
                          "bg-orange-500/15 text-orange-400 border-orange-500/30"
                        }`}>
                          {selectedCompany.name[0]}
                        </div>
                        <div className="flex flex-col">
                          <h2 className="text-xl font-bold text-slate-100">{selectedCompany.name}</h2>
                          <p className="text-[10px] text-slate-400 mt-0.5">Corporate Interview Model and Evaluation Standards</p>
                        </div>
                      </div>

                      {/* Calculated Readiness Rating Tag */}
                      {companyReadiness && (
                        <div className="flex items-center gap-2 px-3.5 py-1.5 rounded-xl border bg-white/[0.02] border-white/5">
                          <span className="text-[9px] text-slate-400 uppercase tracking-wider font-semibold">Evaluation Status:</span>
                          <span className={`text-[10px] font-bold uppercase tracking-wider ${
                            companyReadiness.readiness_status === "Excellent" ? "text-emerald-400" :
                            companyReadiness.readiness_status === "High" ? "text-indigo-400" :
                            companyReadiness.readiness_status === "Moderate" ? "text-yellow-400" :
                            "text-rose-400"
                          }`}>
                            {companyReadiness.readiness_status}
                          </span>
                        </div>
                      )}
                    </div>

                    <div className="grid grid-cols-1 md:grid-cols-3 gap-6 pt-6">
                      
                      {/* Sub-Panel 1: Dynamic Progress Ring */}
                      <div className="flex flex-col items-center justify-center gap-3 bg-white/[0.01] border border-white/5 p-4 rounded-2xl md:col-span-1">
                        <ProgressRing 
                          percentage={companyReadiness ? companyReadiness.readiness_percentage : 0} 
                          size={110} 
                          colorClass={
                            selectedCompany.name === "Google" ? "text-red-400" :
                            selectedCompany.name === "Meta" ? "text-blue-400" :
                            "text-orange-400"
                          }
                        />
                        <span className="text-[10px] text-slate-400 uppercase tracking-widest font-bold">Target Readiness</span>
                        {companyReadiness && (
                          <span className="text-[9px] text-slate-500">
                            {companyReadiness.matched_solved_count}/{companyReadiness.total_required_count} Problems Matched
                          </span>
                        )}
                      </div>

                      {/* Sub-Panel 2: Priority Topics & Difficulty */}
                      <div className="flex flex-col justify-between gap-4 md:col-span-2">
                        {/* Difficulty distributions linear bars */}
                        <div className="bg-white/[0.01] border border-white/5 p-4 rounded-2xl">
                          <span className="text-[9px] font-bold text-slate-400 uppercase tracking-wider block mb-3">Interview Difficulty distributions</span>
                          <div className="h-2 w-full rounded-full bg-slate-800 flex overflow-hidden">
                            <div className="bg-emerald-500 h-full" style={{ width: selectedCompany.name === "Google" ? "15%" : selectedCompany.name === "Meta" ? "30%" : "20%" }} />
                            <div className="bg-yellow-500 h-full" style={{ width: selectedCompany.name === "Google" ? "60%" : selectedCompany.name === "Meta" ? "60%" : "55%" }} />
                            <div className="bg-rose-500 h-full" style={{ width: selectedCompany.name === "Google" ? "25%" : selectedCompany.name === "Meta" ? "10%" : "25%" }} />
                          </div>
                          <div className="flex justify-between text-[9px] text-slate-400 mt-2">
                            <span className="flex items-center gap-1"><span className="w-1.5 h-1.5 rounded-full bg-emerald-500" /> Easy</span>
                            <span className="flex items-center gap-1"><span className="w-1.5 h-1.5 rounded-full bg-yellow-500" /> Medium</span>
                            <span className="flex items-center gap-1"><span className="w-1.5 h-1.5 rounded-full bg-rose-500" /> Hard</span>
                          </div>
                          <span className="text-[9px] text-slate-500 block mt-2 text-center italic">{selectedCompany.difficulty_distribution}</span>
                        </div>

                        {/* Priority Topics pill tags */}
                        <div className="bg-white/[0.01] border border-white/5 p-4 rounded-2xl">
                          <span className="text-[9px] font-bold text-slate-400 uppercase tracking-wider block mb-2.5">Topic Priorities Focus</span>
                          <div className="flex flex-wrap gap-1.5">
                            {companyReadiness?.priority_topics.map((t: string) => (
                              <span key={t} className="px-2.5 py-0.5 rounded-md text-[9px] font-bold uppercase tracking-wider bg-primary/10 border border-primary/20 text-primary">
                                {t}
                              </span>
                            ))}
                          </div>
                        </div>
                      </div>
                    </div>
                  </Card>

                  {/* Splits: Rounds vs Trends */}
                  <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                    
                    {/* Interview Rounds Sequence */}
                    <Card className="border-white/10 bg-slate-900/20 backdrop-blur-md rounded-2xl p-5">
                      <span className="text-[10px] font-bold text-slate-400 uppercase tracking-widest block mb-4 border-b border-white/5 pb-2">Interview Rounds Pipeline</span>
                      <div className="flex flex-col gap-3">
                        {selectedCompany.interview_rounds.split(",").map((round: string, i: number) => (
                          <div key={round} className="flex items-start gap-3 relative">
                            <div className="w-5 h-5 rounded-full bg-primary/15 border border-primary/30 flex items-center justify-center text-[10px] font-black text-primary shrink-0 z-10">
                              {i + 1}
                            </div>
                            <div className="flex flex-col">
                              <span className="text-xs font-semibold text-slate-200">{round.trim()}</span>
                              <span className="text-[9px] text-slate-500">Structured evaluation phase</span>
                            </div>
                          </div>
                        ))}
                      </div>
                    </Card>

                    {/* Algorithmic Trends & AI Insights */}
                    <div className="flex flex-col gap-6">
                      
                      {/* Coding Trends Card */}
                      <Card className="border-white/10 bg-slate-900/20 backdrop-blur-md rounded-2xl p-5">
                        <span className="text-[10px] font-bold text-slate-400 uppercase tracking-widest block mb-2 border-b border-white/5 pb-2">Algorithmic Coding Trends</span>
                        <p className="text-xs text-slate-300 leading-relaxed font-sans">{selectedCompany.coding_trends}</p>
                      </Card>

                      {/* AI Evaluation Standards Insights Card */}
                      <Card className="border-white/10 bg-slate-900/20 backdrop-blur-md rounded-2xl p-5">
                        <span className="text-[10px] font-bold text-slate-400 uppercase tracking-widest block mb-2 border-b border-white/5 pb-2">AI-Readable Evaluation Standards</span>
                        <p className="text-xs text-slate-300 leading-relaxed font-sans italic">{selectedCompany.insight_summary}</p>
                      </Card>

                    </div>

                  </div>

                </div>
              )}
            </div>

          </div>
        </div>
      )}

      {currentTab === "assessment" && (
        <AssessmentPage />
      )}

      {currentTab === "problems" && (
        <ArenaPage />
      )}

      {currentTab === "contests" && (
        <div className="flex flex-col gap-6">
          <div>
            <h1 className="text-2xl font-bold text-slate-100">Live Corporate Sprints</h1>
            <p className="text-slate-400 text-xs mt-1">Simulated Online Assessments modeled after real Supabase intelligence parameters.</p>
          </div>
          <div className="flex flex-col gap-4">
            {companiesList.slice(0, 4).map((comp) => (
              <div key={`contest-${comp.id}`} className="flex items-center justify-between p-4 border border-white/5 bg-slate-900/10 rounded-2xl hover:bg-slate-900/30 transition-colors">
                <div className="flex items-center gap-4">
                  <div className="w-10 h-10 rounded-full bg-indigo-500/10 border border-indigo-500/20 flex items-center justify-center font-bold text-indigo-400">
                    {comp.name[0]}
                  </div>
                  <div className="flex flex-col">
                    <span className="text-sm font-bold text-slate-200">{comp.name} Mock OA 2026</span>
                    <span className="text-[10px] text-slate-500 mt-1">{comp.insight_summary}</span>
                  </div>
                </div>
                <Button className="text-xs py-1.5 h-8">Enroll Sprint</Button>
              </div>
            ))}
          </div>
        </div>
      )}

      {currentTab === "roadmaps" && (
        <div className="flex flex-col gap-6">
          <div>
            <h1 className="text-2xl font-bold text-slate-100">Placement Roadmaps</h1>
            <p className="text-slate-400 text-xs mt-1">Algorithmically generated preparation pipelines based on your target corporations.</p>
          </div>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            {companiesList.slice(0, 4).map((comp) => (
              <div key={`roadmap-${comp.id}`} className="p-5 border border-white/10 bg-gradient-to-br from-slate-900/50 to-slate-900/10 rounded-2xl flex flex-col gap-4 relative overflow-hidden">
                <div className="absolute top-0 right-0 w-32 h-32 bg-primary/5 rounded-full blur-2xl pointer-events-none" />
                <h3 className="text-sm font-bold text-slate-100">{comp.name} 60-Day Master Plan</h3>
                <p className="text-xs text-slate-400 leading-relaxed z-10">{comp.coding_trends}</p>
                <div className="flex gap-2 flex-wrap mt-2 z-10">
                  {comp.frequent_topics.split(',').slice(0, 3).map((topic: string) => (
                     <span key={topic} className="px-2 py-1 bg-slate-800/50 border border-white/5 rounded text-[9px] text-slate-300">Week 1-2: {topic.trim()}</span>
                  ))}
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      {currentTab === "revision_plans" && (
        <div className="flex flex-col gap-6">
          <div>
            <h1 className="text-2xl font-bold text-slate-100">Adaptive Revision Plans</h1>
            <p className="text-slate-400 text-xs mt-1">Spaced repetition schedules focusing on your high-priority weak points.</p>
          </div>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
            {selectedCompanies.map((compName) => {
              const compData = companiesList.find(c => c.name === compName) || companiesList[0];
              if (!compData) return null;
              return (
                <Card key={`rev-${compName}`} className="border-orange-500/20 bg-orange-500/5 rounded-2xl">
                  <CardContent className="p-5 flex flex-col gap-3">
                    <span className="text-[10px] text-orange-400 uppercase tracking-widest font-bold">Priority Target</span>
                    <h3 className="text-sm font-bold text-slate-200">{compName}</h3>
                    <p className="text-[10px] text-slate-400 mt-1">Based on global intelligence, your revision must focus heavily on:</p>
                    <ul className="text-xs text-slate-300 list-disc list-inside mt-2 space-y-1">
                      {compData.frequent_topics.split(',').slice(0, 3).map((t: string) => <li key={t}>{t.trim()}</li>)}
                    </ul>
                  </CardContent>
                </Card>
              )
            })}
          </div>
        </div>
      )}

      {currentTab === "submissions" && (
        <div className="flex flex-col gap-6">
          <div className="flex flex-col md:flex-row justify-between items-start md:items-center gap-4">
            <div>
              <h1 className="text-2xl font-bold text-slate-100 flex items-center gap-2">
                <HistoryIcon className="w-6 h-6 text-indigo-400" />
                Telemetry & Historical Records
              </h1>
              <p className="text-slate-400 text-xs mt-1">Real-time performance metrics, code correctness calibrations, and personalized AI improvisation plans.</p>
            </div>
          </div>

          {submissions.length === 0 ? (
            <div className="border border-dashed border-white/10 bg-slate-900/10 rounded-3xl p-10 flex flex-col items-center justify-center text-center gap-4">
              <div className="w-12 h-12 rounded-full bg-indigo-500/10 flex items-center justify-center border border-indigo-500/20 text-indigo-400">
                <HistoryIcon className="w-6 h-6" />
              </div>
              <div>
                <h3 className="text-sm font-bold text-slate-200">No Assessment Telemetry Yet</h3>
                <p className="text-xs text-slate-500 mt-1 max-w-sm">Complete your first Skill Assessment or Coding Arena Level to populate your secure placement records.</p>
              </div>
              <div className="flex gap-3 mt-2">
                <Button onClick={() => setCurrentTab("assessment")} className="text-xs py-1.5 h-9">Take Assessment</Button>
                <Button onClick={() => setCurrentTab("problems")} variant="outline" className="text-xs py-1.5 h-9">Enter Coding Arena</Button>
              </div>
            </div>
          ) : (
            <div className="border border-white/5 bg-slate-900/20 rounded-2xl overflow-hidden">
              <table className="w-full text-left text-xs text-slate-300">
                <thead className="bg-white/5 text-[10px] uppercase text-slate-500">
                  <tr>
                    <th className="px-4 py-3.5 font-semibold">Submission ID</th>
                    <th className="px-4 py-3.5 font-semibold">Category</th>
                    <th className="px-4 py-3.5 font-semibold">Topic / alignment</th>
                    <th className="px-4 py-3.5 font-semibold">Correctness</th>
                    <th className="px-4 py-3.5 font-semibold text-right">Score</th>
                    <th className="px-4 py-3.5 font-semibold text-right">Action</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-white/5">
                  {submissions.map((sub) => (
                    <tr key={sub.id} className="hover:bg-white/5 transition-colors">
                      <td className="px-4 py-3 font-mono text-indigo-400 font-bold">{sub.id}</td>
                      <td className="px-4 py-3">
                        <span className={`px-2 py-0.5 rounded text-[10px] font-bold ${
                          sub.type === "Coding Arena" 
                            ? "bg-amber-500/10 text-amber-400 border border-amber-500/20" 
                            : "bg-indigo-500/10 text-indigo-400 border border-indigo-500/20"
                        }`}>
                          {sub.type}
                        </span>
                      </td>
                      <td className="px-4 py-3 font-medium text-slate-200">{sub.title}</td>
                      <td className="px-4 py-3 text-slate-400">
                        {sub.correct_answers} / {sub.total_questions} Correct
                      </td>
                      <td className="px-4 py-3 text-right font-extrabold text-slate-200">
                        {Math.round(sub.score)}%
                      </td>
                      <td className="px-4 py-3 text-right">
                        <Button 
                          onClick={() => setActiveReportModal(sub)} 
                          className="text-[10px] py-1 h-7 bg-white/5 hover:bg-white/10 text-slate-200 border border-white/10"
                        >
                          View Report
                        </Button>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}

          {/* Dynamic Interactive AI Diagnostic Report Modal */}
          {activeReportModal && (
            <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-slate-950/80 backdrop-blur-sm">
              <div className="w-full max-w-4xl max-h-[85vh] overflow-y-auto border border-white/10 bg-slate-900 rounded-3xl p-6 flex flex-col gap-6 relative shadow-2xl animate-in fade-in zoom-in-95 duration-200 text-left">
                <button 
                  onClick={() => setActiveReportModal(null)}
                  className="absolute top-4 right-4 text-slate-400 hover:text-slate-200 text-sm font-bold bg-white/5 w-8 h-8 rounded-full flex items-center justify-center border border-white/5 transition-colors"
                >
                  ✕
                </button>
                
                <div className="flex flex-col gap-1.5 border-b border-white/5 pb-4">
                  <span className="text-[10px] text-indigo-400 uppercase font-bold tracking-widest">{activeReportModal.type} Report</span>
                  <h2 className="text-xl font-bold text-slate-100 flex items-center gap-2">
                    {activeReportModal.title}
                    <span className="text-xs font-mono text-slate-400 px-2 py-0.5 bg-white/5 rounded border border-white/5">{activeReportModal.id}</span>
                  </h2>
                  <p className="text-[10px] text-slate-400">Completed on {activeReportModal.timestamp}</p>
                </div>

                {/* AI Recommendations Dashboard */}
                <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                  <div className="md:col-span-1 border border-indigo-500/20 bg-indigo-500/5 rounded-2xl p-4 flex flex-col justify-between">
                    <div>
                      <span className="text-[9px] uppercase font-bold text-indigo-400 tracking-wider">Calibration Score</span>
                      <div className="text-4xl font-extrabold text-slate-100 mt-2">{Math.round(activeReportModal.score)}%</div>
                      <p className="text-[11px] text-indigo-300/80 mt-2">Accuracy: {activeReportModal.accuracy_percentage}%</p>
                    </div>
                    <div className="text-[10px] text-slate-400 mt-4">
                      Passed {activeReportModal.correct_answers} of {activeReportModal.total_questions} evaluation checks.
                    </div>
                  </div>

                  <div className="md:col-span-2 border border-emerald-500/20 bg-emerald-500/5 rounded-2xl p-4 flex flex-col gap-2">
                    <span className="text-[9px] uppercase font-bold text-emerald-400 tracking-wider">AI Improvisation Plan</span>
                    <p className="text-xs text-slate-300 leading-relaxed font-sans mt-1">
                      {activeReportModal.ai_feedback || "Analyzing performance metrics..."}
                    </p>
                    <div className="flex flex-wrap gap-2 mt-2">
                      <span className="px-2 py-1 bg-emerald-500/10 border border-emerald-500/20 text-[9px] text-emerald-300 rounded">💡 Target Weak Spots</span>
                      <span className="px-2 py-1 bg-indigo-500/10 border border-indigo-500/20 text-[9px] text-indigo-300 rounded">📚 Spaced Repetition Focus</span>
                    </div>
                  </div>
                </div>

                {/* Questions Breakdown */}
                <div className="flex flex-col gap-4">
                  <h3 className="text-sm font-bold text-slate-300">Detailed Question Audits</h3>
                  <div className="flex flex-col gap-3">
                    {(activeReportModal.questions || []).map((q: any, i: number) => (
                      <div key={i} className={`p-4 border rounded-2xl flex flex-col gap-3 transition-all ${
                        q.is_correct 
                          ? "border-emerald-500/10 bg-emerald-500/5" 
                          : "border-rose-500/10 bg-rose-500/5"
                      }`}>
                        <div className="flex items-center justify-between gap-4">
                          <span className="px-2.5 py-0.5 bg-slate-800 text-[9px] font-bold text-slate-300 rounded border border-white/5 uppercase">
                            {q.topic}
                          </span>
                          <span className={`text-[10px] font-bold ${q.is_correct ? "text-emerald-400" : "text-rose-400"}`}>
                            {q.is_correct ? "✓ Correct" : "✗ Incorrect"}
                          </span>
                        </div>

                        <p className="text-xs text-slate-200 font-medium">{q.text}</p>

                        <div className="grid grid-cols-1 md:grid-cols-2 gap-4 mt-1">
                          <div className="p-3 bg-slate-950/40 rounded-xl border border-white/5">
                            <span className="text-[9px] text-slate-500 uppercase font-bold">Your Response</span>
                            <p className="text-xs text-slate-300 mt-1 font-mono break-all whitespace-pre-wrap max-h-32 overflow-y-auto">
                              {q.user_answer || "No response provided."}
                            </p>
                          </div>
                          <div className="p-3 bg-slate-950/40 rounded-xl border border-white/5">
                            <span className="text-[9px] text-slate-500 uppercase font-bold">Reference / Correct Answer</span>
                            <p className="text-xs text-slate-300 mt-1 font-mono break-all whitespace-pre-wrap max-h-32 overflow-y-auto">
                              {q.correct_answer}
                            </p>
                          </div>
                        </div>

                        {q.explanation && (
                          <div className="mt-1 text-[11px] text-slate-400 bg-white/5 p-3 rounded-xl border border-white/5">
                            <strong className="text-[10px] uppercase tracking-wider text-indigo-400 block mb-1">AI Explanation & Guidance:</strong>
                            {q.explanation}
                          </div>
                        )}
                      </div>
                    ))}
                  </div>
                </div>

                <div className="flex justify-end gap-3 border-t border-white/5 pt-4">
                  <Button onClick={() => setActiveReportModal(null)} className="text-xs py-1.5 px-4 h-9">
                    Close Report
                  </Button>
                </div>
              </div>
            </div>
          )}
        </div>
      )}

      {/* Fallback for completely unknown tabs */}
      {currentTab !== "analytics" && currentTab !== "companies" && currentTab !== "assessment" && 
       currentTab !== "problems" && currentTab !== "contests" && currentTab !== "roadmaps" && 
       currentTab !== "revision_plans" && currentTab !== "submissions" && (
        <div className="flex flex-col items-center justify-center py-20 text-slate-500 text-xs gap-3">
          <Code2 className="w-12 h-12 text-slate-600 animate-bounce" />
          <h3 className="font-bold text-slate-300 text-sm">Dashboard Module Under Construction</h3>
        </div>
      )}

    </DashboardShell>
  )
}
