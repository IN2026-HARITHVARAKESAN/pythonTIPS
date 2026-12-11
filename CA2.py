"""This file contains the boiler control logic. It manages the boiler's operational states, interlock switch, and event logging."""
import time
import os
import threading
import msvcrt

class BoilerController:
    """Manage boiler state, startup, interlocks, and event logging."""

    def __init__(self, log_file="Boiler_Log.txt", phase_seconds=10):
        self._log_file = log_file
        self._phase_seconds = phase_seconds
        self._lock = threading.Lock()
        self._log_lock = threading.Lock()
        self._interlock_switch = "Open"
        self._boiler_status = "Lockout"
        self._sequence_thread = None
        self._cancel_sequence = threading.Event()

    def stop_boiler(self):
        """stop_boiler() stops the boiler and sets it to lockout state"""
        if self._boiler_status in ["Operational", "Pre-Purge", "Ignition"]:
            self._boiler_status = "Lockout"
            print("Boiler stopped. System in Lockout.")
            self.log_event("Boiler stopped. System in Lockout.")
        else:
            print("Boiler is not running.")
            
    def start_boiler(self):
        """start_boiler() initiates the boiler start sequence"""
        if self._interlock_switch != "Closed":
            print("Cannot start boiler. Close the interlock switch first.")
            return
        if self._boiler_status != "Ready":
            print("Cannot start boiler. Reset the lockout first.")
            return
        self._boiler_status = "Pre-Purge"
        print("Boiler start sequence initiated.")
        self.log_event("Boiler start sequence initiated.")

        for time_undergone in range(self._phase_seconds):
            os.system('cls')
            print(f"Pre-Purge: {10-time_undergone} seconds remaining")
            print("Press 2 to Stop or 3 to Simulate Error")

            choice = self.timed_input(1)

            if choice == "2":
                self.stop_boiler()
                return

            elif choice == "3":
                self.simulate_error()
                return

        print("Pre-Purge completed.")
        self.log_event("Pre-Purge completed.")
        self._boiler_status = "Ignition"

        for time_undergone in range(self._phase_seconds):
            os.system('cls')
            print(f"Ignition: {10-time_undergone} seconds remaining")
            choice = self.timed_input(timeout=1)
            if choice == "2":
                self.stop_boiler()
                return
            elif choice == "3":
                self.simulate_error()
                return

        print("Ignition completed.")
        self.log_event("Ignition completed.")

        self._boiler_status = "Operational"
        print("Boiler is now operational.")
        self.log_event("Boiler is now operational.")

    def simulate_error(self):
        """simulate_error() simulates an error condition in the boiler"""
        if self._boiler_status in ["Operational", "Pre-Purge", "Ignition"]:
            self._boiler_status = "Lockout"
            print("Simulated error occurred. Boiler in Lockout.")
            self.log_event("error occurred. Boiler in Lockout.")
        else:
            print("Boiler is not running. Cannot simulate error.")

    def toggle_interlock(self):
        """toggle_interlock() toggles the state of the interlock switch"""
        if self._interlock_switch == "Open":
            self._interlock_switch = "Closed"
        else:
            self._interlock_switch = "Open"

        message = f"Interlock Switch toggled to {self._interlock_switch}."
        print(message)
        self.log_event(message)

    def reset_lockout(self):
        """reset_lockout() resets the boiler to a ready state"""
        if self._interlock_switch == "Closed":
            self._boiler_status = "Ready"

            print("Boiler Status changed to Ready.")
            self.log_event("Boiler Status changed to Ready")

        else:
            print("Please close the Run Interlock switch before resetting.")

    def view_event_log(self):
        """view_event_log() displays the contents of the event log"""
        try:
            with open(self._log_file, "r") as log_file:
                print("\nEvent Log:")
                print(log_file.read())
        except FileNotFoundError:
            print("No event log found.")

    def log_event(self, message):
        """log_event() logs an event with a timestamp to the event log file"""
        if not os.path.exists(self._log_file):
            with open(self._log_file, "w") as log_file:
                log_file.write("Timestamp , Event\n")
        with open(self._log_file, "a") as log_file:
            log_file.write(f"{time.ctime()}, {message}\n")

    def timed_input(self, timeout=1):
        start_time = time.time()

        while time.time() - start_time < timeout:
            if msvcrt.kbhit():
                return msvcrt.getwch()

            time.sleep(0.05)

        return None

    def main(self):
        while True:
            print("\n========== BOILER CONTROLLER ==========")
            print("Boiler Status:", self._boiler_status)
            print("Interlock Switch:", self._interlock_switch)

            print("\n1. Start Boiler Sequence")
            print("2. Stop Boiler Sequence")
            print("3. Simulate Boiler Error")
            print("4. Toggle Run Interlock Switch")
            print("5. Reset Lockout")
            print("6. View Event Log")
            print("7. Exit Application")

            choice = input("Enter your choice (1-7): ")

            if choice == "1":
                self.start_boiler()
            elif choice == "2":
                self.stop_boiler()
            elif choice == "3":
                self.simulate_error()
            elif choice == "4":
                self.toggle_interlock()
            elif choice == "5":
                self.reset_lockout()
            elif choice == "6":
                self.view_event_log()
            elif choice == "7":
                print("Exiting Boiler Controller. Goodbye!")
                self.log_event("Application exited.")
                break
            else:
                print("Invalid choice.")

if __name__ == "__main__":
    interlock_switch = "Open"
    boiler_status = "Lockout"
    application_running = False
    app = BoilerController()
    app.main()