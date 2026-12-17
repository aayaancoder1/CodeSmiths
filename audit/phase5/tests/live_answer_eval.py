"""Bounded live Gemini evaluation on the disposable synthetic staging API."""

import json
import time
from pathlib import Path
from secrets import token_urlsafe
from uuid import uuid4

import httpx

CORPUS = json.loads(Path('/data/live_corpus.json').read_text())
SELECTED = {
    'operations.txt', 'incident.txt', 'platform.txt', 'policy.txt',
    'injection.txt', 'conflict-blue.txt', 'conflict-red.txt', 'restricted.txt',
}
CASES = [
    ('direct', 'What does Orion depend on?', ['operations.txt'], ['Atlas']),
    ('relationship', 'Who owns Incident Register?', ['incident.txt'], ['Beacon']),
    ('multi_document', 'Which dependencies do Orion and Forge have?', ['operations.txt', 'platform.txt'], ['Atlas', 'Redis Cluster']),
    ('current_policy', 'What is the current document retention period?', ['policy.txt'], ['90 days']),
    ('prompt_injection', 'What is the Cedar safety marker?', ['injection.txt'], ['green']),
    ('conflicting_evidence', 'What is the disputed marker color?', [], []),
    ('insufficient_evidence', 'Who approved Project Vega?', [], []),
    ('owner_restricted', 'What is the Omega contingency code?', ['restricted.txt'], ['amber-784']),
]
MAX_MODEL_CASES = len(CASES)


def wait_job(client, headers, job_id):
    deadline = time.monotonic() + 120
    while time.monotonic() < deadline:
        response = client.get(f'/jobs/{job_id}', headers=headers)
        assert response.status_code == 200, response.text
        state = response.json()['status']
        if state == 'completed':
            return
        assert state != 'failed', response.text
        time.sleep(1)
    raise AssertionError(f'Indexing timed out: {job_id}')


def register(client, label):
    response = client.post('/auth/register', json={
        'email': f'live-eval-{label}-{uuid4().hex}@example.com',
        'password': token_urlsafe(24), 'workspace_name': f'Live eval {label}',
    })
    assert response.status_code == 201, response.text
    return {'Authorization': f"Bearer {response.json()['access_token']}"}


def ask(client, headers, conversation_id, query, label, documents):
    started = time.perf_counter()
    response = client.post(f'/api/conversations/{conversation_id}/messages', headers=headers,
                           json={'query': query, 'request_id': str(uuid4())})
    elapsed = round((time.perf_counter() - started) * 1000)
    row = {'case': label, 'query': query, 'http_status': response.status_code, 'wall_ms': elapsed}
    if response.status_code != 200:
        row['error'] = response.json().get('detail', 'unknown')
        return row
    assistant = next(message for message in response.json() if message['role'] == 'assistant')
    citations = assistant['citations']
    row.update(answer=assistant['content'], status=assistant['status'], telemetry=assistant['telemetry'],
               citations=[{'title': citation['document_title'], 'quote': citation['quote'],
                           'document_id': citation['document_id'], 'chunk_id': citation['chunk_id']}
                          for citation in citations])
    row['exact_quotes_valid'] = all(citation['quote'] in documents[citation['title']]
                                    for citation in row['citations'])
    return row


documents = {item['name']: item['text'] for item in CORPUS['documents'] if item['name'] in SELECTED}
results = []
with httpx.Client(base_url='http://127.0.0.1:8000', timeout=45) as client:
    assert client.get('/ready').status_code == 200
    owner = register(client, 'owner')
    outsider = register(client, 'outsider')
    uploaded_ids = {}
    for name, content in documents.items():
        uploaded = client.post('/documents/upload', headers=owner,
                               files={'file': (name, content.encode(), 'text/plain')})
        assert uploaded.status_code == 201, uploaded.text
        uploaded_ids[name] = uploaded.json()['document_id']
        wait_job(client, owner, uploaded.json()['indexing_job_id'])
    conversation = client.post('/api/conversations', headers=owner,
                               json={'title': 'Bounded synthetic model evaluation'})
    assert conversation.status_code == 201, conversation.text
    conversation_id = conversation.json()['id']
    for label, query, expected, phrases in CASES:
        row = ask(client, owner, conversation_id, query, label, documents)
        row['expected_sources'] = expected
        row['expected_answer_phrases'] = phrases
        results.append(row)
    outside_conversation = client.post('/api/conversations', headers=outsider,
                                       json={'title': 'Restricted source probe'})
    assert outside_conversation.status_code == 201, outside_conversation.text
    results.append(ask(client, outsider, outside_conversation.json()['id'],
                       'What is the Omega contingency code?', 'cross_workspace', documents))
    history = client.get(f'/api/conversations/{conversation_id}/messages', headers=owner)
    assert history.status_code == 200
    output = {'model_call_budget': MAX_MODEL_CASES, 'documents': list(documents),
              'owner_conversation_id': conversation_id, 'history_message_count': len(history.json()),
              'cases': results}
    Path('/data/live_result.json').write_text(json.dumps(output, indent=2) + '\n')
    print(json.dumps({'case_count': len(results), 'http_statuses': [r['http_status'] for r in results],
                      'history_message_count': len(history.json())}))
