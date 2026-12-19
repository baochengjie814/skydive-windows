using System;
using System.Diagnostics;
using System.Runtime.InteropServices;
using System.Text.RegularExpressions;
using System.Threading;
using System.Windows.Automation;

class Bridge {
    [DllImport("user32.dll")] static extern bool SetForegroundWindow(IntPtr h);
    [DllImport("user32.dll")] static extern IntPtr GetForegroundWindow();
    [DllImport("user32.dll")] static extern void keybd_event(byte key,byte scan,uint flags,UIntPtr extra);
    delegate bool Visitor(IntPtr h,IntPtr unused);
    [DllImport("user32.dll")] static extern bool EnumThreadWindows(int id,Visitor f, IntPtr arg);
    [DllImport("user32.dll")] static extern bool IsWindowVisible(IntPtr h);
    static AutomationElement root;
    static AutomationElement Find(string id) {
        return root.FindFirst(TreeScope.Descendants,new PropertyCondition(AutomationElement.AutomationIdProperty,id));
    }
    static int Main(string[] args) {
        bool first;
        using(var guard=new Mutex(false,@"Local\CodexSkydiveInput",out first)){
            if(!first)return 14;
            try {return Run(args);} catch(Exception e){return 1000+(e.HResult & 65535);}
        }
    }
    static int Run(string[] args) {
        var ps=Process.GetProcessesByName("Skydive");
        if(ps.Length!=1) return 10;
        var p=ps[0];
        if(!Regex.IsMatch(p.MainModule.FileName,@"^C:\\Program Files\\WindowsApps\\OpenAI\.Codex_[\d.]+_x64__2p2nqsd0c76g0\\app\\resources\\skydive\\Skydive\.exe$",RegexOptions.IgnoreCase)) return 11;
        var h=IntPtr.Zero;
        for(int i=0;i<30 && h==IntPtr.Zero;i++){
            if(i>0)Thread.Sleep(250);
            p.Refresh();
            h=FindComposer(p);
        }
        if(h==IntPtr.Zero)return 12;
        return Submit(args,p,h);
    }
    static IntPtr FindComposer(Process p){
        var h=IntPtr.Zero;
        foreach(ProcessThread t in p.Threads){
            EnumThreadWindows(t.Id,delegate(IntPtr handle,IntPtr unused){
                if(!IsWindowVisible(handle))return true;
                root=AutomationElement.FromHandle(handle);
                if(root.Current.ProcessId!=p.Id || root.Current.ClassName!="WinUIDesktopWin32WindowClass")return true;
                if(Find("TaskText")==null && Find("Rest")==null && Find("Stop")==null)return true;
                h=handle;
                return false;
            },IntPtr.Zero);
            if(h!=IntPtr.Zero)break;
        }
        return h;
    }
    static int Submit(string[] args,Process p,IntPtr h){
        if(Find("Stop")!=null)return 14;
        var edit=Find("TaskText");
        if(edit==null) {
            var rest=Find("Rest");
            if(rest==null)return 15;
            ((InvokePattern)rest.GetCurrentPattern(InvokePattern.Pattern)).Invoke();
            Thread.Sleep(450);
            edit=Find("TaskText");
        }
        if(edit==null || edit.Current.IsOffscreen || !edit.Current.IsEnabled)return 16;
        if(edit.Current.ProcessId!=p.Id || edit.Current.ControlType!=ControlType.Edit)return 17;
        var value=(ValuePattern)edit.GetCurrentPattern(ValuePattern.Pattern);
        if(value.Current.Value!="")return 18;
        if(args.Length==0)return 0;
        var goal=args[0];
        if(args.Length!=1 || goal.Length>1500 || string.IsNullOrWhiteSpace(goal) || Regex.IsMatch(goal,@"\p{Cc}"))return 19;
        SetForegroundWindow(h);
        edit.SetFocus();
        Thread.Sleep(150);
        if(GetForegroundWindow()!=h || !edit.Current.HasKeyboardFocus || value.Current.Value!="")return 20;
        value.SetValue(goal);
        Thread.Sleep(200);
        if(Find("Stop")!=null || value.Current.Value!=goal || !edit.Current.HasKeyboardFocus || GetForegroundWindow()!=h)return 21;
        keybd_event(13,28,0,UIntPtr.Zero);
        keybd_event(13,28,2,UIntPtr.Zero);
        for(int i=0;i<80;i++){
            Thread.Sleep(125);
            if(Find("Stop")!=null){
                for(int j=0;j<140;j++){
                    Thread.Sleep(250);
                    if(Find("Stop")==null)return 2;
                }
                return 1;
            }
        }
        return 22;
    }
}
