import serial
import time
SERIAL_PORT = 'COM5'  
BAUD_RATE = 9600  
# Open serial connection
ser = serial.Serial(SERIAL_PORT, BAUD_RATE, timeout=1)
REQUEST_COMMAND = "?GA1\r"  # "PR1" requests pressure from sensor #1

try:
   while True:
       # Send the command to request data
       ser.write(REQUEST_COMMAND.encode('ascii'))
       # Wait briefly for a response
       time.sleep(0.2)  
       # Read the response from the gauge
       response = ser.readline().decode('ascii').strip()
       if response:
           print(f"Pressure Reading: {response}")
       time.sleep(1)
except KeyboardInterrupt:
   print("Stopping...")
finally:
   ser.close()  # Close the serial connection