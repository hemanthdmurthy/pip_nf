import { BrowserRouter as Router, Routes, Route } from "react-router-dom"
import LandingPage from "@/pages/LandingPage"
import ProblemSolvingPage from "@/pages/ProblemSolvingPage"
import DashboardPage from "@/pages/DashboardPage"
import AdminPanelPage from "@/pages/AdminPanelPage"

function App() {
  return (
    <Router>
      <Routes>
        <Route path="/" element={<LandingPage />} />
        <Route path="/dashboard" element={<DashboardPage />} />
        <Route path="/problems/:id" element={<ProblemSolvingPage />} />
        <Route path="/admin" element={<AdminPanelPage />} />
      </Routes>
    </Router>
  )
}

export default App
