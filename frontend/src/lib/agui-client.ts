/**
 * AG-UI client configuration.
 *
 * Provides the base URL for connecting to the ag-ui-strands backend.
 * In development, Vite proxies /api to the backend on port 8000.
 */

/** Base URL for the AG-UI agent endpoint. */
export const AGENT_URL = "/api";

/** Ping endpoint for health checks. */
export const PING_URL = "/api/ping";
