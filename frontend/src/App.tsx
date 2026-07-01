import React from "react";
import { BrowserRouter as Router, Routes, Route } from "react-router-dom";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import Sidebar from "./components/Sidebar";
import Dashboard from "./pages/Dashboard";
import ResumePage from "./pages/ResumePage";
import JobIntelligence from "./pages/JobIntelligence";
import ResumeTailoring from "./pages/ResumeTailoring";

// Initialize Query Client
const queryClient = new QueryClient();

export default function App() {
  return (
    <QueryClientProvider client={queryClient}>
      <Router>
        <div className="flex bg-background min-h-screen text-primary-text font-sans">
          {/* Navigation Sidebar */}
          <Sidebar />

          {/* Main Content Area */}
          <main className="flex-1 p-8 h-screen overflow-y-auto">
            <Routes>
              <Route path="/" element={<Dashboard />} />
              <Route path="/resumes" element={<ResumePage />} />
              <Route path="/jobs" element={<JobIntelligence />} />
              <Route path="/tailor" element={<ResumeTailoring />} />
            </Routes>
          </main>
        </div>
      </Router>
    </QueryClientProvider>
  );
}
