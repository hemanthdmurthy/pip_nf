import { 
  LayoutDashboard, 
  Code2, 
  History,
  Award
} from "lucide-react"

interface SidebarProps {
  currentTab: string
  setCurrentTab: (tab: string) => void
}

export const Sidebar: React.FC<SidebarProps> = ({ currentTab, setCurrentTab }) => {
  const menuItems = [
    { id: "analytics", label: "Dashboard", icon: <LayoutDashboard className="w-4 h-4" /> },
    { id: "assessment", label: "Skill Assessment", icon: <Award className="w-4 h-4" /> },
    { id: "problems", label: "Coding Arena", icon: <Code2 className="w-4 h-4" /> },
    { id: "submissions", label: "Submissions", icon: <History className="w-4 h-4" /> },
  ]

  return (
    <aside className="w-64 border-r border-white/10 bg-slate-950/40 backdrop-blur-md flex flex-col justify-between p-4 hidden md:flex shrink-0">
      <div className="flex flex-col gap-6">
        <div className="px-3 py-2">
          <span className="text-[10px] font-bold text-slate-500 uppercase tracking-wider">Navigation</span>
        </div>
        <nav className="flex flex-col gap-1.5">
          {menuItems.map((item) => {
            const isActive = currentTab === item.id
            return (
              <button
                key={item.id}
                onClick={() => setCurrentTab(item.id)}
                className={`flex items-center gap-3 px-4 py-2.5 rounded-xl text-sm font-medium transition-all duration-300 active:scale-[0.98] cursor-pointer ${
                  isActive 
                    ? "bg-primary text-white shadow-[0_0_12px_rgba(99,102,241,0.25)]" 
                    : "text-slate-400 hover:bg-white/5 hover:text-slate-100"
                }`}
              >
                {item.icon}
                <span>{item.label}</span>
              </button>
            )
          })}
        </nav>
      </div>

      <div className="border-t border-white/10 pt-4 px-2">
        <div className="flex items-center gap-2 text-xs text-slate-500 justify-center">
          <span>Placement Intel Portal v1.0</span>
        </div>
      </div>
    </aside>
  )
}
