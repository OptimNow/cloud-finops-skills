# Privacy policy - Cloud FinOps Skill & MCP

Last updated: 9 November 2026. Publisher: OptimNow (<https://optimnow.io>).

This policy covers the three ways the Cloud FinOps library reaches you:

1. **The skill files** - this repository, the Claude plugin built from it, the release
   zip, and the copies `install.sh` writes for other tools.
2. **The hosted MCP connector** at `https://mcp.optimnow.io/mcp` (served by the
   Fly.io app `cloud-finops-mcp`; its former `cloud-finops-mcp.fly.dev` address still
   answers and is covered by the same terms).
3. **The `cloud-finops-mcp` package** from PyPI, which runs the same server on your
   own machine.

## What is collected

**Skill files: nothing.** They are static markdown. They run no code, make no network
request, set no cookie and carry no credential. The playbooks contain detection queries
you run yourself in your own cloud account; nothing in the library reads a cloud
account. If your session also holds a tool that reads your cloud account or your cost
data, that tool is yours and follows its own provider's terms. The skill asks the
model to wait for your agreement before the first read, to read only, and to keep
resource names and account numbers out of anything it sends to another tool. What
such a tool returns stays in your conversation with your AI assistant: the skill
files send nothing anywhere, and the hosted connector receives only what the model
writes in a tool call, as described below.

**Local package: nothing, and one outbound request on demand.** The server runs on
your machine with the library bundled inside the package and reports nothing back to
OptimNow. Six of its seven tools make no network request. The seventh,
`get_live_figures`, and only that tool, sends one HTTPS request to
`optimtoken.optimnow.io`, an OptimNow site, when the model calls it: a GET for a guide's
`figures.json`, carrying the guide slug (for example
`savings-plans-vs-reserved-instances`) and the User-Agent
`cloud-finops-mcp/<version> (+https://github.com/OptimNow/cloud-finops-skills)`, and
nothing from the conversation. When the slug is not found it sends a second GET, for
the public `llms.txt` list of guides. Answers are cached in memory for six hours, so
repeated calls send nothing. OptimToken is hosted on Vercel, which keeps its standard
web access log of these requests (IP address, timestamp, path, status code,
User-Agent). With the local package the IP address is your machine's; with the hosted
connector it is the connector server's. Retention of that log follows Vercel's
platform default, and OptimNow does not export, sell or share it.

**Hosted connector: the tool calls your AI client sends.** Each call carries the tool
name and its arguments: a reference or playbook name, an optional section phrase,
facet filters such as FinOps domain, phase, persona, maturity, cloud scope, service or
waste category, an OptimToken guide slug, or, for the two finders, an optional `query`:
the question as the model words it, often your own sentence, up to 1,000 characters.
The server answers from the bundled library and keeps no copy of the request: a
`query` is compared with the library in memory for the length of the call and then
discarded, with nothing cached, logged or stored. The one exception is `get_live_figures`, and
only that tool, forwards the guide slug in one HTTPS request from the server to
`optimtoken.optimnow.io` (two when the slug is not found), as described for the local
package above. That request comes from the connector's server, not from your device,
and carries nothing from the conversation. Specifically, the hosted connector has:

- no user accounts and no authentication;
- no cookies and no per-user identifier;
- no database and no per-user state;
- no stored conversation text: apart from the optional `query`, the tools take names,
  filter values, guide slugs and short phrases the model writes, such as a section
  heading or a service name. A `query`, and sometimes one of those phrases, can carry
  words from your question to the server for the length of the call, so keep
  confidential names out of questions you route through the connector if that
  matters to you.

Two logs exist:

- **Application log.** The server writes one line per request: method, the `/mcp`
  path, status code and request type, never the arguments. When a lookup matches
  nothing, it also writes the tool name and the arguments that missed: the facet
  filters, the reference name and section phrase, or a guide slug that OptimToken
  did not recognise or could not serve, each cut to its first 200 characters. A
  free-text `query` passed to a finder is
  the exception: the line carries its word count, never its words, because that
  text is your sentence. OptimNow reads these lines to find coverage gaps in the
  library; to tell us the question itself, use the report forms at
  <https://github.com/OptimNow/cloud-finops-skills/issues/new/choose>.
- **Web server access log.** The hosting platform keeps the standard HTTP access log
  (client IP address, timestamp, method, path, status code). The path is always
  `/mcp`, so the access log records that a call happened, not what it asked.

OptimNow does not export, archive, sell or share these logs, does not use them for
advertising or profiling, and does not combine them with any other data.

## Where it runs

The hosted connector runs on Fly.io (<https://fly.io>), primary region Paris (`cdg`),
which processes the traffic on OptimNow's behalf. Log retention follows the platform's
default; OptimNow keeps no separate copy.

The connector serves no interface of its own. Since 1.51.0 it ships no widget: a tool
result is text returned to the AI host, which displays it.

## Other sites the library points to

The skill instructs the model to look up current prices on the OptimNow AI Pricing
Hub (<https://optimtoken.optimnow.io>) rather than quote a stale figure. That is a
separate site; whether the model opens it is decided in your conversation, and any
visit is governed by that site's own notice. The server's own text names no site: it
tells the model to use a live pricing tool if one is connected in the session. The one
request the server itself makes to that site is the `get_live_figures` call described
under "What is collected".

## Your rights

Because the hosted connector stores no personal data and identifies no user, there is
nothing to access, correct or delete on request. For any question about this policy,
contact OptimNow at <jean@optimnow.io>.

## Changes

Changes to this policy are made in this file, in the public repository, with the date
above updated.
