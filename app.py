"""Desktop dashboard: python app.py"""
import queue
import threading
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from diagnostics import snapshot, network_check, diagnose
from reports import export_report


class Monitor(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title('IT Support | System Monitor')
        self.geometry('950x720')
        self.minsize(760, 620)
        self.metrics, self.network = None, None
        self.events = queue.Queue()
        self.sampling = False
        self.configure(bg='#eef2f6')
        style = ttk.Style(self)
        style.theme_use('clam')
        style.configure('TFrame', background='#eef2f6')
        style.configure('TLabel', background='#eef2f6', foreground='#20334b')
        style.configure('Title.TLabel', font=('Segoe UI', 22, 'bold'))
        style.configure('Metric.TLabel', font=('Segoe UI', 20, 'bold'))
        style.configure('Treeview', rowheight=29)
        root = ttk.Frame(self, padding=20)
        root.pack(fill='both', expand=True)
        ttk.Label(root, text='IT Support / System Monitor', style='Title.TLabel').pack(anchor='w')
        ttk.Label(root, text='Local diagnostics • Read-only monitoring • Exportable reports').pack(anchor='w', pady=(4, 16))
        cards = ttk.Frame(root)
        cards.pack(fill='x')
        self.values, self.bars = {}, {}
        for i, (key, title) in enumerate([('cpu_percent','CPU'), ('memory_percent','Memory'), ('disk_percent','System disk')]):
            cards.columnconfigure(i, weight=1)
            c = ttk.LabelFrame(cards, text=title, padding=14)
            c.grid(row=0, column=i, sticky='nsew', padx=5)
            self.values[key] = ttk.Label(c, text='—', style='Metric.TLabel')
            self.values[key].pack(anchor='w')
            self.bars[key] = ttk.Progressbar(c, maximum=100)
            self.bars[key].pack(fill='x', pady=8)
        self.details = ttk.Label(root, text='Collecting system information…', wraplength=840)
        self.details.pack(fill='x', pady=16)
        actions = ttk.Frame(root)
        actions.pack(fill='x')
        self.net_button = ttk.Button(actions, text='Run DNS / TCP check', command=self.start_network)
        self.net_button.pack(side='left', padx=(0,8))
        ttk.Button(actions, text='Export report', command=self.export).pack(side='left')
        self.net_text = ttk.Label(root, text='Network checks: not run (opt-in).')
        self.net_text.pack(anchor='w', pady=10)
        ttk.Label(root, text='Diagnostic findings', font=('Segoe UI', 13, 'bold')).pack(anchor='w')
        self.table = ttk.Treeview(root, columns=('level','area','finding'), show='headings', selectmode='browse', height=6)
        for col, title, width in [('level','Level',90),('area','Area',120),('finding','Observation',550)]:
            self.table.heading(col,text=title)
            self.table.column(col,width=width,stretch=col=='finding')
        self.table.pack(fill='both', expand=True, pady=(8,0))
        self.table.bind('<<TreeviewSelect>>', self.show_action)
        self.action = ttk.Label(root, text='Select a finding to see a recommended next step.', wraplength=820)
        self.action.pack(fill='x', pady=12)
        self.status = ttk.Label(root, text='Monitoring enabled.')
        self.status.pack(anchor='w')
        self.findings = []
        self.sample()
        self.after(100, self.poll)

    def launch(self, kind, function):
        def worker():
            try: self.events.put((kind, function(), None))
            except Exception as exc: self.events.put((kind, None, type(exc).__name__))
        threading.Thread(target=worker, daemon=True).start()

    def sample(self):
        if not self.sampling:
            self.sampling = True
            self.launch('metrics', snapshot)
        self.after(2000, self.sample)

    def start_network(self):
        if not messagebox.askyesno('Network test', 'Contact example.com (DNS) and 1.1.1.1:443 (TCP)? These are external endpoints.'):
            return
        self.net_button.configure(state='disabled')
        self.net_text.configure(text='Network checks running…')
        self.launch('network', network_check)

    def poll(self):
        while True:
            try: kind, value, error = self.events.get_nowait()
            except queue.Empty: break
            if kind == 'metrics':
                self.sampling = False
                if error:
                    self.status.configure(text=f'Sampling error: {error}')
                    continue
                self.metrics = value
                for key, label in self.values.items():
                    label.configure(text=f'{value[key]:.1f}%')
                    self.bars[key]['value'] = value[key]
                self.details.configure(text=f"{value['os']} {value['os_release']}  |  RAM: {value['memory_total_gib']} GiB  |  Free system disk: {value['disk_free_gib']} GiB  |  Uptime: {value['uptime_hours']} h  |  Active interfaces: {value['active_interfaces']}")
                self.status.configure(text='Last sample: '+value['timestamp'])
            else:
                self.net_button.configure(state='normal')
                if error:
                    self.net_text.configure(text=f'Network test error: {error}')
                    continue
                self.network = value
                self.net_text.configure(text=f"DNS: {value['dns']}  |  TCP 443: {value['tcp']}  |  Connect time: {value['tcp_latency_ms']} ms")
            if self.metrics:
                findings = diagnose(self.metrics, self.network)
                if findings != self.findings:
                    self.findings = findings
                    self.table.delete(*self.table.get_children())
                    for i, f in enumerate(findings):
                        self.table.insert('', 'end', iid=str(i), values=(f['level'], f['area'], f['message']))
                    self.action.configure(text='Select a finding to see a recommended next step.')
        self.after(100, self.poll)

    def show_action(self, _event):
        selection = self.table.selection()
        if selection:
            self.action.configure(text=self.findings[int(selection[0])]['action'])

    def export(self):
        if not self.metrics:
            messagebox.showinfo('Report', 'No system snapshot available yet.')
            return
        filename = filedialog.asksaveasfilename(defaultextension='.html', filetypes=[('HTML report','*.html'),('JSON data','*.json')])
        if filename:
            try:
                export_report(filename, self.metrics, self.network, self.findings)
                messagebox.showinfo('Report', 'Report saved. Review it before sharing.')
            except (OSError, ValueError) as exc:
                messagebox.showerror('Export failed', str(exc))


if __name__ == '__main__':
    Monitor().mainloop()
