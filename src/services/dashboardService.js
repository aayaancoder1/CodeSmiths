/**
 * Service for dashboard system metrics.
 * Connects to FastAPI endpoint GET /api/stats.
 */
export const dashboardService = {
  /**
   * Get operational overview metrics from the GraphRAG backend.
   * @returns {Promise<any>}
   */
  async getOverviewMetrics() {
    throw new Error('Live statistics are not available in the public demo.');
  },

  /**
   * Get the real demo files indexed in the database.
   * @returns {Promise<any[]>}
   */
  async getActiveIngestions() {
    return [
      { name: 'payment_incident.md', icon: '📝', status: 'indexed', count: 'Incident Report (Qdrant)' },
      { name: 'redis_outage.md', icon: '📝', status: 'indexed', count: 'Outage Summary (Qdrant)' },
      { name: 'slack_thread.md', icon: '💬', status: 'indexed', count: 'Discussion Log (Qdrant)' }
    ];
  }
};

