"""Synthetic caller for controlled staging dependency outage drills."""

import sys
from pathlib import Path
from secrets import token_urlsafe
from uuid import uuid4

import httpx

TOKEN_FILE = Path('/data/staging-outage-token')
with httpx.Client(base_url='http://127.0.0.1:8000', timeout=12) as client:
    if sys.argv[1] == 'register':
        response = client.post('/auth/register', json={
            'email': f'outage-{uuid4().hex}@example.com',
            'password': token_urlsafe(24), 'workspace_name': 'Synthetic outage drill',
        })
        assert response.status_code == 201, response.text
        TOKEN_FILE.write_text(response.json()['access_token'])
        print('synthetic_outage_account_registered=201')
    elif sys.argv[1] == 'probe':
        headers = {'Authorization': f'Bearer {TOKEN_FILE.read_text()}'}
        search = client.post('/api/search', headers=headers, json={'query': 'Orion depends on Atlas'})
        graph = client.get('/api/graph', headers=headers, params={'query': 'Orion'})
        print(f'search={search.status_code} graph={graph.status_code}')
        for name, response in [('search', search), ('graph', graph)]:
            if response.status_code == 503:
                print(f'{name}_error={response.json().get("detail", "unknown")}')
    elif sys.argv[1] == 'cleanup':
        TOKEN_FILE.unlink(missing_ok=True)
        print('synthetic_outage_token_removed')
    else:
        raise SystemExit('expected register, probe or cleanup')
