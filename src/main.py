import argparse,json,csv
from pathlib import Path
from .data_loader import verify,load_cases
from .campaign import CASES,run_day

def main():
    parser=argparse.ArgumentParser(description='LIFELINE relief command')
    parser.add_argument('command',choices=['run','campaign','verify'])
    parser.add_argument('--data',default='data/master_release_v1')
    parser.add_argument('--output',default='results')
    parser.add_argument('--case'); parser.add_argument('--seed',type=int,default=62)
    parser.add_argument('--both',action='store_true')
    args=parser.parse_args(); hashes=verify(args.data)
    print('master_release_v1:',len(hashes),'CSV checksums verified')
    if args.command=='verify': return
    cases=load_cases(args.data,[args.case] if args.case else CASES)
    out=Path(args.output); details=out/'campaign_details'; details.mkdir(parents=True,exist_ok=True)
    rows=[]
    for cid,case in cases.items():
        for day in range(1,8):
            pair=[]
            for baseline in [False,True]:
                r=run_day(case,day,baseline); pair.append(r)
                name=f"{cid}_day{day}_{'baseline' if baseline else 'primary'}.json"
                (details/name).write_text(json.dumps(r,indent=2),encoding='utf-8')
                row={'case_id':cid,'day':day,'family':'baseline' if baseline else 'primary','status':r['route']['status'],'cost':r['route']['cost'],'value':r['load']['value'],'weight':r['load']['weight'],'windows':r['schedule']['count'],'alarms':len(r['alarms']['trace']),'invariants':r['invariants'],'detail':name}
                rows.append(row); print(cid,'day',day,row['family'],row['status'],'cost',row['cost'],'value',row['value'],'windows',row['windows'])
            x,y=pair
            assert x['load']['value']>=y['load']['value'] and x['schedule']['count']>=y['schedule']['count']
            assert x['alarms']['trace']==y['alarms']['trace']
            if x['route']['cost'] is not None: assert x['route']['cost']<=y['route']['cost']
    with (out/'campaign_days.csv').open('w',newline='',encoding='utf-8') as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)
    comparisons=[]
    for a,b in zip(rows[::2],rows[1::2]):
        comparisons.append({'case_id':a['case_id'],'day':a['day'],'primary_status':a['status'],'baseline_status':b['status'],'cost_saving':None if a['cost'] is None else b['cost']-a['cost'],'value_improvement':a['value']-b['value'],'extra_windows':a['windows']-b['windows'],'alarm_traces_equal':True})
    with (out/'campaign_comparison.csv').open('w',newline='',encoding='utf-8') as f:
        writer=csv.DictWriter(f,fieldnames=list(comparisons[0]));writer.writeheader();writer.writerows(comparisons)
    print('PASS:',len(rows),'daily records, paired comparisons and output invariants')

if __name__=='__main__':
    try: main()
    except (ValueError, OSError, MemoryError) as error:
        parser_message='LIFELINE input/resource error: '+str(error)
        print(parser_message)
        raise SystemExit(2)
