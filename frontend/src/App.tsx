import React from "react";
import { BrowserRouter as Router, Routes, Route } from "react-router-dom";
import ServiceSelector from "./components/ServiceSelector";
import ChatPage from "./pages/ChatPage";
import "./App.css";

function App() {
  return (
    <Router>
      <div className="App">
        <Routes>
          <Route path="/" element={<ServiceSelector />} />
          <Route path="/chat/:serviceId" element={<ChatPage />} />
        </Routes>
      </div>
    </Router>
  );
}

export default App;
