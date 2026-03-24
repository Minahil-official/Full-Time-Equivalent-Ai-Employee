/**
 * SMTP email MCP server for Claude Code (Silver tier).
 * Configure via environment variables; see README.md.
 */

import * as fs from "node:fs";
import * as path from "node:path";

import { McpServer } from "@modelcontextprotocol/sdk/server/mcp.js";
import { StdioServerTransport } from "@modelcontextprotocol/sdk/server/stdio.js";
import nodemailer from "nodemailer";
import { z } from "zod";

const SendEmailInput = z.object({
  to: z.string().min(1),
  subject: z.string().min(1),
  body: z.string().min(1),
  /** Required when EMAIL_REQUIRE_APPROVAL=true: basename without .md in vault Approved/ */
  approval_slug: z.string().optional(),
});

function envBool(name: string, defaultValue: boolean): boolean {
  const v = process.env[name];
  if (v === undefined) {
    return defaultValue;
  }
  return ["1", "true", "yes", "on"].includes(v.toLowerCase());
}

function requireEnv(name: string): string {
  const v = process.env[name]?.trim();
  if (!v) {
    throw new Error(`Missing required environment variable: ${name}`);
  }
  return v;
}

function resolveApprovalPath(vaultRoot: string, slug: string): string {
  const trimmed = slug.trim();
  if (!trimmed || trimmed !== path.basename(trimmed) || trimmed.includes("..")) {
    throw new Error("approval_slug must be a single filename (no path or ..)");
  }
  const safe = trimmed;
  const withPrefix = path.join(vaultRoot, "Approved", `APPROVAL_${safe}.md`);
  const plain = path.join(vaultRoot, "Approved", safe.endsWith(".md") ? safe : `${safe}.md`);
  if (fs.existsSync(withPrefix)) {
    return withPrefix;
  }
  if (fs.existsSync(plain)) {
    return plain;
  }
  throw new Error(
    `No approval file for slug "${slug}". Expected Approved/APPROVAL_${safe}.md or Approved/${safe}.md`,
  );
}

const server = new McpServer({
  name: "ai-employee-email-mcp",
  version: "0.1.0",
});

server.registerTool(
  "send_email",
  {
    title: "Send email",
    description:
      "Send one email via SMTP. Respects DRY_RUN. If EMAIL_REQUIRE_APPROVAL=true, pass approval_slug matching a file in the vault Approved/ folder.",
    inputSchema: SendEmailInput.shape,
  },
  async (args: z.infer<typeof SendEmailInput>) => {
    const parsed = SendEmailInput.parse(args);
    const dryRun = envBool("DRY_RUN", false);
    const requireApproval = envBool("EMAIL_REQUIRE_APPROVAL", true);
    const vaultRoot = process.env.AI_EMPLOYEE_VAULT?.trim();

    if (requireApproval) {
      if (!vaultRoot) {
        throw new Error("EMAIL_REQUIRE_APPROVAL is set but AI_EMPLOYEE_VAULT is missing");
      }
      if (!parsed.approval_slug?.trim()) {
        throw new Error("approval_slug is required when EMAIL_REQUIRE_APPROVAL=true");
      }
      resolveApprovalPath(vaultRoot, parsed.approval_slug.trim());
    }

    if (dryRun) {
      return {
        content: [
          {
            type: "text" as const,
            text: `[DRY_RUN] Would send email to ${parsed.to} subject="${parsed.subject}"`,
          },
        ],
      };
    }

    const host = requireEnv("SMTP_HOST");
    const port = Number(requireEnv("SMTP_PORT"));
    const user = requireEnv("SMTP_USER");
    const pass = requireEnv("SMTP_PASS");
    const from = requireEnv("EMAIL_FROM");
    const secure = envBool("SMTP_SECURE", port === 465);

    const transporter = nodemailer.createTransport({
      host,
      port,
      secure,
      auth: { user, pass },
    });

    const info = await transporter.sendMail({
      from,
      to: parsed.to,
      subject: parsed.subject,
      text: parsed.body,
    });

    return {
      content: [
        {
          type: "text" as const,
          text: `Sent. messageId=${String(info.messageId ?? "")}`,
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
