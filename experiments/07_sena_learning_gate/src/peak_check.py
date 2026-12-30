import json,glob,numpy as np
for task in ["xor2d","mnist16","symmetry"]:
    for arm in ["peaked","random","open","det"]:
        mx=[];fin=[];ep=[];last=[]
        for f in glob.glob(f'results/raw/{task}_s*.json'):
            c=json.load(open(f))['arms'][arm]['curve']; a=np.array([x['acc'] for x in c if x.get('acc') is not None])
            mx.append(a.max()); ep.append(int(a.argmax())+1); last.append(a[-1])
        print(task,arm,f"max_curve={np.mean(mx):.3f} argmax_epoch_median={np.median(ep)} last_curve={np.mean(last):.3f}")
