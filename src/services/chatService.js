/** Existing local GraphRAG endpoint. No session or history endpoint exists. */
export const chatService = {
  async sendMessage(query, signal) {
    const response = await fetch('/api/ask', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ query }),
      signal,
    });
    if (!response.ok) {
      if (response.status === 503) throw new Error('The knowledge service is unavailable. Check its dependencies and retry.');
      throw new Error(`The knowledge service returned an error (${response.status}). Retry after checking the local backend.`);
    }
    const data = await response.json();
    if (!data || typeof data.answer !== 'string') throw new Error('The knowledge service returned an unexpected response.');
    return data;
  },
};
