"""Compare two matched SetRunner report folders without rerunning the GA."""
import argparse
import csv
import json
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt


def load_runs(folder):
    runs = {}
    for path in sorted(Path(folder).glob('*/*_genes/seed_*.json')):
        key = (path.parent.parent.name, int(path.parent.name.split('_')[0]), int(path.stem[5:]))
        runs[key] = json.loads(path.read_text(encoding='utf-8'))
    if not runs:
        raise ValueError(f'No reports found in {folder}')
    return runs


def save(fig, path):
    fig.tight_layout()
    fig.savefig(path, dpi=180)
    plt.close(fig)


def plot_group(groups, out, title):
    out.mkdir(parents=True, exist_ok=True)
    metrics = [
        ('best_so_far_error', 'Best-so-far error', 'evaluations', 'convergence', 1),
        ('best_fitness', 'Best population fitness', 'generation', 'best_fitness', 1),
        ('mean_fitness', 'Mean population fitness', 'generation', 'mean_fitness', 1),
        ('fitness_std_dev', 'Population fitness standard deviation', 'generation', 'fitness_std_dev', 1),
        ('mutation_rate', 'Mutation probability (%)', 'generation', 'mutation_rate', 100),
        ('generations_without_improvement', 'Generations without improvement', 'generation', 'stagnation', 1),
    ]
    for field, ylabel, xfield, filename, scale in metrics:
        fig, ax = plt.subplots(figsize=(9, 5))
        for label, runs in groups.items():
            x = np.array([g[xfield] for g in runs[0]['generations']])
            curves = []
            for run in runs:
                rows = run['generations']
                if not np.array_equal(x, [g[xfield] for g in rows]):
                    raise ValueError('Reports have different sampling grids')
                if field == 'generations_without_improvement':
                    last = 0
                    best = float('inf')
                    values = []
                    for g in rows:
                        if g['best_so_far_fitness'] < best:
                            best = g['best_so_far_fitness']
                            last = g['generation']
                        values.append(g['generation'] - last)
                else:
                    values = [g[field] for g in rows]
                curves.append(np.array(values, dtype=float) * scale)
            a = np.array(curves)
            mean, sd = a.mean(axis=0), a.std(axis=0, ddof=1 if len(a)>1 else 0)
            ax.plot(x, mean, label=label)
            ax.fill_between(x, mean-sd, mean+sd, alpha=.15)
        if field == 'best_so_far_error':
            ax.axhline(groups['Fixed'][0]['target_error'], linestyle='--', label='Target')
            ax.set_yscale('symlog', linthresh=1e-12)
        ax.set(xlabel='Function evaluations' if xfield=='evaluations' else 'Generation', ylabel=ylabel, title=title+' — '+ylabel)
        ax.legend(); ax.grid(alpha=.2)
        save(fig, out/(filename+'.png'))
    labels = list(groups)
    errors = [[r['best_error'] for r in groups[l]] for l in labels]
    fig, ax = plt.subplots(figsize=(7,5)); ax.boxplot(errors); ax.set_xticks(range(1,len(labels)+1), labels); ax.set_yscale('symlog', linthresh=1e-12); ax.set(ylabel='Final best-so-far error', title=title+' — solution quality'); save(fig,out/'solution_quality.png')
    hits = [[r['first_target_evaluation'] for r in groups[l] if r['first_target_evaluation'] is not None] for l in labels]
    fig, ax = plt.subplots(figsize=(7,5))
    for i, h in enumerate(hits,1):
        if h: ax.boxplot([h], positions=[i])
        else: ax.text(i,.5,'No successes',transform=ax.get_xaxis_transform(),ha='center')
    ax.set_xticks(range(1,len(labels)+1), [f'{l} ({len(h)}/{len(groups[l])})' for l,h in zip(labels,hits)]); ax.set(ylabel='Evaluations to target (successful runs only)',title=title); save(fig,out/'evaluations_to_target.png')
    fig,ax=plt.subplots(figsize=(7,5)); ax.bar(labels,[100*len(h)/len(groups[l]) for l,h in zip(labels,hits)]); ax.set(ylim=(0,100),ylabel='Success rate (%)',title=title); save(fig,out/'success_rate.png')
    return [dict(strategy=l,runs=len(groups[l]),best_error=min(e),mean_error=float(np.mean(e)),std_error=float(np.std(e,ddof=1)) if len(e)>1 else '',success_rate=100*len(h)/len(e),mean_evaluations_to_target=float(np.mean(h)) if h else '') for l,e,h in zip(labels,errors,hits)]


def main():
    p=argparse.ArgumentParser(description=__doc__); p.add_argument('fixed'); p.add_argument('adaptive'); p.add_argument('--output',default='graphs'); args=p.parse_args()
    fixed, adaptive=load_runs(args.fixed),load_runs(args.adaptive)
    if fixed.keys()!=adaptive.keys(): raise ValueError('Benchmark, dimension and seed sets must match')
    for key in fixed:
        a,b=fixed[key],adaptive[key]
        if a['adaptive_mutation'] or not b['adaptive_mutation']: raise ValueError('Expected fixed then adaptive reports')
        for field in ('initial_population','evaluation_budget','target_error','optimum_fitness'):
            if a[field]!=b[field]: raise ValueError(f'{key}: mismatch in {field}')
    out=Path(args.output); out.mkdir(parents=True,exist_ok=True); summary=[]
    for benchmark,dim in sorted({k[:2] for k in fixed}):
        keys=sorted(k for k in fixed if k[:2]==(benchmark,dim))
        groups={'Fixed':[fixed[k] for k in keys],'Adaptive':[adaptive[k] for k in keys]}
        if len(keys)!=25: print(f'Warning: {benchmark}/{dim}: {len(keys)} paired runs, not 25')
        for row in plot_group(groups,out/benchmark/f'{dim}_genes',f'{benchmark}, {dim} variables'):
            summary.append(dict(benchmark=benchmark,dimension=dim,**row))
    with (out/'summary.csv').open('w',newline='',encoding='utf-8') as f:
        writer=csv.DictWriter(f,fieldnames=list(summary[0])); writer.writeheader(); writer.writerows(summary)
    print(f'Graphs and summary saved to {out}')

if __name__=='__main__': main()
