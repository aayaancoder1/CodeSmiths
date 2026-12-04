/** The public demo never queries the private workspace backend. */
export const chatService = {
  async sendMessage() {
    throw new Error('Sign in to ask questions about your documents. The public demo does not generate answers.');
  },
};
