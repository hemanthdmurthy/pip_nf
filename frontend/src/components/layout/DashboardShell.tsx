import React from "react"
import { Navbar } from "./Navbar"
import { Sidebar } from "./Sidebar"
import { ToastContainer } from "../ui/toast"
import { 
  LayoutDashboard, 
  Code2, 
  History,
  Award
} from "lucide-react"

interface DashboardShellProps {
  children: React.ReactNode
  currentTab: string
  setCurrentTab: (tab: string) => void
}

export const DashboardShell: React.FC<DashboardShellProps> = ({ 
  children, 
  currentTab, 
  setCurrentTab 
}) => {
  const mobileMenuItems = [
    { id: "analytics", icon: <LayoutDashboard className="w-5 h-5" />, label: "Stats" },
    { id: "assessment", icon: <Award className="w-5 h-5" />, label: "Assess" },
    { id: "problems", icon: <Code2 className="w-5 h-5" />, label: "Code" },
    { id: "submissions", icon: <History className="w-5 h-5" />, label: "Hist" },
  ]

  return (
    <div className="flex flex-col min-h-screen bg-slate-950 text-slate-100 font-sans selection:bg-primary/30 selection:text-white">
      {/* Dynamic Header Navbar */}
      <Navbar />

      <div className="flex flex-1 overflow-hidden relative">
        {/* Responsive Desktop Sidebar */}
        <Sidebar currentTab={currentTab} setCurrentTab={setCurrentTab} />

        {/* Master Scrollable Content Area */}
        <main className="flex-1 overflow-y-auto p-6 pb-24 md:pb-6 bg-slate-950 relative">
          {/* Neon Radial Gradient Backdrop Glow */}
          <div className="absolute top-10 left-1/4 w-[350px] h-[350px] bg-primary/10 rounded-full blur-[120px] pointer-events-none" />
          <div className="absolute bottom-20 right-1/4 w-[280px] h-[280px] bg-violet-500/5 rounded-full blur-[100px] pointer-events-none" />
          
          <div className="max-w-7xl mx-auto w-full relative z-10">
            {children}
          </div>
        </main>
      </div>

      {/* Responsive Mobile Bottom-Bar Navigation */}
      <nav className="fixed bottom-0 left-0 right-0 z-40 md:hidden flex items-center justify-around bg-slate-950/80 backdrop-blur-md border-t border-white/10 py-2.5 px-4">
        {mobileMenuItems.map((item) => {
          const isActive = currentTab === item.id
          return (
            <button
              key={item.id}
              onClick={() => setCurrentTab(item.id)}
              className={`flex flex-col items-center gap-1 transition-all duration-300 active:scale-95 cursor-pointer ${
                isActive ? "text-primary" : "text-slate-500 hover:text-slate-300"
              }`}
            >
              {item.icon}
              <span className="text-[9px] font-semibold">{item.label}</span>
            </button>
          )
        })}
      </nav>

      {/* Global Slide-In Toast Notification Containers */}
      <ToastContainer />
    </div>
  )
}
