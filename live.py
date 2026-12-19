import random, sys, tkinter as tk, threading, queue, time
from codex_test import test

code=str(random.SystemRandom().randrange(100000,1000000))
events=queue.Queue()
start=time.monotonic()
root=tk.Tk()
root.title("Skydive Bridge Test")
root.geometry("760x420+560+280")
root.configure(bg="white")
root.attributes("-topmost",True)
tk.Label(root,text="Skydive Bridge Test",bg="white",font=("Segoe UI",24)).pack(pady=32)
entry=tk.Entry(root,font=("Segoe UI",26),width=14,justify="center",bd=3)
entry.pack(pady=10)
passed=False
def verify():
    global passed
    if entry.get()==code:
        passed=True
        label.configure(text="Verified")
        print("MATCH + CLICK",code,round(time.monotonic()-start,2),flush=True)
    else:
        label.configure(text="Incorrect")
tk.Button(root,text="Verify",font=("Segoe UI",19),bg="#1254cf",fg="white",command=verify).pack(pady=15)
label=tk.Label(root,text="Waiting",bg="white",font=("Segoe UI",18))
label.pack()
def run():
    events.put(test(f"只操作 Skydive Bridge Test 窗口。在白色输入框中输入 {code}，点击 Verify，看到 Verified 立即结束。不要操作其他窗口。"))
def poll():
    if not events.empty():
        err=events.get()
        root.after(1200 if passed or err else 20000,root.destroy)
    else:
        root.after(250,poll)
root.after(450,lambda:threading.Thread(target=run,daemon=True).start())
root.after(100000,root.destroy)
poll()
root.mainloop()
sys.exit(0 if passed else 1)
