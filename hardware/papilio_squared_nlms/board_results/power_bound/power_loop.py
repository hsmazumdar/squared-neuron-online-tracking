import ctypes, sys, time, struct, subprocess
from ctypes import wintypes
d=ctypes.WinDLL(r"C:\Windows\System32\ftd2xx.dll")
PP=sys.argv[1]; HW=sys.argv[2]
def op():
    h=ctypes.c_void_p(); st=d.FT_OpenEx(b"Dual RS232 B",2,ctypes.byref(h))
    if st: raise SystemExit("open fail %d"%st)
    d.FT_ResetDevice(h); d.FT_SetBaudRate(h,115200); d.FT_SetDataCharacteristics(h,8,0,0); d.FT_SetFlowControl(h,0,0,0); d.FT_SetTimeouts(h,100,1000); return h
def rd(h,k,to):
    out=b""; te=time.time()+to
    while len(out)<k and time.time()<te:
        q=wintypes.DWORD(); d.FT_GetQueueStatus(h,ctypes.byref(q))
        if q.value:
            b=ctypes.create_string_buffer(q.value); g=wintypes.DWORD(); d.FT_Read(h,b,q.value,ctypes.byref(g)); out+=b.raw[:g.value]
        else: time.sleep(0.01)
    return out
def wr(h,data):
    n=wintypes.DWORD(); d.FT_Write(h,data,len(data),ctypes.byref(n))
cyc={"sq":1014,"dual":1053,"fq":4190}
for des in ["sq","dual","fq"]:
    subprocess.run([PP,"-v","-f",HW+"\\ise_results\\%s_wd24\\papilio_%s_top.bit"%(des,des)],capture_output=True,timeout=30)
    h=op(); time.sleep(0.3); d.FT_Purge(h,1); wr(h,b"V"); v=rd(h,5,3)
    print(time.strftime("%H:%M:%S"),des,"loaded, version",v.hex(),"-> IDLE 20 s (read meter now)",flush=True)
    time.sleep(20)
    n=int(60*32e6/cyc[des])
    print(time.strftime("%H:%M:%S"),des,"ACTIVE loop %d updates ~60 s (read meter now)"%n,flush=True)
    t=time.time(); wr(h,b"L"+struct.pack("<I",n)); r=rd(h,5,90); el=time.time()-t
    tot=struct.unpack("<I",r[1:5])[0] if len(r)==5 else None
    print(time.strftime("%H:%M:%S"),des,"loop done reply",r[:1],"total_cycles",tot,"elapsed_s %.2f"%el,flush=True)
    d.FT_Close(h)
print(time.strftime("%H:%M:%S"),"ALL DONE",flush=True)
