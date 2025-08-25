export default function NotificationCard({ notification, isFlipped, onToggle }) {
  return (
    <div className="notifications-card-container" onClick={onToggle}>
      <div className={`notifications-card-inner ${isFlipped ? "flipped" : ""}`}>
        
        {/* Front Side */}
        <div className="notifications-card-face notifications-card-front">
          <div className="notifications-card-header">
            <div className="notifications-header-left">
              <div className="notifications-header-item"><strong>{notification.flight_id}</strong></div>
              <div className="notifications-header-item"><strong>{notification.flight_date}</strong></div>
            </div>
            <div className="notifications-header-right">
              <span className={`notifications-channel-badge channel-${notification.channel.toLowerCase()}`}>
                {notification.channel.toUpperCase()}
              </span>
              <span className={`notifications-status-badge status-${notification.status.toLowerCase()}`}>
                {notification.status}
              </span>
            </div>
          </div>

          <div className="notifications-card-body">
            <div className="notifications-detail-item notifications-detail-item-pnr">
              <strong>PNR:</strong> {notification.pnr}
            </div>
            <div className="notifications-detail-item">
              <strong>To:</strong> {notification.first_name} {notification.last_name}
            </div>
            <div className="notifications-detail-item">
              <strong>Contact:</strong> {notification.contact_value}
            </div>
            <div className="notifications-detail-item">
              <strong>Sent At:</strong> {new Date(notification.timestamp).toLocaleString()}
            </div>
            
          </div>
        </div>

        {/* Back Side */}
        <div className="notifications-card-face notifications-card-back">
          <div className="notifications-detail-item">
            <strong>Notification ID:</strong> {notification.id}
          </div>
          <div className="notifications-detail-item">
            <strong>Booking ID:</strong> {notification.booking_id}
          </div>
          <div className="notifications-detail-item">
            <strong>Retry Count:</strong> {notification.retry_count}
          </div>
          <div className="notifications-detail-item">
            <strong>Retry At:</strong> {notification.retry_time && new Date(notification.retry_time).toLocaleString()}
          </div>
          <div className="notifications-detail-item">
            <strong>Message:</strong> {notification.error_message}
          </div>
        </div>
      </div>
    </div>
  );
}