import React, { useEffect, useState } from "react";
import { Routes, Route, Link, useNavigate } from "react-router-dom";
import axios from "axios";
import AlertsView from "./views/AlertsView";
import NotificationView from "./views/NotificationsView";
import SearchView from "./views/SearchView";
import DemoView from "./views/DemoView";
import HomePage from "./views/HomePage";

// URLs and Token Management
const LOGIN_URL = `${import.meta.env.VITE_API_URL}/login`;

const getAuthToken = () => {
  return localStorage.getItem("auth_token");
};

const setAuthToken = (token) => {
  localStorage.setItem("auth_token", token);
};

const removeAuthToken = () => {
  localStorage.removeItem("auth_token");
};

export default function App() {
  const [isAuthenticated, setIsAuthenticated] = useState(false);
  const navigate = useNavigate();

  const handleLogin = async (username, password) => {
    try {
      const response = await axios.post(LOGIN_URL, { username, password });
      const { access_token } = response.data;

      setAuthToken(access_token);
      setIsAuthenticated(true);
      navigate("/search");
    } catch (error) {
      alert("Login failed. Please try again.");
    }
  };

  // Handle logout
  const handleLogout = () => {
    removeAuthToken();
    setIsAuthenticated(false); // Update the state
    navigate("/"); // Redirect to the login page
  };

  useEffect(() => {
    if (getAuthToken()) {
      setIsAuthenticated(true);
    }
  }, []);

  return (
    <div className="p-4 font-sans">
      <nav className="mb-4 d-flex justify-content-between align-items-center">
        <div className="btn-group" role="group" aria-label="Navigation">
          <Link to="/" className="btn btn-primary">
            AeroAlert
          </Link>
          <Link to="/demo" className="btn btn-outline-primary">
            Demo
          </Link>
          <Link to="/search" className="btn btn-outline-primary">
            Search
          </Link>
          <Link to="/alerts" className="btn btn-outline-primary">
            Alerts
          </Link>
          <Link to="/notifications" className="btn btn-outline-primary">
            Notifications
          </Link>
        </div>
      </nav>
      <Routes>
        <Route path="/" element={<HomePage handleLogin={handleLogin} handleLogout={handleLogout} />}/>
        <Route path="/demo" element={<DemoView />} />
        <Route path="/search" element={<SearchView />} />
        <Route path="/alerts" element={<AlertsView />} />
        <Route path="/notifications" element={<NotificationView />} />
      </Routes>
    </div>
  );
}
