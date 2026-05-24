import React from "react"
import { useAppStore } from "../../store/useAppStore"
import { Sun, Moon, LogOut, Shield, Database, Radio } from "lucide-react"

export const Navbar: React.FC = () => {
  const { user, theme, setTheme, logout, dbConnected, redisConnected } = useAppStore()

  const toggleTheme = () => {
    setTheme(theme === "dark" ? "light" : "dark")
  }

  return (
    <header className="sticky top-0 z-40 w-full border-b border-white/10 bg-slate-950/60 backdrop-blur-md px-6 py-3 flex items-center justify-between">
      {/* System Status Indicators */}
      <div className="flex items-center gap-4 text-xs">
        <span className="text-sm font-bold bg-gradient-to-r from-violet-400 to-indigo-400 bg-clip-text text-transparent">
          Placement Intel Portal
        </span>
        <div className="hidden sm:flex items-center gap-3 border-l border-white/10 pl-4 py-0.5">
          <div className="flex items-center gap-1.5 text-slate-400">
            <Database className="w-3.5 h-3.5" />
            <span className={`w-2 h-2 rounded-full ${dbConnected ? "bg-emerald-500 shadow-[0_0_8px_#10b981]" : "bg-rose-500 shadow-[0_0_8px_#f43f5e]"}`} />
            <span className="text-[10px]">DB</span>
          </div>
          <div className="flex items-center gap-1.5 text-slate-400">
            <Radio className="w-3.5 h-3.5" />
            <span className={`w-2 h-2 rounded-full ${redisConnected ? "bg-emerald-500 shadow-[0_0_8px_#10b981]" : "bg-rose-500 shadow-[0_0_8px_#f43f5e]"}`} />
            <span className="text-[10px]">Redis</span>
          </div>
        </div>
      </div>

      {/* User Actions & Session Profile */}
      <div className="flex items-center gap-3">
        {/* Dark/Light mode switch */}
        <button
          onClick={toggleTheme}
          className="p-2 rounded-xl border border-white/10 bg-slate-900/40 hover:bg-slate-900 text-slate-300 hover:text-white transition-all duration-300 active:scale-95 cursor-pointer"
          title="Toggle Theme"
        >
          {theme === "dark" ? <Sun className="w-4 h-4" /> : <Moon className="w-4 h-4" />}
        </button>

        {user && (
          <div className="flex items-center gap-3 border-l border-white/10 pl-3">
            <div className="flex flex-col text-right">
              <span className="text-xs font-semibold text-slate-200">{user.email}</span>
              {user.is_superuser && (
                <span className="text-[9px] text-primary flex items-center justify-end gap-1 font-semibold tracking-wide uppercase mt-0.5">
                  <Shield className="w-2.5 h-2.5" /> Admin
                </span>
              )}
            </div>
            
            <button
              onClick={logout}
              className="p-2 rounded-xl border border-white/10 bg-rose-500/10 hover:bg-rose-500/20 text-rose-400 hover:text-rose-300 transition-all duration-300 active:scale-95 cursor-pointer"
              title="Logout Session"
            >
              <LogOut className="w-4 h-4" />
            </button>
          </div>
        )}
      </div>
    </header>
  )
}
