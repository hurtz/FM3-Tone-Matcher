import mido
import time

class FM3MidiSender:
    """
    Handles direct CoreMIDI communication with the Fractal Audio FM3.
    Requires 'mido' and 'python-rtmidi' to be installed.
    """
    def __init__(self):
        self.fm3_port_name = self._find_fm3_port()
        self.outport = None
        
        if self.fm3_port_name:
            try:
                self.outport = mido.open_output(self.fm3_port_name)
                print(f"Successfully connected to FM3 on port: {self.fm3_port_name}")
            except Exception as e:
                print(f"Error opening MIDI port: {e}")
        else:
            print("WARNING: FM3 not found in standard MIDI ports. Run in disconnected mode.")

    def _find_fm3_port(self):
        """Scans available output MIDI ports to find the FM3."""
        available_ports = mido.get_output_names()
        for port in available_ports:
            # The exact name depends on the host OS and drivers, 
            # usually containing "FM3" or "FM3 MIDI In"
            if "FM3" in port:
                return port
        return None
        
    def send_sysex_string(self, hex_string: str):
        """
        Parses a space-separated string of Hex values and sends it
        as a MIDI SysEx message to the FM3.
        """
        if not self.outport:
            print("Cannot send SysEx: No FM3 connected.")
            return False
            
        try:
            # Clean string and convert "F0 00 01 74 11 ..." to list of ints
            clean_hex = hex_string.replace('F0', '').replace('F7', '').strip()
            byte_list = [int(b, 16) for b in clean_hex.split()]
            
            # Create mido message (mido automatically adds F0/F7)
            msg = mido.Message('sysex', data=byte_list)
            self.outport.send(msg)
            print(f"SysEx Successfully Dispatched -> {hex_string}")
            return True
            
        except Exception as e:
            print(f"Failed to send SysEx. Error: {e}")
            return False

# Quick hardware test snippet
if __name__ == "__main__":
    print("Initializing FM3 MIDI Sender...")
    sender = FM3MidiSender()
    
    # Example Mock payload: Set Cab 1 Block (just an architectural mock)
    # FM3 Cygnus standard header: F0 00 01 74 11
    # You will replace the payload segment with the sniffed DynaCab params
    test_payload = "F0 00 01 74 11 02 6B 00 00 F7"
    
    print("Dispatching test payload in 2 seconds...")
    time.sleep(2)
    sender.send_sysex_string(test_payload)
