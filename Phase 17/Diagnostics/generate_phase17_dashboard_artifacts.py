from __future__ import annotations

import json
import os
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

import matplotlib.pyplot as plt

REPO_ROOT = Path(__file__).resolve().parents[1]
OUT_DIR = REPO_ROOT / 'Phase 17'
PORT = 8068
BASE = f'http://127.0.0.1:{PORT}'
EXP_ID = 'W5m__CAPPED__EFFECTIVE_N_STAR__sequential_update'


def get_json(path: str):
    with urllib.request.urlopen(BASE + path) as r:
        return json.load(r)


def ensure_server():
    proc = subprocess.Popen(
        [sys.executable, str(REPO_ROOT / 'dashboard' / 'run_dashboard.py'), '--host', '127.0.0.1', '--port', str(PORT)],
        cwd=REPO_ROOT,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
    )
    for _ in range(30):
        time.sleep(0.5)
        try:
            get_json('/api/health')
            return proc
        except Exception:
            if proc.poll() is not None:
                raise RuntimeError(f'dashboard server exited early: {proc.stderr.read()}')
    raise RuntimeError('dashboard server did not become ready in time')


def build_png(state, exp, health, out_png: Path):
    summary = exp['summary']
    points = summary.get('posterior_points', [])
    xs = list(range(len(points)))
    means = [p.get('p_hat', 0.0) for p in points]
    strengths = [p.get('alpha', 0.0) + p.get('beta', 0.0) for p in points]

    campaign = state['campaign_states']['REALDATA_GRID_RUN']
    kpis = campaign.get('kpis', {})
    hash_counts = campaign.get('hash_status_counts', {})

    fig = plt.figure(figsize=(15, 9), facecolor='#071018')
    gs = fig.add_gridspec(2, 2, height_ratios=[0.42, 0.58])

    ax0 = fig.add_subplot(gs[0, :])
    ax0.set_facecolor('#0d1117')
    ax0.axis('off')
    lines = [
        'PRISM Phase 17 Dashboard Validation Screen',
        '',
        f"Campaigns loaded: {', '.join(state['campaigns'])}",
        f"Dashboard health: {health['status']} | campaign_count={health['campaign_count']}",
        f"Selected experiment: {exp['experiment_id']}",
        f"Hash status counts (REALDATA_GRID_RUN): ok={hash_counts.get('ok',0)}, missing={hash_counts.get('missing',0)}, invalid={hash_counts.get('invalid',0)}, mismatch={hash_counts.get('mismatch',0)}",
        f"KPI avg posterior mean={kpis.get('posterior_mean_avg'):.6f} | avg variance={kpis.get('posterior_variance_avg'):.8f} | avg ci90 width={kpis.get('ci90_width_avg'):.6f} | avg ESS={kpis.get('effective_sample_size_avg'):.2f}",
        f"Experiment posterior points={len(points)} | window_minutes={summary.get('window_minutes')} | dependence_mode={summary.get('dependence_mode')} | weighting_mode={summary.get('weighting_mode')}",
        '',
        'Utility demonstrated:',
        '• campaign-level KPI overview',
        '• artifact integrity via hash verification',
        '• per-experiment trajectory drill-down',
        '• evidence-strength vs posterior behavior review',
        '• metric dictionary endpoint available for desk reviewers',
    ]
    ax0.text(0.02, 0.95, '\n'.join(lines), va='top', ha='left', color='#e5eef8', fontsize=12, family='monospace')

    ax1 = fig.add_subplot(gs[1, 0])
    ax1.set_facecolor('#0d1117')
    ax1.plot(xs, means, color='#30d5ff', linewidth=2.5)
    ax1.set_title('Posterior mean trajectory', color='white')
    ax1.set_xlabel('time bucket', color='white')
    ax1.set_ylabel('p_hat', color='white')
    ax1.tick_params(colors='white')
    for spine in ax1.spines.values():
        spine.set_color('#406080')
    ax1.grid(color='#1b3149', alpha=0.4)

    ax2 = fig.add_subplot(gs[1, 1])
    ax2.set_facecolor('#0d1117')
    ax2.plot(strengths, means, color='#63f58c', linewidth=2.5)
    ax2.set_title('Evidence strength vs posterior mean', color='white')
    ax2.set_xlabel('alpha + beta', color='white')
    ax2.set_ylabel('p_hat', color='white')
    ax2.tick_params(colors='white')
    for spine in ax2.spines.values():
        spine.set_color('#406080')
    ax2.grid(color='#1b3149', alpha=0.4)

    fig.tight_layout()
    fig.savefig(out_png, dpi=150, facecolor=fig.get_facecolor())
    plt.close(fig)


def main():
    OUT_DIR.mkdir(exist_ok=True)
    proc = ensure_server()
    try:
        health = get_json('/api/health')
        state = get_json('/api/state')
        metric_dictionary = get_json('/api/metric_dictionary')
        experiment = get_json(f'/api/experiment?campaign=REALDATA_GRID_RUN&id={EXP_ID}')

        payload = {
            'health': health,
            'state_summary': {
                'campaigns': state['campaigns'],
                'default_campaign': state['default_campaign'],
                'realdata_grid_kpis': state['campaign_states']['REALDATA_GRID_RUN'].get('kpis', {}),
                'realdata_grid_hash_status_counts': state['campaign_states']['REALDATA_GRID_RUN'].get('hash_status_counts', {}),
            },
            'metric_dictionary': metric_dictionary,
            'selected_experiment_summary': {
                'experiment_id': experiment['experiment_id'],
                'global': experiment['global'],
                'posterior_metrics': experiment['posterior_metrics'],
                'evidence_statistics': experiment['evidence_statistics'],
                'hash_check': experiment['hash_check'],
                'posterior_point_count': len(experiment['summary'].get('posterior_points', [])),
            },
        }
        out_json = OUT_DIR / 'PHASE17_DASHBOARD_VALIDATION.json'
        out_json.write_text(json.dumps(payload, indent=2), encoding='utf-8')
        build_png(state, experiment, health, OUT_DIR / 'PHASE17_DASHBOARD_VALIDATION.png')
        print(out_json)
    finally:
        proc.terminate()
        try:
            proc.wait(timeout=5)
        except subprocess.TimeoutExpired:
            proc.kill()


if __name__ == '__main__':
    main()
