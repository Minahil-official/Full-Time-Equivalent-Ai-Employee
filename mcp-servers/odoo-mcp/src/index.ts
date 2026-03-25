/**
 * Odoo XML-RPC MCP (Gold). Tools: odoo_ping, odoo_search_read
 */

import { createRequire } from "node:module";

import { McpServer } from "@modelcontextprotocol/sdk/server/mcp.js";
import { StdioServerTransport } from "@modelcontextprotocol/sdk/server/stdio.js";
import { z } from "zod";

const require = createRequire(import.meta.url);
const xmlrpc = require("xmlrpc") as {
  createClient: (options: { url: string }) => XmlRpcClient;
};

interface XmlRpcClient {
  methodCall: (
    method: string,
    params: unknown[],
    callback: (error: Error | null, value: unknown) => void,
  ) => void;
}

function requireEnv(name: string): string {
  const v = process.env[name]?.trim();
  if (!v) {
    throw new Error(`Missing required environment variable: ${name}`);
  }
  return v;
}

function call(client: XmlRpcClient, method: string, params: unknown[]): Promise<unknown> {
  return new Promise((resolve, reject) => {
    client.methodCall(method, params, (err, value) => {
      if (err) {
        reject(err);
      } else {
        resolve(value);
      }
    });
  });
}

function commonClient(baseUrl: string): XmlRpcClient {
  return xmlrpc.createClient({ url: `${baseUrl}/xmlrpc/2/common` });
}

function objectClient(baseUrl: string): XmlRpcClient {
  return xmlrpc.createClient({ url: `${baseUrl}/xmlrpc/2/object` });
}

const OdooSearchReadInput = z.object({
  model: z.string().min(1),
  domain_json: z.string().default("[]"),
  fields_json: z.string().default('["id"]'),
  limit: z.coerce.number().int().min(1).max(100).default(10),
});

const server = new McpServer({
  name: "ai-employee-odoo-mcp",
  version: "0.1.0",
});

server.registerTool(
  "odoo_ping",
  {
    title: "Odoo ping",
    description: "Authenticate to Odoo and return server version info.",
    inputSchema: z.object({}).shape,
  },
  async () => {
    const baseUrl = requireEnv("ODOO_URL").replace(/\/$/, "");
    const db = requireEnv("ODOO_DB");
    const user = requireEnv("ODOO_USER");
    const password = requireEnv("ODOO_PASSWORD");
    const common = commonClient(baseUrl);
    const uidUnknown = await call(common, "authenticate", [db, user, password, {}]);
    const uid = typeof uidUnknown === "number" ? uidUnknown : 0;
    if (!uid) {
      throw new Error("Odoo authentication failed");
    }
    const version = await call(common, "version", []);
    return {
      content: [
        {
          type: "text" as const,
          text: JSON.stringify({ uid, version }, null, 2),
        },
      ],
    };
  },
);

server.registerTool(
  "odoo_search_read",
  {
    title: "Odoo search_read",
    description:
      "Run execute_kw search_read on a model. domain_json and fields_json must be JSON arrays.",
    inputSchema: OdooSearchReadInput.shape,
  },
  async (args: z.infer<typeof OdooSearchReadInput>) => {
    const parsed = OdooSearchReadInput.parse(args);
    const baseUrl = requireEnv("ODOO_URL").replace(/\/$/, "");
    const db = requireEnv("ODOO_DB");
    const user = requireEnv("ODOO_USER");
    const password = requireEnv("ODOO_PASSWORD");
    let domain: unknown;
    let fields: unknown;
    try {
      domain = JSON.parse(parsed.domain_json) as unknown;
      fields = JSON.parse(parsed.fields_json) as unknown;
    } catch {
      throw new Error("domain_json and fields_json must be valid JSON");
    }
    if (!Array.isArray(domain) || !Array.isArray(fields)) {
      throw new Error("domain_json and fields_json must decode to JSON arrays");
    }
    const common = commonClient(baseUrl);
    const models = objectClient(baseUrl);
    const uidUnknown = await call(common, "authenticate", [db, user, password, {}]);
    const uid = typeof uidUnknown === "number" ? uidUnknown : 0;
    if (!uid) {
      throw new Error("Odoo authentication failed");
    }
    const rowsUnknown = await call(models, "execute_kw", [
      db,
      uid,
      password,
      parsed.model,
      "search_read",
      [domain],
      { fields, limit: parsed.limit },
    ]);
    return {
      content: [
        {
          type: "text" as const,
          text: JSON.stringify(rowsUnknown, null, 2),
        },
      ],
    };
  },
);

async function main(): Promise<void> {
  const transport = new StdioServerTransport();
  await server.connect(transport);
}

main().catch((err: unknown) => {
  console.error(err);
  process.exit(1);
});
