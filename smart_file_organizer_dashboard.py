import os
import shutil
import hashlib
import threading
import customtkinter as ctk
from tkinter import filedialog, messagebox
from tkinterdnd2 import TkinterDnD
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

stats={
"PDF":0,
"Images":0,
"Documents":0,
"Code":0,
"Others":0
}

size_stats={
"Small":0,
"Medium":0,
"Large":0
}

duplicates=[]
largest_file=("None",0)

def log_action(msg):
    with open("log.txt","a") as f:
        f.write(msg+"\n")

def file_hash(path):
    try:
        with open(path,'rb') as f:
            return hashlib.md5(f.read()).hexdigest()
    except:
        return None

def classify(ext):

    if ext==".pdf":
        return "PDF"

    elif ext in [".jpg",".jpeg",".png"]:
        return "Images"

    elif ext in [".txt",".doc",".docx"]:
        return "Documents"

    elif ext in [".py",".c",".cpp"]:
        return "Code"

    else:
        return "Others"

def classify_size(size):

    if size < 1000000:
        size_stats["Small"]+=1
        return "Small"

    elif size < 50000000:
        size_stats["Medium"]+=1
        return "Medium"

    else:
        size_stats["Large"]+=1
        return "Large"

def organize(folder):

    hashes={}
    files=os.listdir(folder)

    for file in files:

        path=os.path.join(folder,file)

        if not os.path.isfile(path):
            continue

        size=os.path.getsize(path)

        global largest_file

        if size > largest_file[1]:
            largest_file=(file,size)

        classify_size(size)

        ext=os.path.splitext(file)[1].lower()

        category=classify(ext)

        stats[category]+=1

        dest=os.path.join(folder,category)

        if not os.path.exists(dest):
            os.makedirs(dest)

        try:

            shutil.move(path,os.path.join(dest,file))
            log_action(f"Moved {file} → {category}")

        except Exception as e:

            log_action(f"Error moving {file}: {str(e)}")

        h=file_hash(os.path.join(dest,file))

        if h:

            if h in hashes:
                duplicates.append(file)

            else:
                hashes[h]=file

    update_stats()

def select_folder():

    folder=filedialog.askdirectory()

    if folder:
        threading.Thread(target=organize,args=(folder,)).start()

def update_stats():

    text=f"""
PDF: {stats['PDF']}
Images: {stats['Images']}
Documents: {stats['Documents']}
Code: {stats['Code']}
Others: {stats['Others']}

File Sizes
Small: {size_stats['Small']}
Medium: {size_stats['Medium']}
Large: {size_stats['Large']}

Largest File
{largest_file[0]} ({largest_file[1]} bytes)

Duplicates Found: {len(duplicates)}
"""

    stats_label.configure(text=text)

def open_dashboard():

    dash=ctk.CTkToplevel(root)
    dash.title("Real-Time Analytics Dashboard")
    dash.geometry("600x500")

    fig,ax=plt.subplots()

    labels=list(stats.keys())
    values=list(stats.values())

    ax.bar(labels,values)
    ax.set_title("File Type Distribution")

    canvas=FigureCanvasTkAgg(fig,master=dash)
    canvas.get_tk_widget().pack()
    canvas.draw()

def drop(event):

    folder=event.data

    if os.path.isdir(folder):
        threading.Thread(target=organize,args=(folder,)).start()

class MonitorHandler(FileSystemEventHandler):

    def on_created(self,event):

        if not event.is_directory:

            folder=os.path.dirname(event.src_path)

            organize(folder)

def start_monitor():

    downloads=os.path.expanduser("~/Downloads")

    event_handler=MonitorHandler()

    observer=Observer()

    observer.schedule(event_handler,downloads,recursive=False)

    observer.start()

    messagebox.showinfo("Monitoring","Downloads auto organizing enabled")

root=TkinterDnD.Tk()

app=ctk.CTkFrame(root)
app.pack(fill="both",expand=True)

root.title("Smart File Organizer 2026")
root.geometry("850x600")

title=ctk.CTkLabel(app,text="Smart File Organizer",font=("Segoe UI",32))
title.pack(pady=20)

btn1=ctk.CTkButton(app,text="Select Folder",command=select_folder)
btn1.pack(pady=10)

btn2=ctk.CTkButton(app,text="Start Downloads Monitor",command=start_monitor)
btn2.pack(pady=10)

btn3=ctk.CTkButton(app,text="Open Analytics Dashboard",command=open_dashboard)
btn3.pack(pady=10)

drop_area=ctk.CTkLabel(app,text="Drag Folder Here",width=400,height=120)
drop_area.pack(pady=20)

drop_area.drop_target_register("DND_Files")
drop_area.dnd_bind("<<Drop>>",drop)

stats_label=ctk.CTkLabel(app,text="Statistics will appear here",justify="left")
stats_label.pack(pady=20)

exit_btn=ctk.CTkButton(app,text="Exit",command=root.destroy)
exit_btn.pack(pady=20)

root.mainloop()
