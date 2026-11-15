"""Standalone research validation figure; rates/errors in basis points."""
import json
from pathlib import Path
from datetime import date
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
root=Path(__file__).resolve().parents[1]
out=root/'artifacts/completion/curves'
summary=json.loads((out/'summary.json').read_text())
rows=[json.loads(p.read_text()) for p in sorted(out.glob('20??-??-??.json'))]
fig,axes=plt.subplots(2,2,figsize=(13,8),constrained_layout=True)
colours={'linear':'#1874a5','cubic':'#b06010','ns':'#16816a','nss':'#7046ad'}
for method in ('ns','nss'):
    axes[0,0].plot([date.fromisoformat(r['date']) for r in rows],[r['in_sample'][method]['rmse_bps'] for r in rows],label=method.upper(),color=colours[method],lw=1)
axes[0,0].set_title('In-sample quote RMSE (bp)');axes[0,0].legend()
methods=list(colours)
axes[0,1].bar([m.upper() for m in methods],[summary['metrics'][m]['held_out_5y_rmse_bps'] for m in methods],color=list(colours.values()))
axes[0,1].set_title('Held-out 5Y quote RMSE (bp)')
for method in methods:
    axes[1,0].plot(summary['stress_dates'],[next(r for r in rows if r['date']==d)['sensitivity'][method]['quote_zero_change_bps'] for d in summary['stress_dates']],marker='o',label=method.upper(),color=colours[method])
axes[1,0].set_title('Largest zero-rate move after a 1bp input shock (bp)');axes[1,0].legend()
counts=summary['selection_counts']
axes[1,1].bar([m.upper() for m in counts],list(counts.values()),color='#384f70')
axes[1,1].set_title('Selected research method / NONE = all need review')
for ax in axes.flat:ax.grid(axis='y',alpha=.2)
fig.suptitle('M2 validation: 65 dates across 2010–2025\n64 quarter ends + March 2020 stress; synthetic par curves, no live-pricing approval')
fig.savefig(out/'validation_summary.png',dpi=160)
fig.savefig(out/'validation_summary.pdf')
plt.close(fig)
