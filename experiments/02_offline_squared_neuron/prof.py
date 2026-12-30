import time, numpy as np, torch, sqexp
torch.set_num_threads(1)
T = sqexp.make_task(8, 0, 0.0)
for kind, ws in (("squared",[1,4,16]),("relu",[2,16,64,256])):
    for w in ws:
        t=time.time(); sqexp.train_batched(kind,w,T["Xtr"],T["ytr"],T["Xva"],T["yva"],seed=1,steps=100); print(kind,w,(time.time()-t)/100*1000,"ms/step",flush=True)
