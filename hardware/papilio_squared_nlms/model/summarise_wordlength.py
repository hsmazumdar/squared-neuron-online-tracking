import csv, json, collections
rows = list(csv.DictReader(open('/workspace/papilio_squared_nlms/results/wordlength_per_seed.csv')))
# exp04 per-seed float reference
ref = {}
for r in csv.DictReader(open('/workspace/snn_online_v4/results/per_seed.csv')):
    if r['rank']=='2' and r['noise'] in ('0.1','0.10') and r['scenario'] in ('rotate_fast','eigdrift') and r['seed'] in ('200','201'):
        ref[(r['scenario'], r['seed'], r['unit'])] = r['avg_nrmse']
U={'sq':'squared_k1x','dual':'tworate_P1','fq':'fq_nlms'}
fl = {(r['scenario'],r['seed'],r['algo']): float(r['nrmse']) for r in rows if r['WD']=='float'}
for k,v in sorted(fl.items()): print('float check', k, round(v,6), 'exp04', ref.get((k[0],k[1],U[k[2]])))
agg = collections.defaultdict(list)
for r in rows:
    if r['WD']=='float': continue
    k=(r['scenario'], r['algo'], int(r['WD']))
    agg[k].append((float(r['nrmse']) - fl[(r['scenario'],r['seed'],r['algo'])], float(r['nrmse']), int(r['nsat']), r['diverged']))
out=[]
for k in sorted(agg):
    v=agg[k]; fm = sum(fl[(k[0],s,k[1])] for s in ('200','201'))/2
    out.append(dict(scenario=k[0], algo=k[1], WD=k[2], F=k[2]-8, float_nrmse_mean=round(fm,5), fixed_nrmse_mean=round(sum(x[1] for x in v)/len(v),5), penalty_mean=round(sum(x[0] for x in v)/len(v),5), penalty_max=round(max(x[0] for x in v),5), sat_events=sum(x[2] for x in v), diverged=[x[3] for x in v]))
    print(out[-1])
with open('/workspace/papilio_squared_nlms/results/wordlength_summary.csv','w',newline='') as f:
    w=csv.DictWriter(f, fieldnames=list(out[0].keys())); w.writeheader(); w.writerows(out)
