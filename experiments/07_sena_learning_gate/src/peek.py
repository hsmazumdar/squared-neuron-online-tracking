import json,glob,sys
for f in sorted(glob.glob(sys.argv[1]+'/*.json')):
    r=json.load(open(f))
    print(r['task'],r['seed'],list(r['errors']) if r['errors'] else '', f"{r['runtime_s']:.0f}s")
    for k,a in r['arms'].items():
        c=a['curve']; acc=[x.get('acc') for x in c if x.get('acc') is not None]
        ho=sum(x['hid_open_elig'] for x in c); he=sum(x['hid_elig'] for x in c)
        oo=sum(x['out_open_elig'] for x in c); oe=sum(x['out_elig'] for x in c)
        hw=sum(x['hid_writes'] for x in c); ow=sum(x['out_writes'] for x in c)
        print(f"  {k:7s} final={a['final_acc']:.3f} curve_last={acc[-1]:.3f} hidrate={ho/max(he,1):.3f} outrate={oo/max(oe,1):.3f} hidW={hw} outW={ow}")
