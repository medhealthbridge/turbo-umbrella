// Sign in and out. The only endpoint that does not require a session.
import { json, readBody, passwordMatches, issueToken, sessionCookie, clearCookie, authed } from "./_lib.js";
import { configured as dbConfigured, db } from "./_db.js";

// Sign-in limits: per address, and across all addresses so a spread-out
// guessing run is slowed too. Both over a rolling 15 minutes.
const WINDOW = "15 minutes";
const PER_IP = 10;
const OVERALL = 100;

function clientIp(req) {
  // Vercel sets x-forwarded-for; its first entry is the client.
  const fwd = String(req.headers["x-forwarded-for"] || "").split(",")[0].trim();
  return (fwd || String(req.headers["x-real-ip"] || "") || "unknown").slice(0, 64);
}

async function limited(ip) {
  const rows = await db(
    `select count(*) filter (where ip = $1)::int as mine, count(*)::int as everyone
       from autopost_login_failures where at > now() - $2::interval`,
    [ip, WINDOW]
  );
  return rows[0].mine >= PER_IP || rows[0].everyone >= OVERALL;
}

export default async function handler(req, res) {
  if (req.method === "GET") {
    const missing = [];
    if (!process.env.PANEL_PASSWORD) missing.push("PANEL_PASSWORD");
    if (!dbConfigured()) missing.push("DATABASE_URL");
    return json(res, 200, {
      authed: authed(req),
      configured: missing.length === 0,
      missing,
      github: Boolean(process.env.GITHUB_TOKEN),
    });
  }
  if (req.method === "DELETE") {
    res.setHeader("set-cookie", clearCookie());
    return json(res, 200, { authed: false });
  }
  if (req.method !== "POST") return json(res, 405, { error: "Method not allowed." });

  if (!process.env.PANEL_PASSWORD) {
    return json(res, 503, {
      error: "PANEL_PASSWORD is not set on this deployment. Add it in Vercel → Settings → Environment Variables, then redeploy.",
    });
  }

  const ip = clientIp(req);
  const tracked = dbConfigured();
  if (tracked && (await limited(ip))) {
    res.setHeader("retry-after", "900");
    return json(res, 429, { error: "Too many wrong passwords. Wait 15 minutes and try again." });
  }

  const body = await readBody(req);
  // A deliberate pause: makes guessing the password over the network slow.
  await new Promise((r) => setTimeout(r, 400));
  if (!passwordMatches(body.password)) {
    if (tracked) {
      await db("insert into autopost_login_failures (ip) values ($1)", [ip]);
      await db("delete from autopost_login_failures where at < now() - interval '1 day'");
    }
    return json(res, 401, { error: "Wrong password." });
  }
  if (tracked) await db("delete from autopost_login_failures where ip = $1", [ip]);
  res.setHeader("set-cookie", sessionCookie(issueToken()));
  return json(res, 200, { authed: true });
}
