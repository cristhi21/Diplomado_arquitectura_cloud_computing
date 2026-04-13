# Query cloudwatch

fields @timestamp, @message, event, vehicle_plate, type
| filter event = "EMERGENCY_PROCESSED"
| sort @timestamp desc