import tkinter as tk
from tkinter import messagebox
from pymodbus.client import ModbusTcpClient
from threading import Thread
import time

class ModbusGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Modbus Polling Tool")
        self.client = None
        self.polling = False

        # IP Address Entry
        tk.Label(root, text="Modbus Host IP:").grid(row=0, column=0, sticky='e')
        self.ip_entry = tk.Entry(root)
        self.ip_entry.grid(row=0, column=1, padx=10, pady=5)

        # Port Entry
        tk.Label(root, text="Port:").grid(row=1, column=0, sticky='e')
        self.port_entry = tk.Entry(root)
        self.port_entry.insert(0, "502")
        self.port_entry.grid(row=1, column=1, padx=10, pady=5)

        # Polling Frequency
        tk.Label(root, text="Polling Frequency (1-99 sec):").grid(row=2, column=0, sticky='e')
        self.freq_entry = tk.Entry(root)
        self.freq_entry.insert(0, "1")
        self.freq_entry.grid(row=2, column=1, padx=10, pady=5)

        # Polling Options
        self.coils_var = tk.BooleanVar()
        self.registers_var = tk.BooleanVar()
        tk.Checkbutton(root, text="Read Coils", variable=self.coils_var).grid(row=3, column=0, sticky='w')
        tk.Checkbutton(root, text="Read Registers", variable=self.registers_var).grid(row=3, column=1, sticky='w')

        # Start and Stop Buttons
        self.start_button = tk.Button(root, text="Start Polling", command=self.start_polling)
        self.start_button.grid(row=4, column=0, pady=10)

        self.stop_button = tk.Button(root, text="Stop Polling", command=self.stop_polling, state='disabled')
        self.stop_button.grid(row=4, column=1, pady=10)

        # Output Text
        self.output_text = tk.Text(root, height=20, width=60)
        self.output_text.grid(row=5, column=0, columnspan=2, padx=10, pady=10)

    def start_polling(self):
        ip = self.ip_entry.get()
        port = self.port_entry.get()
        freq = self.freq_entry.get()

        if not ip:
            messagebox.showerror("Input Error", "Please enter a Modbus host IP address.")
            return

        try:
            port = int(port)
            if port < 1 or port > 65535:
                raise ValueError
        except ValueError:
            messagebox.showerror("Input Error", "Please enter a valid port number (1-65535).")
            return

        try:
            freq = int(freq)
            if freq < 1 or freq > 99:
                raise ValueError
        except ValueError:
            messagebox.showerror("Input Error", "Please enter a polling frequency between 1 and 99 seconds.")
            return

        if not self.coils_var.get() and not self.registers_var.get():
            messagebox.showerror("Input Error", "Please select at least one data type to poll.")
            return

        self.client = ModbusTcpClient(ip, port=port)
        if not self.client.connect():
            messagebox.showerror("Connection Error", "Failed to connect to Modbus host.")
            return

        self.polling_frequency = freq
        self.polling = True
        self.start_button.config(state='disabled')
        self.stop_button.config(state='normal')
        Thread(target=self.poll_loop, daemon=True).start()

    def stop_polling(self):
        self.polling = False
        self.start_button.config(state='normal')
        self.stop_button.config(state='disabled')
        if self.client:
            self.client.close()

    def poll_loop(self):
        while self.polling:
            output = []
            if self.coils_var.get():
                coils = self.client.read_coils(0, 10)
                if not coils.isError():
                    coil_values = [int(bit) for bit in coils.bits]
                    output.append("Coils: " + str(coil_values))
                else:
                    output.append("Coils: Read error")

            if self.registers_var.get():
                regs = self.client.read_holding_registers(0, 10)
                if not regs.isError():
                    output.append("Registers: " + str(regs.registers))
                else:
                    output.append("Registers: Read error")

            self.output_text.delete("1.0", tk.END)
            self.output_text.insert(tk.END, "\n".join(output))
            time.sleep(self.polling_frequency)

root = tk.Tk()
app = ModbusGUI(root)
root.mainloop()
