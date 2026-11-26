import json,csv,math,statistics
from pathlib import Path
import numpy as np
from scipy.stats import linregress,t
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

def save_csv(path,rows):
    if not rows:return
    with Path(path).open('w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)

def run(output='results'):
    out=Path(output);plots=out/'plots';plots.mkdir(exist_ok=True)
    rows=list(csv.DictReader((out/'summaries.csv').open()))
    details=json.loads((out/'measurement_details.json').read_text())
    operations=[];quality=[];preprocessing=[]
    primary_ops={'A':'transitions','B':'candidate_scans','C':'windows','D':'checks'}
    for d in details:
        if d['status']!='OK':continue
        for key,value in d['counts'].items():operations.append({'module':d['module'],'experiment':d['experiment'],'instance':d['instance'],'algorithm':d['algorithm'],'counter':key,'value':value})
        quality.append({'module':d['module'],'experiment':d['experiment'],'instance':d['instance'],'algorithm':d['algorithm'],'quality_json':json.dumps(d['quality'],sort_keys=True)})
        preprocessing.append({'instance':d['instance'],'algorithm':d['algorithm'],'median_s':statistics.median(d['pre']),'mem_bytes':d['pre_mem'],'counters':json.dumps(d['pre_counts'])})
    save_csv(out/'operation_counts.csv',operations);save_csv(out/'quality_comparisons.csv',quality);save_csv(out/'preprocessing.csv',preprocessing)
    fits=[]
    for experiment in ['A-N','A-W','A-JOINT','B-GROWTH','C-GROWTH','D-GROWTH']:
        selected=[r for r in rows if r['experiment']==experiment]
        algorithms=sorted({r['algorithm'] for r in selected})
        fig,axes=plt.subplots(1,2,figsize=(9,3.4))
        for j,algorithm in enumerate(algorithms):
            group=sorted([r for r in selected if r['algorithm']==algorithm],key=lambda r:int(r['size2'] if experiment=='A-W' else r['size']))
            x=np.array([int(r['size2'] if experiment=='A-W' else r['size']) for r in group],float)
            y=np.array([float(r['median_s']) for r in group]);iqr=np.array([float(r['iqr_s']) for r in group])
            if len(x)>=5:
                for predictor,predictor_x in [('size',x)]+([('nW',x*np.array([int(r['size2']) for r in group]))] if experiment=='A-JOINT' else []):
                    fit=linregress(np.log2(predictor_x),np.log2(y));margin=t.ppf(.975,len(x)-2)*fit.stderr
                    estimated=2**(fit.intercept+fit.slope*np.log2(predictor_x))
                    fits.append({'experiment':experiment,'algorithm':algorithm,'predictor':predictor,'sizes':len(x),'slope':fit.slope,'ci_low':fit.slope-margin,'ci_high':fit.slope+margin,'r_squared':fit.rvalue**2,'mean_relative_fit_error':float(np.mean(abs(estimated-y)/y)),'largest_completed':int(x[-1]),'last_doubling_ratio':float(y[-1]/y[-2])})
            style='-o' if j==0 else '--s'
            axes[0].errorbar(x,y,yerr=iqr/2,fmt=style,color='black',label=algorithm,markersize=4)
            axes[1].plot(x,[int(r['mem_bytes'])/1024 for r in group],style,color='black',label=algorithm,markersize=4)
        for ax in axes:
            ax.set_xscale('log',base=2);ax.set_yscale('log',base=2);ax.grid(True,alpha=.18);ax.set_xlabel('Capacity W (weight units)' if experiment=='A-W' else ('Locations V (count)' if experiment=='B-GROWTH' else 'Input elements (count)'));ax.legend(fontsize=6)
        axes[0].set_ylabel('Solve time (seconds), median of 5');axes[1].set_ylabel('Incremental Python peak (KiB)')
        fig.suptitle(experiment+' — solve time and auxiliary memory',fontsize=11);fig.tight_layout();fig.savefig(plots/(experiment+'.png'),dpi=220);plt.close(fig)
    save_csv(out/'growth_fits.csv',fits)
    comparisons=[]
    for r in rows:
        if r['algorithm'] not in ['LifelineCapacityDP','LifelineArrayDijkstra','LifelineFinishFirst','LifelinePriorityBuckets']:continue
        other=next((x for x in rows if x['instance']==r['instance'] and x['algorithm']!=r['algorithm']),None)
        if other:comparisons.append({'experiment':r['experiment'],'instance':r['instance'],'module':r['module'],'baseline_over_primary_time':float(other['median_s'])/float(r['median_s']),'primary_total_s':float(r['median_s'])+float(r['preprocessing_s']),'baseline_total_s':float(other['median_s'])+float(other['preprocessing_s'])})
    save_csv(out/'comparison_tables.csv',comparisons)
    print('Created',len(fits),'growth fits and six monochrome plot panels')

if __name__=='__main__':run()
