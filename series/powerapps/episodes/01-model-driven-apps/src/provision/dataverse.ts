// Minimal Dataverse Web API client. fetch is injected so tests (and --dry-run) never touch the network.

export type FetchLike = (url: string, init: { method: string; headers: Record<string, string>; body?: string }) => Promise<{
  status: number;
  headers: { get(name: string): string | null };
  text(): Promise<string>;
}>;

export interface DvResponse {
  status: number;
  entityId: string | null; // GUID parsed from the OData-EntityId header on create
  body: any;
}

export class DataverseError extends Error {
  readonly status: number;
  constructor(status: number, method: string, path: string, detail: string) {
    super(`${method} ${path} -> ${status}: ${detail}`);
    this.status = status;
  }
}

const GUID = /\(([0-9a-fA-F-]{36})\)\s*$/;

export function idFromEntityIdHeader(header: string | null): string | null {
  if (!header) return null;
  const m = GUID.exec(header);
  return m ? m[1].toLowerCase() : null;
}

export class DataverseClient {
  private readonly base: string;
  private readonly token: string;
  private readonly fetchFn: FetchLike;
  retries = 6;
  retryDelayMs = 5000;

  constructor(orgUrl: string, token: string, fetchFn: FetchLike, apiVersion = "v9.2") {
    this.base = `${orgUrl.replace(/\/+$/, "")}/api/data/${apiVersion}/`;
    this.token = token;
    this.fetchFn = fetchFn;
  }

  async request(method: string, path: string, body?: unknown, extraHeaders: Record<string, string> = {}): Promise<DvResponse> {
    const headers: Record<string, string> = {
      Authorization: `Bearer ${this.token}`,
      Accept: "application/json",
      "OData-MaxVersion": "4.0",
      "OData-Version": "4.0",
      ...extraHeaders,
    };
    if (body !== undefined) headers["Content-Type"] = "application/json; charset=utf-8";
    let res, text, parsed;
    for (let attempt = 1; ; attempt++) {
      res = await this.fetchFn(this.base + path, { method, headers, body: body === undefined ? undefined : JSON.stringify(body) });
      text = await res.text();
      parsed = text ? safeJson(text) : null;
      if (res.status < 400) break;
      const detail = parsed?.error?.message ?? text.slice(0, 300);
      // Seen in the lab (23 Nov 2026): a column POST right after its table was created can fail with
      // 400 "An unexpected error occurred." and succeed when sent again a few seconds later.
      if (res.status === 400 && /unexpected error occurred/i.test(detail) && attempt < this.retries) {
        await new Promise((r) => setTimeout(r, this.retryDelayMs));
        continue;
      }
      throw new DataverseError(res.status, method, path, detail);
    }
    return { status: res.status, entityId: idFromEntityIdHeader(res.headers.get("OData-EntityId")), body: parsed };
  }

  /** GET that returns null on 404 instead of throwing (used to make every step idempotent). */
  async tryGet(path: string): Promise<any | null> {
    try {
      return (await this.request("GET", path)).body;
    } catch (e) {
      if (e instanceof DataverseError && e.status === 404) return null;
      throw e;
    }
  }

  /** First row of a collection query, or null. */
  async first(path: string): Promise<any | null> {
    const body = await this.request("GET", path);
    return body.body?.value?.[0] ?? null;
  }
}

function safeJson(text: string): any {
  try {
    return JSON.parse(text);
  } catch {
    return null;
  }
}

export const odataString = (s: string) => `'${s.replace(/'/g, "''")}'`;
