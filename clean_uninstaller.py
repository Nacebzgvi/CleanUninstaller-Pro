import ctypes, sys, os, subprocess, shutil, winreg, tkinter as tk
from tkinter import messagebox, simpledialog

# ================= ADMIN =================
def is_admin():
    try:
        return ctypes.windll.shell32.IsUserAnAdmin()
    except:
        return False

if not is_admin():
    ctypes.windll.shell32.ShellExecuteW(
        None, "runas", sys.executable, " ".join(sys.argv), None, 1
    )
    sys.exit()

# ================= SCAN =================
UNINSTALL_PATHS = [
    (winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall"),
    (winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\WOW6432Node\Microsoft\Windows\CurrentVersion\Uninstall"),
    (winreg.HKEY_CURRENT_USER, r"SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall"),
]

def scan_programs():
    items = []
    for root, path in UNINSTALL_PATHS:
        try:
            key = winreg.OpenKey(root, path)
            for i in range(winreg.QueryInfoKey(key)[0]):
                try:
                    sub = winreg.EnumKey(key, i)
                    sk = winreg.OpenKey(key, sub)
                    name = winreg.QueryValueEx(sk, "DisplayName")[0]
                    cmd = winreg.QueryValueEx(sk, "UninstallString")[0]
                    items.append({"type": "PROGRAM", "name": name, "cmd": cmd})
                except:
                    pass
        except:
            pass
    return items

def scan_drivers():
    items = []
    try:
        out = subprocess.check_output("sc query type= driver", shell=True, text=True, errors="ignore")
        for line in out.splitlines():
            if "SERVICE_NAME" in line:
                name = line.split(":")[1].strip()
                items.append({"type": "DRIVER", "name": name})
    except:
        pass
    return items

def scan_all():
    return (
        sorted(scan_programs(), key=lambda x: x["name"].lower()) +
        sorted(scan_drivers(), key=lambda x: x["name"].lower())
    )

# ================= REMOVE =================
def remove_program(p):
    try:
        subprocess.Popen(p["cmd"], shell=True)
    except:
        pass

    paths = [
        os.environ.get("ProgramFiles"),
        os.environ.get("ProgramFiles(x86)"),
        os.environ.get("APPDATA"),
        os.environ.get("LOCALAPPDATA"),
        r"C:\ProgramData"
    ]
    for base in paths:
        if base and os.path.exists(base):
            for item in os.listdir(base):
                if p["name"].lower() in item.lower():
                    shutil.rmtree(os.path.join(base, item), ignore_errors=True)

    for root in (winreg.HKEY_LOCAL_MACHINE, winreg.HKEY_CURRENT_USER):
        try:
            base = winreg.OpenKey(root, r"SOFTWARE", 0, winreg.KEY_ALL_ACCESS)
            for i in range(winreg.QueryInfoKey(base)[0]):
                sub = winreg.EnumKey(base, i)
                if p["name"].lower() in sub.lower():
                    try:
                        winreg.DeleteKey(base, sub)
                    except:
                        pass
        except:
            pass

def remove_driver(d):
    subprocess.run(f"sc stop {d['name']}", shell=True)
    subprocess.run(f"sc delete {d['name']}", shell=True)

    sys_file = fr"C:\Windows\System32\drivers\{d['name']}.sys"
    if os.path.exists(sys_file):
        try:
            os.remove(sys_file)
        except:
            pass

    try:
        winreg.DeleteKey(
            winreg.OpenKey(
                winreg.HKEY_LOCAL_MACHINE,
                r"SYSTEM\CurrentControlSet\Services",
                0,
                winreg.KEY_ALL_ACCESS
            ),
            d["name"]
        )
    except:
        pass

# ================= UI =================
root = tk.Tk()
root.title("Clean Uninstaller")
root.geometry("640x560")
root.configure(bg="#1e1e1e")
root.resizable(False, False)

# 🔹 PENCERE İKONU (icon.ico)
try:
    root.iconbitmap("icon.ico")
except:
    pass

# 🔹 İMZA (SAĞ ÜST)
signature = tk.Label(
    root, text="by topal",
    bg="#1e1e1e", fg="#6f6f6f",
    font=("Segoe UI", 8)
)
signature.place(relx=1.0, x=-10, y=8, anchor="ne")

top = tk.Frame(root, bg="#1e1e1e")
top.pack(fill=tk.X, padx=10, pady=(25,10))

items = scan_all()
filtered = []

status_var = tk.StringVar(value="Hazır")

def refresh():
    global items
    items = scan_all()
    update_list()
    status_var.set("Yenilendi")

tk.Button(
    top, text="🔄", width=3,
    bg="#252526", fg="white", relief="flat",
    command=refresh
).pack(side=tk.LEFT, padx=(0,6))

tk.Label(
    top, text="🔍",
    bg="#252526", fg="white",
    font=("Segoe UI Symbol", 12), width=2
).pack(side=tk.LEFT, padx=(0,6))

search_var = tk.StringVar()
search = tk.Entry(
    top, textvariable=search_var,
    bg="#252526", fg="white",
    insertbackground="white",
    relief="flat", borderwidth=0,
    font=("Segoe UI", 10)
)
search.pack(side=tk.LEFT, fill=tk.X, expand=True)

listbox = tk.Listbox(
    root, font=("Segoe UI", 10),
    bg="#252526", fg="white",
    selectbackground="#007acc",
    activestyle="none"
)
listbox.pack(fill=tk.BOTH, expand=True, padx=10)

def update_list():
    listbox.delete(0, tk.END)
    filtered.clear()
    q = search_var.get().lower().strip()
    for i in items:
        label = f"[{i['type']}] {i['name']}"
        if q == "" or q in label.lower():
            filtered.append(i)
            listbox.insert(tk.END, label)

search.bind("<KeyRelease>", lambda e: update_list())

def uninstall_selected():
    sel = listbox.curselection()
    if not sel:
        return
    item = filtered[sel[0]]
    status_var.set(f"İşlem: {item['name']}")

    if item["type"] == "PROGRAM":
        remove_program(item)
    else:
        remove_driver(item)

    root.after(4000, lambda: (refresh(), status_var.set("Tamamlandı")))

tk.Button(
    root, text="Seçileni Kaldır / Sil",
    height=2, bg="#007acc", fg="white",
    relief="flat", font=("Segoe UI", 10),
    command=uninstall_selected
).pack(fill=tk.X, padx=10, pady=10)

tk.Label(
    root, textvariable=status_var,
    anchor="w", bg="#1e1e1e",
    fg="#cccccc", font=("Segoe UI", 9)
).pack(fill=tk.X, padx=10)

update_list()
root.mainloop()
