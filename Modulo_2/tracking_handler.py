import json
import boto3
import os
from datetime import datetime

ses = boto3.client('ses', region_name='us-east-1')

SENDER_EMAIL = os.environ['SENDER_EMAIL']
RECIPIENT_EMAIL = os.environ['RECIPIENT_EMAIL']

def lambda_handler(event, context):
    # AGREGA ESTO AL INICIO
    #print("EVENT COMPLETO:", json.dumps(event))
    #print("BODY RAW:", event.get('body'))
    try:
        # API Gateway envía el body como string
        body = json.loads(event.get('body', '{}'))
        print("Received payload:", body)
        
        msg_type = body.get('type')
        plate     = body.get('vehicle_plate', 'N/A')
        coords    = body.get('coordinates', {})
        status    = body.get('status', 'N/A')
        timestamp = body.get('timestamp', datetime.utcnow().isoformat())

        # Validación básica
        if not msg_type:
            return response(400, {"error": "Field 'type' is required"})

        if msg_type == "Emergency":
            send_emergency_email(plate, coords, status, timestamp)

        if msg_type == "Position":
            print(f"Report sucessfull for vehicle {plate}")

        return response(200, {
            "message": "Payload processed successfully",
            "type": msg_type,
            "vehicle_plate": plate
        })

    except json.JSONDecodeError:
        return response(400, {"error": "Invalid JSON body"})
    except Exception as e:
        print(f"Error: {str(e)}")
        return response(500, {"error": "Internal server error"})


def send_emergency_email(plate, coords, status, timestamp):
    lat = coords.get('latitude', 'N/A')
    lon = coords.get('longitude', 'N/A')
    maps_url = f"https://maps.google.com/?q={lat},{lon}"

    ses.send_email(
        Source=SENDER_EMAIL,
        Destination={'ToAddresses': [RECIPIENT_EMAIL]},
        Message={
            'Subject': {
                'Data': f"🚨 EMERGENCY ALERT - Vehicle {plate}"
            },
            'Body': {
                'Html': {
                    'Data': f"""
                    <h2 style="color:red;">🚨 Emergency Alert</h2>
                    <table border="1" cellpadding="8">
                        <tr><td><b>Vehicle</b></td><td>{plate}</td></tr>
                        <tr><td><b>Status</b></td><td>{status}</td></tr>
                        <tr><td><b>Latitude</b></td><td>{lat}</td></tr>
                        <tr><td><b>Longitude</b></td><td>{lon}</td></tr>
                        <tr><td><b>Timestamp</b></td><td>{timestamp}</td></tr>
                        <tr><td><b>Location</b></td><td><a href="{maps_url}">View on Google Maps</a></td></tr>
                    </table>
                    """
                }
            }
        }
    )
    print(f"Emergency email sent for vehicle {plate}")


def response(status_code, body):
    return {
        'statusCode': status_code,
        'headers': {
            'Content-Type': 'application/json',
            'Access-Control-Allow-Origin': '*',
            # --- Cabeceras de Seguridad ---
            'X-Content-Type-Options':      'nosniff',
            'X-Frame-Options':             'DENY',
            'Strict-Transport-Security':   'max-age=31536000; includeSubDomains',
            'Content-Security-Policy': "default-src 'none'; frame-ancestors 'none'; base-uri 'none';",
            'Referrer-Policy': 'no-referrer',
            'Permissions-Policy': 'camera=(), microphone=(), geolocation=(), interest-cohort=()'
        },
        'body': json.dumps(body)
    }
    