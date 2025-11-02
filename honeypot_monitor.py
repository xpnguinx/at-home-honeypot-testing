#!/usr/bin/env python3
"""
WiFi Honeypot Monitor - GUI Dashboard
Real-time monitoring of honeypot activity
"""

import tkinter as tk
from tkinter import ttk, scrolledtext
import sqlite3
from datetime import datetime
import json

DB_PATH = '/home/raspbrain/Desktop/home-testing/honeypot.db'

class HoneypotMonitor:
    def __init__(self, root):
        self.root = root
        self.root.title("WiFi Honeypot Monitor - l_testing")
        self.root.geometry("1000x700")
        self.root.configure(bg='#f0f0f0')

        # Create main container
        main_frame = ttk.Frame(root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        root.columnconfigure(0, weight=1)
        root.rowconfigure(0, weight=1)

        # Title
        title_label = ttk.Label(main_frame, text="🔒 WiFi Honeypot Monitor",
                                font=('Arial', 18, 'bold'))
        title_label.grid(row=0, column=0, columnspan=2, pady=10)

        # Stats frame
        stats_frame = ttk.LabelFrame(main_frame, text="Statistics", padding="10")
        stats_frame.grid(row=1, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=5)

        self.stats_labels = {}
        stats = [
            ('total_connections', 'Total Connections:'),
            ('total_submissions', 'Login Attempts:'),
            ('unique_ips', 'Unique IP Addresses:'),
            ('last_activity', 'Last Activity:')
        ]

        for idx, (key, label) in enumerate(stats):
            ttk.Label(stats_frame, text=label, font=('Arial', 10, 'bold')).grid(
                row=idx//2, column=(idx%2)*2, sticky=tk.W, padx=5, pady=2)
            self.stats_labels[key] = ttk.Label(stats_frame, text="0",
                                               font=('Arial', 10))
            self.stats_labels[key].grid(row=idx//2, column=(idx%2)*2+1,
                                       sticky=tk.W, padx=5, pady=2)

        # Notebook for tabs
        notebook = ttk.Notebook(main_frame)
        notebook.grid(row=2, column=0, columnspan=2, sticky=(tk.W, tk.E, tk.N, tk.S),
                     pady=10)
        main_frame.rowconfigure(2, weight=1)
        main_frame.columnconfigure(0, weight=1)

        # Connections tab
        connections_frame = ttk.Frame(notebook)
        notebook.add(connections_frame, text="Connections")

        self.connections_tree = ttk.Treeview(connections_frame,
            columns=('Time', 'IP', 'User Agent', 'Path'),
            show='headings', height=15)

        self.connections_tree.heading('Time', text='Timestamp')
        self.connections_tree.heading('IP', text='IP Address')
        self.connections_tree.heading('User Agent', text='User Agent')
        self.connections_tree.heading('Path', text='Request Path')

        self.connections_tree.column('Time', width=150)
        self.connections_tree.column('IP', width=120)
        self.connections_tree.column('User Agent', width=300)
        self.connections_tree.column('Path', width=200)

        connections_scroll = ttk.Scrollbar(connections_frame, orient=tk.VERTICAL,
                                          command=self.connections_tree.yview)
        self.connections_tree.configure(yscrollcommand=connections_scroll.set)

        self.connections_tree.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        connections_scroll.grid(row=0, column=1, sticky=(tk.N, tk.S))
        connections_frame.rowconfigure(0, weight=1)
        connections_frame.columnconfigure(0, weight=1)

        # Submissions tab
        submissions_frame = ttk.Frame(notebook)
        notebook.add(submissions_frame, text="Login Attempts")

        self.submissions_tree = ttk.Treeview(submissions_frame,
            columns=('Time', 'IP', 'Type', 'Data'),
            show='headings', height=15)

        self.submissions_tree.heading('Time', text='Timestamp')
        self.submissions_tree.heading('IP', text='IP Address')
        self.submissions_tree.heading('Type', text='Type')
        self.submissions_tree.heading('Data', text='Submitted Data')

        self.submissions_tree.column('Time', width=150)
        self.submissions_tree.column('IP', width=120)
        self.submissions_tree.column('Type', width=120)
        self.submissions_tree.column('Data', width=400)

        submissions_scroll = ttk.Scrollbar(submissions_frame, orient=tk.VERTICAL,
                                          command=self.submissions_tree.yview)
        self.submissions_tree.configure(yscrollcommand=submissions_scroll.set)

        self.submissions_tree.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        submissions_scroll.grid(row=0, column=1, sticky=(tk.N, tk.S))
        submissions_frame.rowconfigure(0, weight=1)
        submissions_frame.columnconfigure(0, weight=1)

        # Live log tab
        log_frame = ttk.Frame(notebook)
        notebook.add(log_frame, text="Live Log")

        self.log_text = scrolledtext.ScrolledText(log_frame, wrap=tk.WORD,
                                                   font=('Courier', 9))
        self.log_text.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        log_frame.rowconfigure(0, weight=1)
        log_frame.columnconfigure(0, weight=1)

        # Control buttons
        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=3, column=0, columnspan=2, pady=5)

        ttk.Button(button_frame, text="Refresh",
                  command=self.refresh_data).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Clear Database",
                  command=self.clear_database).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Export Data",
                  command=self.export_data).pack(side=tk.LEFT, padx=5)

        # Auto-refresh checkbox
        self.auto_refresh = tk.BooleanVar(value=True)
        ttk.Checkbutton(button_frame, text="Auto-refresh (5s)",
                       variable=self.auto_refresh).pack(side=tk.LEFT, padx=20)

        # Status bar
        self.status_label = ttk.Label(main_frame, text="Ready",
                                     relief=tk.SUNKEN, anchor=tk.W)
        self.status_label.grid(row=4, column=0, columnspan=2,
                              sticky=(tk.W, tk.E), pady=(5, 0))

        # Initialize database if needed
        self.init_database()

        # Start auto-refresh
        self.refresh_data()
        self.auto_refresh_data()

    def init_database(self):
        """Ensure database exists"""
        try:
            conn = sqlite3.connect(DB_PATH)
            cursor = conn.cursor()
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
            tables = cursor.fetchall()
            conn.close()

            if not tables:
                self.log("Database not initialized. Start the honeypot server first.")
        except Exception as e:
            self.log(f"Database error: {e}")

    def refresh_data(self):
        """Refresh all data from database"""
        try:
            conn = sqlite3.connect(DB_PATH)
            cursor = conn.cursor()

            # Update statistics
            cursor.execute("SELECT COUNT(*) FROM connections")
            total_conn = cursor.fetchone()[0]
            self.stats_labels['total_connections'].config(text=str(total_conn))

            cursor.execute("SELECT COUNT(*) FROM submissions")
            total_sub = cursor.fetchone()[0]
            self.stats_labels['total_submissions'].config(text=str(total_sub))

            cursor.execute("SELECT COUNT(DISTINCT ip_address) FROM connections")
            unique = cursor.fetchone()[0]
            self.stats_labels['unique_ips'].config(text=str(unique))

            cursor.execute("""
                SELECT timestamp FROM connections
                ORDER BY timestamp DESC LIMIT 1
            """)
            last = cursor.fetchone()
            if last:
                last_time = datetime.fromisoformat(last[0]).strftime('%H:%M:%S')
                self.stats_labels['last_activity'].config(text=last_time)

            # Load connections
            self.connections_tree.delete(*self.connections_tree.get_children())
            cursor.execute("""
                SELECT timestamp, ip_address, user_agent, request_path
                FROM connections ORDER BY timestamp DESC LIMIT 100
            """)
            for row in cursor.fetchall():
                timestamp = datetime.fromisoformat(row[0]).strftime('%Y-%m-%d %H:%M:%S')
                self.connections_tree.insert('', 0, values=(timestamp, row[1], row[2], row[3]))

            # Load submissions
            self.submissions_tree.delete(*self.submissions_tree.get_children())
            cursor.execute("""
                SELECT timestamp, ip_address, submission_type, form_data
                FROM submissions ORDER BY timestamp DESC LIMIT 100
            """)
            for row in cursor.fetchall():
                timestamp = datetime.fromisoformat(row[0]).strftime('%Y-%m-%d %H:%M:%S')
                try:
                    form_data = json.loads(row[3])
                    data_str = ', '.join([f"{k}: {v[0]}" for k, v in form_data.items()])
                except:
                    data_str = row[3]
                self.submissions_tree.insert('', 0, values=(timestamp, row[1], row[2], data_str))

            conn.close()
            self.status_label.config(text=f"Last updated: {datetime.now().strftime('%H:%M:%S')}")

        except Exception as e:
            self.log(f"Error refreshing data: {e}")

    def auto_refresh_data(self):
        """Auto-refresh data every 5 seconds"""
        if self.auto_refresh.get():
            self.refresh_data()
        self.root.after(5000, self.auto_refresh_data)

    def clear_database(self):
        """Clear all data from database"""
        if tk.messagebox.askyesno("Confirm", "Clear all logged data?"):
            try:
                conn = sqlite3.connect(DB_PATH)
                cursor = conn.cursor()
                cursor.execute("DELETE FROM connections")
                cursor.execute("DELETE FROM submissions")
                cursor.execute("DELETE FROM dns_queries")
                conn.commit()
                conn.close()
                self.log("Database cleared")
                self.refresh_data()
            except Exception as e:
                self.log(f"Error clearing database: {e}")

    def export_data(self):
        """Export data to JSON file"""
        try:
            from tkinter import filedialog
            filename = filedialog.asksaveasfilename(
                defaultextension=".json",
                filetypes=[("JSON files", "*.json"), ("All files", "*.*")]
            )

            if filename:
                conn = sqlite3.connect(DB_PATH)
                conn.row_factory = sqlite3.Row
                cursor = conn.cursor()

                data = {
                    'connections': [],
                    'submissions': []
                }

                cursor.execute("SELECT * FROM connections")
                data['connections'] = [dict(row) for row in cursor.fetchall()]

                cursor.execute("SELECT * FROM submissions")
                data['submissions'] = [dict(row) for row in cursor.fetchall()]

                conn.close()

                with open(filename, 'w') as f:
                    json.dump(data, f, indent=2)

                self.log(f"Data exported to {filename}")
        except Exception as e:
            self.log(f"Error exporting data: {e}")

    def log(self, message):
        """Add message to live log"""
        timestamp = datetime.now().strftime('%H:%M:%S')
        self.log_text.insert(tk.END, f"[{timestamp}] {message}\n")
        self.log_text.see(tk.END)

def main():
    root = tk.Tk()
    app = HoneypotMonitor(root)
    root.mainloop()

if __name__ == '__main__':
    main()
