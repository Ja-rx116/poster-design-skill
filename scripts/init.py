"""Initialize a private LEARN library without replacing any existing records."""
from pathlib import Path
import hashlib
import json

root = Path(__file__).resolve().parents[1]
prompt = 'references/Poster_Design_Master_Prompt_V1.0.md'
version = '0.1.0'
manifest = {
    'name': 'poster-design-skill', 'version': version, 'mode': 'LEARN',
    'batch': 'L000', 'prompt_version': 'V1.0', 'prompt': prompt,
    'prompt_sha256': hashlib.sha256((root / prompt).read_bytes()).hexdigest(),
    'received_files': 0, 'unique_sources': 0, 'duplicate_aliases': 0,
    'split_sources': {}, 'valid_count': 0, 'analysis_count': 0, 'coverage': 0,
    'failed_ids': [], 'pending_ids': [], 'unprocessed_ids': [],
    'total_units': '0', 'default_units': '1', 'exceptions': {},
    'weight_formula': 'units_i / sum(units_valid)', 'default_weight': None,
    'exception_weight': None, 'unweighted_comparison': None,
    'first_id': 'P0001', 'next_id': 'P0001', 'next_source_id': 'F0001',
    'synthesis': False, 'design_generation_tested': False, 'decision_log': []
}
records = {
    'samples/index.json': {'version': version, 'next_id': 'P0001', 'samples': []},
    'samples/sources.json': [], 'samples/analysis.jsonl': '',
    'CHANGELOG.md': '# Local history\n\n0.1.0 · Empty library\n', 'manifest.json': manifest,
}

def main():
    if any((root / f).exists() for f in records):
        raise SystemExit('Existing library or partial records found. No files changed. Audit or restore your backup.')
    for folder in ('samples', 'assets/originals'):
        (root / folder).mkdir(parents=True, exist_ok=True)
    for name, obj in records.items():
        with (root / name).open('x', encoding='utf8', newline='\n') as out:
            out.write(obj if isinstance(obj, str) else json.dumps(obj, indent=2) + '\n')
    print('Initialized empty local library. Run python scripts/audit.py')

if __name__ == '__main__':
    main()
