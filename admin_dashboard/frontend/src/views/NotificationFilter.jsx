export default function NotificationFilter({ statusFilter, setStatusFilter, channelFilter, setChannelFilter }) {
  return (
    <div className="notifications-filters">
      <div className="filter-group status-group">
        <span>Status:</span>
        <div className="filter-options-row">
          {["all", "queued", "retry", "sent", "failed"].map((status) => (
            <label key={status}>
              <input
                type="radio"
                name="status"
                value={status}
                checked={statusFilter === status}
                onChange={() => setStatusFilter(status)}
              />
              {status.charAt(0).toUpperCase() + status.slice(1)}
            </label>
          ))}
        </div>
      </div>

      <div className="filter-group channel-group">
        <span>Channel:</span>
        <div className="filter-options-row">
          {["all", "email", "sms", "whatsapp"].map((channel) => (
            <label key={channel}>
              <input
                type="radio"
                name="channel"
                value={channel}
                checked={channelFilter === channel}
                onChange={() => setChannelFilter(channel)}
              />
              {channel.toUpperCase()}
            </label>
          ))}
        </div>
      </div>
    </div>
  );
}
