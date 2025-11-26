import serial
import math
import time


# ---- constants ----
HE_HIGH_P_CORR = 1.02   # correction factor for P > 1e-3 hPa
HE_LOW_P_CORR  = 5.93   # correction factor for P < 1e-4 hPa
P_HIGH_THRESH = 1e-3    # hPa
P_LOW_THRESH  = 1e-4    # hPa


# DON'T CHANGE ANYTHING IN THIS FUNCTION UNLESS YOU HAVE READ THE MANUAL
def he_correction_piecewise(P_hpa: float) -> float:
    """
    Return the helium correction factor corr(P) (dimensionless) following option C:
    - corr = 1.02 for P > 1e-3 hPa
    - corr = 5.93 for P < 1e-4 hPa
    - log10-based linear interpolation between 1e-3 and 1e-4 hPa
    """
    if P_hpa <= 0:
        raise ValueError("Pressure must be > 0")

    if P_hpa > P_HIGH_THRESH:
        return HE_HIGH_P_CORR
    if P_hpa < P_LOW_THRESH:
        return HE_LOW_P_CORR

    # interpolation on log10 axis
    logP = math.log10(P_hpa)
    log_high = math.log10(P_HIGH_THRESH)   # -3
    log_low  = math.log10(P_LOW_THRESH)    # -4
    # x runs 0 (at 1e-3) -> 1 (at 1e-4)
    x = (logP - log_high) / (log_low - log_high)
    correction_factor = HE_HIGH_P_CORR + (HE_LOW_P_CORR - HE_HIGH_P_CORR) * x
    return correction_factor

# DON'T CHANGE ANYTHING IN THIS FUNCTION UNLESS YOU HAVE READ THE MANUAL
def checksum_ok(frame: str) -> bool:
        """Verify the 3-digit checksum at the end of the telegram."""
        core = frame[:-3]
        chk_str = frame[-3:]
        try:
                chk_val = int(chk_str)
        except ValueError:
                return False
        s = sum(ord(c) for c in core) % 256
        return s == chk_val

# DON'T CHANGE ANYTHING IN THIS FUNCTION UNLESS YOU HAVE READ THE MANUAL
def decode_pressure(frame: str):
        """Decode a Pfeiffer MPT200 pressure telegram (parameter 740)."""
        frame = frame.strip('\r\n')
        if not checksum_ok(frame):
                raise ValueError("Checksum mismatch")

        addr = frame[0:3]
        param = frame[5:8]
        length = int(frame[8:10])
        data = frame[10:10+length]

        if param != '740':
                raise ValueError(f"Unexpected parameter: {param}")

        mantissa = int(data[0:4])
        exponent_field = int(data[4:6])
        exponent = exponent_field - 20
        pressure_hpa = (mantissa / 1000.0) * (10 ** exponent)


        pressure_hpa_He = pressure_hpa * he_correction_piecewise(pressure_hpa)

        return {
                "address": addr,
                "mantissa": mantissa,
                "exponent_field": exponent_field,
                "exponent": exponent,
                "pressure_hpa": pressure_hpa,
                "Helium corrected (hpa)": pressure_hpa_He,
        }

# --- main -------------------------------------------------------------
# TODO: set correct port
ser = serial.Serial(
        # Open Device Manager -> Ports (COM & LPT)
        # plug in the converter and see which COM port appears
        port='COM6',      # or '/dev/ttyUSB0' on Linux
        baudrate=9600,
        bytesize=8,
        parity='N',
        stopbits=1,
        timeout=1
)

# send query for pressure [P:740], ASCII frame: 0010074002=?106\r
# DON'T MODIFY UNLESS YOU HAVE READ THE MANUAL
bytes_to_send = bytes([48,48,49,48,48,55,52,48,48,50,61,63,49,48,54,13])

read_data = input("Press 'r' to read pressure continuously ")

while (read_data.lower() == 'r'):
        ser.write(bytes_to_send)
        print("Sent:", bytes_to_send)

        reply = ser.read_until(b'\r')
        # reply = b'0011074006100023025\r'  # Example reply for testing, DON'T CHANGE OR UNCOMMENT
        reply_str = reply.decode(errors='ignore').strip()

        # Comment out the two lines below if you do not want to see raw replies
        print("Received raw:", reply)
        print("As ASCII:", reply_str)

        if reply_str:
                try:
                        decoded = decode_pressure(reply_str)
                        print(f"\nDecoded pressure:")
                        print(f"Air/Nitrogen  {decoded['pressure_hpa']:.3e} hPa")
                        # Comment out the line below if you do not need Helium-corrected pressure
                        print(f"Helium        {decoded['Helium corrected (hpa)']:.3e} hPa")

                except Exception as e:
                        print("Decode error:", e)
        else:
                print("No response received.")
        time.sleep(1.5)  # wait 1.5s before next query
        read_data = input("Press 'r' to read pressure continuously ")
        if read_data.lower() != 'r':
                break
ser.close()
