import subprocess,json,sys
def test(goal):
    with subprocess.Popen([sys.argv[1],"app-server"],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,text=True,encoding="utf8") as proc:
        def rpc(i,method,**params):
            print(json.dumps(dict(id=i,method=method,params=params)),file=proc.stdin,flush=True)
            for line in proc.stdout:
                obj=json.loads(line)
                if 'method' in obj:
                    if 'id' in obj:raise RuntimeError(obj['method'])
                    continue
                if obj.get('id')==i:
                    if 'error' in obj: raise RuntimeError(obj['error'])
                    return obj['result']
            raise RuntimeError("server exited")
        try:
            print(rpc(1,"initialize",clientInfo=dict(name="skydive_test",version="1"),capabilities=dict(experimentalApi=True))["userAgent"][:60],flush=True)
            print('{"method":"initialized"}',file=proc.stdin,flush=True)
            thread=rpc(2,"thread/start",ephemeral=True)["thread"]["id"]
            result=rpc(3,"mcpServer/tool/call",threadId=thread,server="skydive-windows",tool="computer_delegate",arguments=dict(goal=goal))
            print(result,flush=True)
            return result.get('isError')
        finally:
            proc.stdin.close()
            try:proc.wait(3)
            except subprocess.TimeoutExpired:proc.terminate()
if __name__=="__main__":
    assert test(" ")
