from kafka import KafkaProducer
import json

# ip addr show eth0 | grep 'inet ' | awk '{print $2}' | cut -d/ -f1
# 172.22.233.188
# nc -zv 172.22.233.188 9092

# $ docker exec -it kafka kafka-console-producer.sh --broker-list kafka:9092 --topic events
# {"id":"ABC1111-1578119400-schedule-0000","added":"2025-04-30T08:58:52","changed":"2025-04-30T08:58:52","flight_number":"SEJ1602","origin":"VOBZ","destination":"VOHS","cancelled":"2020-01-06T06:50:00"}
# {"pitr":"1746206903","type":"flifo","ident":"ABC1111","dest":"VHHH","actual_off":"1578488602","estimated_on":"1578505978","ete":"17376","facility_hash":"D5A46EA72EB25728","facility_name":"","id":"ABC1111-1578119400-schedule-0000","orig":"RJAA","predicted_in":"1578506830","predicted_out":"1578478500","predicted_off":"1578487256","predicted_on":"1578506571","reg":"BLEH","scheduled_off":"1578478500","status":"X"}

# Kafka producer setup
producer = KafkaProducer(
    bootstrap_servers='localhost:9308',  # your Kafka broker's address
    value_serializer=lambda v: json.dumps(v).encode('utf-8')  # Serialize message to JSON
)

# Fake cancellation event
fake_cancel_event = {
  "id": "ABC1111-1578119400-schedule-0000",
  "added": "2025-04-30T08:58:52",
  "changed": "2025-04-30T08:58:52",
  "flight_number": "SEJ1602",
  "origin": "VOBZ",
  "destination": "VOHS",
  "cancelled": "2020-01-06T06:50:00"
}

# Send the event to the 'events' topic
producer.send('events', value=fake_cancel_event)

# Close the producer
producer.flush()
producer.close()

print("Fake event injected.")
