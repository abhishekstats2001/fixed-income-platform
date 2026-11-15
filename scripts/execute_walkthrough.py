"""Execute the canonical notebook in a fresh kernel and export embedded HTML."""

import argparse
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import sys

import nbformat
from nbclient import NotebookClient
from nbconvert import HTMLExporter
from jupyter_client import KernelManager


def main():
    root = Path(__file__).resolve().parents[1]
    parser = argparse.ArgumentParser()
    parser.add_argument('--output-dir', type=Path, default=root/'notebooks')
    parser.add_argument('--notebook', default='01_M1_M2_Interactive_Walkthrough.ipynb')
    parser.add_argument('--minimum-plots', type=int, default=7)
    parser.add_argument('--date', help='Optional override for a fresh execution; source notebook unchanged unless output-dir is notebooks')
    parser.add_argument('--shock-bps', type=float)
    args = parser.parse_args()
    source = root/'notebooks'/args.notebook
    notebook = nbformat.read(source, as_version=4)
    for cell in notebook.cells:
        if cell.cell_type == 'code':
            cell.outputs = []
            cell.execution_count = None
            cell.metadata.pop('execution', None)
            if 'parameters' in cell.metadata.get('tags', []):
                if args.date is not None:
                    cell.source += '\nSELECTED_DATE = ' + repr(args.date)
                if args.shock_bps is not None:
                    cell.source += '\nSHOCK_BPS = ' + repr(args.shock_bps)
    immutable_inputs = [root/'data/history/demo.db', root/'artifacts/history_audit/history_observations.csv']
    if source.name == '09_M10_Credit_Risk_Walkthrough.ipynb':
        immutable_inputs.append(root/'data/credit/synthetic_loans.csv')
    before = {str(p.relative_to(root)): hashlib.sha256(p.read_bytes()).hexdigest() for p in immutable_inputs}
    os.environ.setdefault('MPLCONFIGDIR', str(root/'.mplconfig'))
    os.environ.setdefault('JUPYTER_RUNTIME_DIR', str(root/'.jupyter-runtime'))
    Path(os.environ['JUPYTER_RUNTIME_DIR']).mkdir(parents=True, exist_ok=True)
    # Use the interpreter running this command, independent of a system kernel.
    manager = KernelManager(kernel_name='python3')
    manager.kernel_spec.argv = [sys.executable, '-m', 'ipykernel_launcher', '-f', '{connection_file}']
    client = NotebookClient(notebook, km=manager, timeout=180, allow_errors=False,
                            resources={'metadata': {'path': str(root)}})
    try:
        client.execute()
    finally:
        if client.kc is not None:
            client.kc.stop_channels()
        if manager.has_kernel:
            manager.shutdown_kernel(now=True)
    code = [c for c in notebook.cells if c.cell_type == 'code']
    assert all(c.execution_count is not None for c in code)
    assert not any(o.output_type == 'error' for c in code for o in c.outputs)
    images = sum('image/png' in o.get('data', {}) for c in code for o in c.outputs)
    assert images >= args.minimum_plots, 'Expected visible plots in the executed walkthrough'
    after = {str(p.relative_to(root)): hashlib.sha256(p.read_bytes()).hexdigest() for p in immutable_inputs}
    assert before == after, 'Notebook must leave the archived inputs unchanged'
    # Execution timestamps and machine-specific kernel paths are not needed in saved cells.
    for cell in code:
        cell.metadata.pop('execution', None)
    notebook.metadata.kernelspec = {'name': 'python3', 'display_name': 'Python 3 (fi-platform)', 'language': 'python'}
    output = args.output_dir.resolve()
    output.mkdir(parents=True, exist_ok=True)
    nb_path = output/source.name
    nbformat.validate(notebook)
    nbformat.write(notebook, nb_path)
    exporter = HTMLExporter(template_name='lab', embed_images=True)
    body, _ = exporter.from_notebook_node(notebook)
    html_path = output/(source.stem+'.html')
    html_path.write_text(body, encoding='utf-8')
    assert 'data:image/png;base64,' in body
    receipt = {'executed_at_utc': datetime.now(timezone.utc).isoformat(),
               'code_cells': len(code), 'embedded_plots': images, 'errors': 0,
               'fresh_kernel': True, 'archived_inputs_unchanged': before == after,
               'input_sha256': before, 'date_override': args.date, 'shock_bps_override': args.shock_bps,
               'notebook': nb_path.name, 'notebook_sha256': hashlib.sha256(nb_path.read_bytes()).hexdigest(),
               'html': html_path.name, 'html_sha256': hashlib.sha256(html_path.read_bytes()).hexdigest()}
    receipt_name = 'execution_receipt.json' if source.name.startswith('01_') else source.stem+'_execution_receipt.json'
    (output/receipt_name).write_text(json.dumps(receipt, indent=2), encoding='utf-8')
    print(json.dumps(receipt, indent=2))


if __name__ == '__main__':
    main()
