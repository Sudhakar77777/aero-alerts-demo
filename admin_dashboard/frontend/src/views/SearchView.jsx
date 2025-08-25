import React, { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import Fuse from "fuse.js";
import NotificationFilter from "./NotificationFilter.jsx";
import NotificationCard from "./NotificationCard.jsx";
import "./NotificationsView.css";


export default function SearchView() {
  const [allNotifications, setAllNotifications] = useState([]);
  const [notifications, setNotifications] = useState([]);
  const [flightCombos, setFlightCombos] = useState([]);
  const [selectedCombo, setSelectedCombo] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [statusFilter, setStatusFilter] = useState("all");
  const [channelFilter, setChannelFilter] = useState("all");
  const [flippedCards, setFlippedCards] = useState({});

  const apiUrl = `${import.meta.env.VITE_API_URL}/notifications/sent`;
  const apiUrlCancelled = `${import.meta.env.VITE_API_URL}/cancelled/flights?limit=300`;
  const token = localStorage.getItem("auth_token");

  useEffect(() => {
    const fetchCombos = async () => {
      try {
        const res = await fetch(apiUrlCancelled, {
          headers: { Authorization: `Bearer ${token}` },
        });

        if (!res.ok) throw new Error("Failed to load flight combos");

        const { data } = await res.json();
        const formatted = data.map((c) => ({
          label: c.label,
          flight_id: c.flight_id,
          flight_date: c.flight_date,
        }));

        setFlightCombos(formatted);
      } catch (err) {
        console.error("Error fetching flight combos:", err);
      }
    };

    fetchCombos();
  }, []);

  const isValidDate = (value) => {
    // Checks if the input string matches the date format YYYY-MM-DD
    const regex = /^\d{4}-\d{2}-\d{2}$/;
    return regex.test(value);
  };
  
  const parseInput = (input) => {
    if (!input || typeof input !== "string") return null;
  
    // Trim and split input by common separators like spaces, commas, semicolons, or slashes
    const separators = /[\s,;]+/;
    const parts = input.trim().split(separators).filter(Boolean); // Clean up any empty parts
  
    if (parts.length === 0) return null;
  
    let flight_id = "";
    let flight_date = "";
  
    // We now check each part for whether it's a valid date or not
    for (let part of parts) {
      if (isValidDate(part)) {
        // If it's a valid date, assign it to flight_date
        flight_date = part;
      } else {
        // If it's not a date, it should be a flight_id
        flight_id = part;
      }
    }
  
    // If flight_id is missing, we leave it as an empty string
    return { flight_id: flight_id || "", flight_date: flight_date || "" };
  };

  const handleSearch = async () => {
    if (!selectedCombo) {
      setError("Please enter flight and/or date.");
      return;
    }

    setError(null);
    setLoading(true);

    let flight_id = "";
    let flight_date = "";

    const exact = flightCombos.find((f) => f.label === selectedCombo);
    if (exact) {
      flight_id = exact.flight_id;
      flight_date = exact.flight_date;
    } else {
      const fuse = new Fuse(flightCombos, { keys: ["label"], threshold: 0.4 });
      const fuzzy = fuse.search(selectedCombo);
      if (fuzzy.length > 0) {
        flight_id = fuzzy[0].item.flight_id;
        flight_date = fuzzy[0].item.flight_date;
      } else {
        const parsed = parseInput(selectedCombo);
        if (parsed) {
          flight_id = parsed.flight_id || "";
          flight_date = parsed.flight_date || "";
        } else {
          setError("Invalid input. Try 'IGO2123', '2025-11-17', or 'IGO2123,2025-11-17'.");
          setLoading(false);
          return;
        }
      }
    }

    const url = new URL(apiUrl);
    if (flight_id) url.searchParams.set("flight_id", flight_id);
    if (flight_date) url.searchParams.set("flight_date", flight_date);
    url.searchParams.set("limit", "300");

    try {
      const res = await fetch(url.toString(), {
        headers: { Authorization: `Bearer ${token}` },
      });

      if (!res.ok) throw new Error(`Search failed: ${res.status}`);
      const result = await res.json();
      const fullData = result.data || [];
      setAllNotifications(fullData);
      setNotifications(filterNotifications(fullData));
    } catch (err) {
      console.error("Search error:", err);
      setError("Search failed.");
    } finally {
      setLoading(false);
    }
  };

  const handleReset = () => {
    setSelectedCombo("");
    setAllNotifications([]);
    setNotifications([]);
    setError(null);
    setStatusFilter("all");
    setChannelFilter("all");
    setFlippedCards({});
  };

  const filterNotifications = (data, status = statusFilter, channel = channelFilter) => {
    return data.filter((n) => {
      return (
        (status === "all" || n.status.toLowerCase() === status) &&
        (channel === "all" || n.channel.toLowerCase() === channel)
      );
    });
  };

  const handleStatusFilterChange = (val) => {
    setStatusFilter(val);
    setNotifications(filterNotifications(allNotifications, val, channelFilter));
  };

  const handleChannelFilterChange = (val) => {
    setChannelFilter(val);
    setNotifications(filterNotifications(allNotifications, statusFilter, val));
  };

  const toggleFlip = (id) => {
    setFlippedCards((prev) => ({ ...prev, [id]: !prev[id] }));
  };

  return (
    <div className="notifications-container">
      <div className="notifications-header">
        <div className="notifications-header-row">
          <Link to="/" className="notifications-back-link">&larr; Home</Link>
          <h2>Search Sent Notifications</h2>
        </div>
      </div>

      {/* Search UI */}
      <div className="row g-3 mb-4 align-items-end">
        <div className="col-md-6">
          <label className="form-label">Flight + Date</label>
          <input
            className="form-control"
            list="flightComboList"
            value={selectedCombo}
            onChange={(e) => setSelectedCombo(e.target.value)}
            placeholder="e.g. IGO2123, 2025-11-17"
          />
          <datalist id="flightComboList">
            {flightCombos.map((combo, idx) => (
              <option key={idx} value={combo.label} />
            ))}
          </datalist>
        </div>
        <div className="col-md-3 d-grid">
          <button className="btn btn-primary" onClick={handleSearch} disabled={loading}>
            {loading ? "Searching..." : "Search"}
          </button>
        </div>
        <div className="col-md-3 d-grid">
          <button className="btn btn-secondary" onClick={handleReset} disabled={loading}>
            Reset
          </button>
        </div>
      </div>

      {/* Filter Bar */}
      <NotificationFilter
        statusFilter={statusFilter}
        setStatusFilter={handleStatusFilterChange}
        channelFilter={channelFilter}
        setChannelFilter={handleChannelFilterChange}
      />

      {error && <div className="alert alert-danger">{error}</div>}

      {notifications.length === 0 && !loading && !error && (
        <p className="text-muted">No notifications found. Try searching above.</p>
      )}

      {/* Notifications Grid */}
      <div className="notifications-grid">
        {notifications.map((notification) => (
          <NotificationCard
            key={notification.id}
            notification={notification}
            isFlipped={!!flippedCards[notification.id]}
            onToggle={() => toggleFlip(notification.id)}
          />
        ))}
      </div>
    </div>
  );
}
