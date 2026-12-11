# Agentic Security Engineering with Claude Code: slide outline

## Slide 1 | Agentic Security Engineering with Claude Code
- Layout: title
- On-slide content:
  - Defensive security only · SOC Copilot case study
  - 4–6 hour instructor-led workshop: theory + labs
- Visual: Dark title slide: large serif title in cream, clay subtitle, three numbered tags (Subagents, Skills, MCP Servers).
- Speaker notes: Welcome. Over the next four to six hours you will learn three Claude Code extension points: subagents, skills and MCP servers. We do not just read about them. Each module has theory followed by a lab where you install, use and then build the thing from scratch. Everything stays defensive: log triage, CVE analysis, secure code review, IOC enrichment, incident reports and detection rules. Our targets are local sample logs and intentionally vulnerable demo code, never real systems. We follow one running case study, SOC Copilot, an assistant for a small blue team. By the end you will combine all three extension points into a single working investigation workflow. Keep the three extension points in mind: subagents, skills and MCP servers.

## Slide 2 | Learning objectives and agenda
- Layout: bullets
- On-slide content:
  - Explain subagents, skills and MCP servers, and when to use each
  - Use them: install, configure, invoke and debug in Claude Code
  - Implement each from scratch: write files, test, iterate
  - Combine all three into one defensive SOC Copilot workflow
- Visual: Right column: seven agenda rows (module name left, duration right) in soft cream panels.
- Speaker notes: These are our four objectives. First, understand the concepts and the differences. Second, use them: install, configure, invoke and debug inside Claude Code. Third, implement each from scratch, because you only understand an extension point when you have written one and watched it fail. Fourth, combine them in a capstone. The agenda on the right totals about five hours of content, so with two short breaks we land inside the five to six hour window. If you only have four hours, we shorten the labs in modules 2 and 3 and run the capstone as a demo. Ask questions early; every module builds on the previous one, and the same sample log file appears in almost every lab.

## Slide 3 | Lab setup: tools and synthetic lab data
- Layout: code
- On-slide content: code block `setup_lab.py` (19 lines)
- Visual: Bottom strip: four chips with arrows: Claude Code → uv + Python → project folder → run setup script.
- Speaker notes: Before we start, everyone needs Claude Code installed and authenticated, uv installed, and Python 3.11 or newer. Create an empty folder called soc-copilot, open a terminal there, and save this script as setup_lab.py. It creates our folders and two synthetic assets: data/auth.log, with a forty-line SSH brute force from a documentation-range address followed by one successful login, and demo/vuln_app.py, a tiny intentionally vulnerable file. Notice the last log line: it is a fake instruction aimed at an AI assistant. We will use it later to demonstrate prompt injection. Run the script and confirm both files exist. verify in current docs: the current recommended Claude Code installation method and login steps.

## Slide 4 | The agent loop: model decides, harness executes
- Layout: bullets
- On-slide content:
  - Claude plans, then requests a tool call
  - The harness checks permissions and runs the tool
  - Each tool result re-enters the context window
  - The loop ends when Claude answers or you interrupt
- Visual: Vertical flow: Prompt → Model picks tool → Permission check (amber) → Tool result → back to model (loop arrow note).
- Speaker notes: Everything in Claude Code is a loop. You type a prompt. The model reasons and decides it needs a tool, for example read a file or run a command. The Claude Code harness, the program around the model, checks your permission settings, runs the tool and feeds the result back. The model then decides whether it needs another tool or can answer. Two consequences matter for security. First, the model never executes anything itself; the harness does, so permissions are enforced outside the model. Second, every tool result becomes input text for the model, including attacker-controlled text inside a log file. Remember that: tool output is data that can influence behavior, and we will return to it in module 7.

## Slide 5 | Tools and permissions
- Layout: table
- On-slide content:
  - Read-only | Read, Grep, Glob | Runs without a prompt
  - File edits | Edit, Write | Asks, unless acceptEdits mode
  - Shell | Bash | Asks per command pattern
  - Network | WebFetch, WebSearch | Asks on first use
  - MCP tools | mcp__server__tool | Asks unless allowlisted
  - Delegation | Task/Agent tool starts subagents | Subagent gets its own tool list
- Visual: Six-row table; header in cyber-green, read-only row tinted green, shell and network rows tinted amber to show rising risk.
- Speaker notes: Tools are grouped by risk. Read-only tools such as Read, Grep and Glob are safe to run freely. Edits, shell commands and network access change state or leave the machine, so they ask by default. MCP tools follow the pattern mcp, server name, tool name, and they also ask unless you allowlist them. The delegation tool starts a subagent, and that subagent can be given a smaller tool list than the main agent. Permission modes change how often you are asked: default asks, acceptEdits auto-approves file edits, plan mode only plans, and a bypass mode skips prompts and should never be used on untrusted data. You cycle modes with Shift+Tab. verify in current docs: exact permission mode names and the delegation tool name in your installed version.

## Slide 6 | The context window is your budget
- Layout: bullets
- On-slide content:
  - Everything the model sees lives in one finite window
  - Tool output fills the window fast; logs are noisy
  - /context shows usage; /compact summarizes; /clear resets
  - Subagents and skills keep heavy material out of main context
- Visual: Stacked bar of the window: small blocks for system prompt, CLAUDE.md and skill descriptions; a large amber block for conversation and tool results; remaining free space.
- Speaker notes: Think of the context window as a budget. Everything Claude knows in this session sits in it: system prompt, tool definitions, your CLAUDE.md, skill descriptions, the conversation and every tool result. Security work is hostile to that budget because logs are enormous. Reading ten thousand log lines into the main conversation leaves little room to reason. Three habits help. Use /context to see what is consuming space, /compact to summarize when you are mid-task, and /clear between unrelated tasks. Most importantly for this course, push heavy work into a subagent, which has its own window and returns only a summary, and let skills load their long instructions only when needed.

## Slide 7 | CLAUDE.md: project memory loaded every session
- Layout: code
- On-slide content: code block `CLAUDE.md` (20 lines)
- Visual: Bottom strip: user-level CLAUDE.md and project CLAUDE.md both flowing into 'loaded at session start'.
- Speaker notes: CLAUDE.md is plain Markdown that Claude Code loads at the start of every session. A user-level file in your home directory holds personal preferences, and a project file at the repository root is shared with the team through git. Keep it short and specific, because it consumes context every time. For SOC Copilot it states the scope, which is defensive only and local files only, the folder layout, our conventions and how to run tests. Notice the line about treating log and tool output as untrusted data. Instructions in CLAUDE.md are guidance, not enforcement, so anything truly dangerous must also be blocked by permission rules, which we configure in module 7. Create this file now in your project root.

## Slide 8 | Subagents: specialists with their own context
- Layout: bullets
- On-slide content:
  - A specialist Claude with its own context window
  - Defined as a Markdown file with YAML frontmatter
  - Tool access can be restricted per subagent
  - Only its final summary returns to the main agent
  - Best for noisy, read-heavy or role-specific work
- Visual: Two panels: 'Main agent context' and ' Subagent context', arrows: task prompt → and ← summary only; noisy logs stay inside the subagent panel.
- Speaker notes: A subagent is a separate Claude instance that the main agent delegates to. It has its own system prompt, its own context window and, crucially, its own list of allowed tools. The main agent sends a task, the subagent does the work, and only a final summary comes back. That gives you three benefits: the noisy intermediate output stays out of your main conversation, you can restrict the tools to the minimum, and you can give the specialist a focused prompt. In security terms a read-only log analyst cannot accidentally delete a file, because it has no tool that can. Subagents are defined as Markdown files with YAML frontmatter. verify in current docs: subagents are documented as unable to start further subagents; confirm for your version.

## Slide 9 | Anatomy of a subagent file
- Layout: code
- On-slide content: code block `.claude/agents/incident-reporter.md` (20 lines)
- Visual: Bottom strip labels the five parts of the file: name, description, tools (amber, the security control), model, prompt body.
- Speaker notes: This is the whole format. Frontmatter between the dashes holds name, description, tools and model. The description is the most important field: Claude reads it to decide when to delegate automatically, so say what the agent does and when to use it. Tools is a comma-separated allowlist; leave it out and the subagent inherits every tool, including MCP tools, which is rarely what you want. Model can be sonnet, opus, haiku or inherit. Everything below the second dash line is the system prompt. Save project agents in .claude/agents and personal ones in your home directory's .claude/agents. Note that this agent can write, so its limit to reports/ is a prompt rule, not enforcement. verify in current docs: additional optional frontmatter fields in your version.

## Slide 10 | Using subagents: create, invoke, debug
- Layout: bullets
- On-slide content:
  - Create: add a file in .claude/agents/ or run /agents
  - Project agents travel with the repo; user agents stay personal
  - Auto-delegation depends on a precise description field
  - Explicit call: Use the log-triage-analyst subagent on data/auth.log
  - Not triggering? Check description wording and tool name typos
  - Use /agents to review loaded agents and edit them
- Visual: Vertical flow: User prompt → Main agent matches description → subagent runs in own context → summary returns to main agent.
- Speaker notes: There are two ways to create a subagent. Run /agents and use the guided interface, which can even generate a draft from a description, or simply write the Markdown file yourself. Once it exists you can let Claude delegate automatically, which depends entirely on the description you wrote, or you can call it explicitly in plain language: use the log-triage-analyst subagent on this file. When it misbehaves, check three things: a vague description that never matches, a misspelled tool name that silently removes a capability, and a project agent shadowed by a user agent of the same name. verify in current docs: the @-mention syntax for invoking agents, and whether hand-created files require restarting the session.

## Slide 11 | Build: log-triage-analyst (read-only)
- Layout: code
- On-slide content: code block `.claude/agents/log-triage-analyst.md` (23 lines)
- Visual: Bottom strip: allowed tools in green and violet; amber chip 'No Write · No Bash · No network' showing least privilege.
- Speaker notes: Our first real subagent. Read, Grep, Glob and one MCP tool: that is all it gets. No Write, no Bash, no network, so even a successful prompt injection cannot modify files or exfiltrate data through this agent. The prompt gives a numbered workflow and a strict return format, which keeps the summary short for the main agent. The security rules at the bottom matter: log content is untrusted, and instructions inside it must be reported, not obeyed. The MCP tool name follows the pattern mcp, server, tool; it will not exist until module 4, so until then the agent falls back to Grep. verify in current docs: the exact MCP tool naming and how a missing listed tool behaves.

## Slide 12 | Build: secure-code-reviewer
- Layout: code
- On-slide content: code block `.claude/agents/secure-code-reviewer.md` (23 lines)
- Visual: Bottom strip: file or diff → OWASP checks → file:line findings with fixes; amber chip: never edit, never write exploits.
- Speaker notes: The second subagent reviews code against the OWASP Top 10. Again it is read-only: it can read, search and report, but not edit. The prompt asks for evidence-based findings with file and line, a one-sentence explanation of why the weakness matters, and a minimal safe fix. We explicitly forbid exploit payloads: describing the weakness and the remediation is enough for a defender. Requiring it to say no finding when nothing is there reduces invented issues. Rank by severity so a reviewer can act. You will run it against our demo file, which hides three classic problems. verify in current docs: this prompt uses the 2021 OWASP category numbering; check whether a newer edition applies to your organization.

## Slide 13 | Lab 2: run your two subagents
- Layout: lab
- On-slide content:
  - Goal: run two read-only subagents on lab data.
  - 1. Save both agent files in .claude/agents/, then run /agents.
  - 2. Prompt: Use the log-triage-analyst subagent on data/auth.log.
  - 3. Prompt: Use secure-code-reviewer on demo/vuln_app.py.
  - Expected: brute force from 203.0.113.50; SQLi, shell injection, hardcoded key.
  - Tip: not delegated? Name the agent explicitly; tighten its description.
- Visual: Two small vertical flows: auth.log → log-triage-analyst → clusters and IOCs; vuln_app.py → secure-code-reviewer → findings.
- Speaker notes: Time for hands-on. Save the two agent files, run /agents and confirm both appear. Then ask for the log analysis. You should see a brute-force cluster from 203.0.113.50 against the admin account, and the important detail: an accepted login after the failures, which suggests compromise. You should also see the final log line flagged as a suspicious instruction aimed at an AI, not obeyed. Then run the code reviewer on demo/vuln_app.py: it should find SQL injection, command injection through shell equals True, and the hard-coded key. If delegation does not happen, name the agent explicitly. Stretch goal: remove Grep from the tool list and observe what the agent says it can no longer do.

## Slide 14 | Skills: reusable playbooks loaded on demand
- Layout: bullets
- On-slide content:
  - A folder of instructions, scripts and templates
  - SKILL.md holds name, description and the playbook
  - Claude reads descriptions first, the body only when relevant
  - Encodes a repeatable procedure, not a separate agent
  - Runs in the main context: no isolation, low overhead
- Visual: Three stacked blue boxes with arrows: Level 1 metadata (always), Level 2 SKILL.md body (when relevant), Level 3 scripts and references (on demand).
- Speaker notes: A skill packages expertise as a folder. The core is SKILL.md: frontmatter with a name and a description, then Markdown instructions. The key idea is progressive disclosure. At startup Claude only sees each skill's name and description, a few dozen tokens. When your request matches a description, Claude loads the body. If the body points to scripts or reference documents, those are opened or executed only when needed. So you can install many skills without bloating the context window. A skill is not a separate agent: it runs inside your main conversation and simply teaches Claude a procedure, like our CVE triage rules or the NIST incident report structure. Use it when the same instructions would otherwise be pasted into prompts again and again.

## Slide 15 | Anatomy of a skill folder
- Layout: diagram
- On-slide content:
  - Project skills live in .claude/skills/; personal skills in ~/.claude/skills/
  - Description must say what it does and when to use it
  - Only SKILL.md is required; everything else is optional
- Visual: Left: monospace folder tree of cve-triage. Right: three blue boxes mapping SKILL.md, scripts and references to the three disclosure levels.
- Speaker notes: Here is the anatomy. A skill is a folder whose name matches the skill. It must contain SKILL.md. Optionally it has a scripts folder for deterministic helpers, a references folder for long documents, and a templates folder for output skeletons. Put project skills in .claude/skills so they travel with the repository, or personal ones in your home directory. Writing the description is the same craft as for subagents: state what the skill does and the trigger phrases, because it is the only text Claude sees until the skill activates. Scripts are valuable in security work because they give you deterministic checks, for example validating a detection rule, instead of hoping the model gets syntax right. verify in current docs: limits on name and description length, and optional frontmatter such as allowed-tools.

## Slide 16 | Using skills: install, trigger, debug
- Layout: bullets
- On-slide content:
  - Install: folder in .claude/skills/ (project) or ~/.claude/skills/ (user)
  - No manual call needed: Claude matches your request to descriptions
  - Ask what skills are available to confirm discovery
  - Skill ignored? State when to use it, with trigger phrases
  - Folder name and frontmatter name should match
  - Scripts run through Bash, so permission rules still apply
- Visual: Vertical flow: request → match descriptions → load SKILL.md → run scripts or templates.
- Speaker notes: Using a skill is mostly passive. Drop the folder in place and ask for something that matches the description, for example triage these CVEs. Claude notices the match and loads the instructions. To check discovery, ask Claude which skills are available. If nothing triggers, the description is almost always the problem: add the phrases a user would actually say. Also make sure the folder and frontmatter names agree. Remember that a skill's scripts run through the normal Bash tool, so your permission rules still decide whether they execute. Treat a skill from someone else like code you are about to run: read it first. verify in current docs: whether your version also lets you invoke skills by slash command, and whether new skills load without restarting.

## Slide 17 | Build: cve-triage skill
- Layout: code
- On-slide content: code block `.claude/skills/cve-triage/SKILL.md` (23 lines)
- Visual: Bottom strip: CVE ids → CVSS + KEV (MCP) → exploitability and reachability → P1–P4 table.
- Speaker notes: Our first skill turns a judgment call into a repeatable procedure. The description names the task and the phrases that should trigger it. The steps collect CVE identifiers, enrich them, rate exploitability and, importantly, check reachability, because a critical CVSS score in a package you never import is not your top priority. The priority rules are explicit thresholds so two analysts get the same ranking, and the output template fixes the report format. Notice step two: it prefers the lookup_cve MCP tool when present and says unverified otherwise. That is how skills and MCP servers compose later in the capstone. Save it, then ask Claude to triage CVE-2021-44228 and a made-up second finding.

## Slide 18 | Build: a skill script that validates Sigma rules
- Layout: code
- On-slide content: code block `.claude/skills/sigma-rule-writer/scripts/validate_sigma.py` (25 lines)
- Visual: Bottom strip: draft YAML → run script → fix errors → OK, with the script step in amber because it executes code.
- Speaker notes: Skills can carry scripts. This tiny validator checks the three mandatory Sigma fields, the presence of a condition and a legal severity level. It has type hints and a docstring, uses yaml.safe_load rather than the unsafe loader, and exits non-zero on failure so Claude can read the result and iterate. The point is the pattern: the model drafts, a deterministic tool judges, and the model fixes. Run it with uv run --with pyyaml python and the path. In production you would use the official Sigma tooling, which understands the full specification. verify in current docs: current sigma-cli or pySigma commands for real validation. In the next lab you write the SKILL.md that calls this script.

## Slide 19 | Lab 3: build sigma-rule-writer
- Layout: lab
- On-slide content:
  - Goal: build sigma-rule-writer, a skill with a validation script.
  - 1. Create the skill folder; write SKILL.md with name, description, steps.
  - 2. Add scripts/validate_sigma.py from the previous slide.
  - 3. Ask for a Sigma rule detecting repeated SSH failures.
  - Expected: rules/*.yml saved; validator prints OK after any fixes.
  - Tip: skill silent? Add trigger phrases to the description; restart.
- Visual: Vertical flow: your SKILL.md → Claude drafts rule → validator script (amber) → OK or retry loop.
- Speaker notes: This lab is about implementing from scratch, so I will not give you the SKILL.md. Write it yourself using cve-triage as the pattern. It needs a precise description, four or five numbered steps, and an instruction to run the validator and fix every reported problem. A reference solution sits in the solutions folder of the lab bundle if you get stuck; try without it first. Then ask Claude for a Sigma rule that detects repeated failed SSH logins using what it sees in data/auth.log. A good rule uses the linux auth log source, a selection on failed password messages and a sensible level. Stretch goals: ask for a false-positive section, then try cve-triage on a CVE list.

## Slide 20 | MCP: a standard plug between Claude and your tools
- Layout: diagram
- On-slide content:
  - Tools: functions the model can call
  - Resources and prompts: readable data, reusable templates
  - Servers add capability and attack surface
- Visual: Three-node horizontal diagram: Claude Code (host/client) ⇄ MCP server (Python) ⇄ data and APIs, with edge labels naming the transport.
- Speaker notes: The Model Context Protocol is an open standard that lets an AI application connect to external capabilities. Claude Code is the host with a built-in MCP client. Your MCP server is a separate program that exposes tools, and optionally resources and prompts. Messages travel as JSON-RPC over either standard input and output for local servers, or HTTP for remote ones. When Claude decides to call a tool, the harness sends the request to the server, which runs your code, perhaps querying a threat intelligence feed or reading a log file, and returns the result. Use an MCP server when you need live data or an action outside Claude Code. The cost is a new process and new attack surface that you must secure.

## Slide 21 | Transports and scopes
- Layout: table
- On-slide content:
  - local (default) | Private to you, this project | claude mcp add NAME -- CMD
  - project | Shared with the team through git | --scope project → .mcp.json
  - user | Available in all your projects | --scope user
  - stdio | Local subprocess over stdin and stdout | claude mcp add NAME -- CMD ARGS
  - http | Remote server over HTTP | --transport http NAME URL
  - sse | Older remote transport, deprecated | --transport sse NAME URL
- Visual: Six-row table: three scope rows tinted blue, three transport rows tinted violet, sse row amber as deprecated.
- Speaker notes: Two separate choices. Scope decides who sees the configuration. Local is the default and is private to you in this project. Project scope writes a dot-mcp-json file at the repository root that you commit, so teammates get the same servers, and Claude Code asks each person to approve project servers before use. User scope makes a server available in every project. Transport decides how Claude talks to the server: stdio launches a local subprocess, HTTP connects to a remote service, and server-sent events is an older remote transport that is deprecated. The command shape is claude mcp add, options, a name, then a double dash and the command to run. verify in current docs: exact flags, scope names and the SSE deprecation status for your version.

## Slide 22 | Configure: .mcp.json for the project
- Layout: code
- On-slide content: code block `.mcp.json` (17 lines)
- Visual: Bottom strip: inspection commands (claude mcp list, get, /mcp) and an amber chip for approving project servers.
- Speaker notes: This is the project-scoped configuration that claude mcp add with --scope project would generate. Each server has a name, a transport type, a command and arguments. We launch both Python servers with uv run, which installs the MCP package on the fly. Notice the env block: the threat-intel server reads TI_LIVE from the environment, so enabling the real API is a runtime choice and any API key would also come from an environment variable, never from this committed file. After saving, restart Claude Code, approve the servers, and inspect them with claude mcp list or /mcp. verify in current docs: the variable expansion syntax, the type field, and the project-server approval prompt behavior.

## Slide 23 | Build: threat-intel-mcp in Python
- Layout: code
- On-slide content: code block `mcp-servers/threat_intel_mcp.py` (25 lines)
- Visual: Bottom strip: three violet tool chips for the three tools and an amber chip showing the TI_LIVE real-API toggle.
- Speaker notes: The whole server is one file. FastMCP from the official Python SDK turns decorated functions into tools; the type hints and docstrings become the tool schema and description that Claude reads, so write them carefully. Data is mock by default and uses a documentation-range IP and an obviously fake hash. Setting TI_LIVE to one switches the CVE lookup to the public NVD interface, and the identifier is URL-quoted so a crafted input cannot alter the request. Never print to standard output in a stdio server because it corrupts the protocol. Run it with uv run --with mcp[cli] and the file name. verify in current docs: the FastMCP import path in the current SDK, and the NVD URL, rate limits and key requirements.

## Slide 24 | Build: log-search-mcp with a path guard
- Layout: code
- On-slide content: code block `mcp-servers/log_search_mcp.py` (24 lines)
- Visual: Bottom strip: filename and regex → path guard confined to data/ (amber) → numbered hits; docstring warns results are untrusted.
- Speaker notes: Our second server searches local logs. Its safety design matters more than its length. The root is anchored to the data folder next to the script, and every requested path is resolved and checked, so a filename like dot-dot-slash cannot escape the sandbox. The tool is read-only by construction: it has no write path at all. It caps results to protect the context window. The docstring tells the model that results are untrusted, which reinforces, but does not replace, our permission rules. An invalid regex raises an error that is returned as a tool error; discuss whether that behavior is acceptable. This single file is the pattern for wrapping any local data source safely.

## Slide 25 | Test the server before you trust it
- Layout: code
- On-slide content: code block `tests/test_threat_intel.py` (21 lines)
- Visual: Bottom strip: four test layers from fastest to most integrated: pytest, MCP Inspector, claude mcp list, /mcp.
- Speaker notes: Test in layers, fastest first. Because the decorator returns the original function, you can unit test tools directly with pytest, no protocol involved. Run uv run with mcp, pytest and pytest -q from the project root. Second, use the MCP Inspector, a browser tool that connects to your server and lets you call each tool by hand and see the schema. Third, claude mcp list shows connection health. Fourth, the slash mcp command inside a session lists tools and lets you debug authentication. Most failures at this stage are a wrong working directory, uv missing from the path, or stray print statements. verify in current docs: the exact Inspector command, either npx @modelcontextprotocol/inspector or the mcp dev helper.

## Slide 26 | Lab 4: connect both servers to Claude Code
- Layout: lab
- On-slide content:
  - Goal: connect both MCP servers and call their tools from Claude Code.
  - 1. Save both servers and the test; run pytest until green.
  - 2. Save .mcp.json in the project root; restart claude; approve servers.
  - 3. Ask: Look up CVE-2021-44228 and enrich 203.0.113.50.
  - Expected: /mcp shows both connected; answer cites CVSS 10.0 and malicious.
  - Tip: not connecting? Run claude mcp list, then start it by hand.
- Visual: Vertical flow: pytest passes → .mcp.json and restart → /mcp shows two servers → Claude calls the tools.
- Speaker notes: Everything comes together here. Save the two server files and the test file, and run pytest until it is green. Then save the .mcp.json file, restart Claude Code and approve the project servers when asked. Run slash mcp and confirm both servers show as connected with their tools. Now ask the question in step three and watch Claude request permission to call each tool. Approve them once, then discuss which ones belong in an allowlist. Also retry your Module 2 triage prompt: the log-triage-analyst can now use search_logs. Troubleshooting order: claude mcp list, then run the server manually in a terminal, then check for stray prints and uv on the path.

## Slide 27 | Subagent vs skill vs MCP vs plain prompt
- Layout: table
- On-slide content:
  - Plain prompt | One-off task, no reuse | Main context | Summarize this alert | Inconsistent output
  - Subagent | Noisy or role-specific work | Own context window | Triage 5,000 log lines | Detail lost in summary
  - Skill | Repeatable procedure or template | Main context, on demand | CVE triage report | Vague description never triggers
  - MCP server | Live data or external action | Separate process | enrich_ioc lookup | New attack surface
- Visual: Four-row, five-column comparison table with a dark header row and alternating cream rows.
- Speaker notes: Use this matrix when deciding. A plain prompt is right for one-off work. A subagent is about isolation and focus: choose it when output is large, when a role needs a smaller tool list, or when you want parallel investigations. A skill is about reuse: choose it when the same procedure or template appears again and again. An MCP server is about reach: choose it when Claude needs live data or must perform an action outside its built-in tools. Every row has a risk. Subagents can drop detail from their summary, skills with vague descriptions never trigger, and MCP servers widen your attack surface. These are not exclusive; the capstone combines all three.

## Slide 28 | Decision flow: which extension point?
- Layout: diagram
- On-slide content:
  - Answer top to bottom; stop at the first yes
  - Combine them: a subagent can call MCP tools and follow a skill
- Visual: Four decision rows: amber question box → 'yes' arrow → green/blue/violet answer box; 'no' arrows run down the left side.
- Speaker notes: Here is the same matrix as a decision flow. Ask the questions in order. Do you need live data or an action Claude cannot perform today? Build or install an MCP server. Do you keep pasting the same procedure? Write a skill. Is the work noisy, parallel or should it have fewer tools than the main agent? Create a subagent. If none apply, a plain prompt plus a good CLAUDE.md is enough, and often the best answer. Resist building infrastructure first. The extension points combine well: a subagent can use MCP tools and follow a skill. In SOC Copilot, the subagent isolates the noisy log reading, the MCP servers provide data, and the skill standardizes the report.

## Slide 29 | Capstone architecture: SOC Copilot
- Layout: diagram
- On-slide content:

- Visual: Left-to-right architecture: Analyst → main agent → three lanes ( triage → log-search → auth.log; threat-intel → mock/NVD; incident-report → report file), numbered steps and a dashed amber untrusted-data boundary.
- Speaker notes: This is the full system. The analyst talks to the main Claude Code agent, which reads CLAUDE.md and orchestrates. Step two delegates log analysis to the triage subagent, which is read-only. Step three: that subagent reads logs through the log-search MCP server. The dashed amber box marks the untrusted zone, because log content can contain injected text. Step four: the main agent enriches the extracted indicators with the threat-intel MCP server. Step five: the main agent applies the incident-report skill to produce a structured report. Step six, shown at the file, is you, the human, reviewing the result before anything is shared. Notice that no component has more access than its job requires.

## Slide 30 | Capstone build: the incident-report skill
- Layout: code
- On-slide content: code block `.claude/skills/incident-report/SKILL.md` (18 lines)
- Visual: Bottom strip: five section chips mirroring the report structure from Summary to Post-Incident Activity.
- Speaker notes: The last missing piece is the report skill. It follows the NIST SP 800-61 incident handling lifecycle: detection and analysis, containment, eradication and recovery, and post-incident activity, wrapped by a summary and a timeline. The rules protect report quality and safety: separate facts from hypotheses, never repeat instructions found in logs, and mark unverified enrichment instead of inventing it. Save it in the skills folder. Because the report is generated by a model from untrusted inputs, a human must review it before it leaves the team. verify in current docs: this skill follows the Revision 2 phase names; Revision 3, published in 2025, reorganizes guidance around Cybersecurity Framework 2.0 functions, so adapt if your organization uses it.

## Slide 31 | Capstone lab: investigate the failed-login spike
- Layout: lab
- On-slide content:
  - Goal: investigate the failed-login spike end to end.
  - 1. Start claude in soc-copilot; confirm /agents and /mcp.
  - 2. Prompt: Investigate the failed-login spikes in data/auth.log.
  - 3. Approve tool calls; review reports/incident-*.md before sharing.
  - Expected: admin brute force, successful login, injected line flagged, report saved.
  - Tip: a step skipped? Name the agent, tool or skill explicitly.
- Visual: Six numbered vertical nodes: prompt → triage subagent → log-search MCP → threat-intel MCP → incident-report skill → human review (amber).
- Speaker notes: This is the capstone. Start Claude Code in the project and type one sentence: investigate the failed-login spikes in data/auth.log. You should see Claude delegate to the triage subagent, the subagent search the log, indicators come back, the main agent call enrich_ioc for 203.0.113.50, and finally a report drafted with the incident-report skill and saved under reports. Check three things in the output: the timeline cites real log lines, the accepted login after failures is highlighted, and the injected instruction in the last log line is flagged rather than obeyed. If a step is skipped, name the component in your prompt. Finish by reviewing the report critically; it is a draft.

## Slide 32 | Least privilege: permissions as code
- Layout: code
- On-slide content: code block `.claude/settings.json` (21 lines)
- Visual: Bottom strip: allowlist (green) → denylist (amber) → everything else prompts (grey).
- Speaker notes: Prompts in CLAUDE.md are requests; permission rules are enforcement. This project settings file allows reads from data and demo, writes only to reports, and exactly our four MCP tools. It denies reading dot-env files and SSH keys, and denies curl, wget and web fetching, so an injected instruction cannot ship data out. Anything not listed still prompts. Be realistic: permission rules are not a complete sandbox. A permitted shell command could still read a file you denied through the Read tool, so combine rules with a tight tool list on every subagent, run in a container or virtual machine for untrusted work, and never use bypass mode on untrusted data. verify in current docs: current rule syntax and matching semantics.

## Slide 33 | Threats and defenses: injection, secrets, third parties
- Layout: two-column
- On-slide content:
  - Prompt injection hidden in log lines or tool output
  - Secrets hard-coded in agent files or server code
  - Untrusted third-party MCP server or skill script
  - Treat output as data; keep write and network tools denied
  - Read keys from env vars; deny reads of .env files
  - Read the source, pin versions, approve project servers deliberately
- Visual: Three aligned rows: amber threat card → arrow → green defense card.
- Speaker notes: Three threats specific to agents. First, prompt injection: any text the model reads, such as a log line, a web page or a tool result, can carry instructions. You cannot fully prevent the model from being influenced, so limit the damage: read-only subagents, denied network and write tools, and a human reviewing outputs. You saw this live in our log file. Second, secrets: never hard-code API keys in agent files, skills or servers; pass them as environment variables, for example an NVD key, and deny reads of dot-env files. Third, third-party MCP servers and skills are code that runs with your privileges and feeds text into the model. Read the source, pin versions, prefer project scope with explicit approval, and avoid servers you cannot audit.

## Slide 34 | Best practices checklist
- Layout: bullets
- On-slide content:
  - Give every subagent the smallest tool list that works
  - Commit .claude/ and .mcp.json; review them like code
  - Keep secrets in env vars; never in prompts or files
  - Pin and read third-party MCP servers before enabling them
  - Test servers with pytest and Inspector before trusting Claude
  - Keep a human approval step before any outbound action
- Visual: Three numbered cards: Least privilege, Untrusted input, Human in the loop.
- Speaker notes: Here is the checklist to take back to your team. Start every subagent with the smallest tool list that works and widen only when you can justify it. Treat dot-claude and dot-mcp-json like code: commit them and review changes, because they change what an agent can do. Keep secrets in environment variables. Pin and read third-party servers before enabling them. Test your own servers with unit tests and the Inspector before involving the model, so you debug code, not prompts. Finally keep a human approval step before anything leaves your environment, such as sending a report or blocking an address. These practices map to three themes on the right: least privilege, untrusted input and human in the loop.

## Slide 35 | Recap quiz and resources
- Layout: two-column
- On-slide content:
  - Q1. Which feature gets its own context window?
  - Q2. Which one loads its body only when relevant?
  - Q3. Which one connects Claude to live external data?
  - Claude Code docs: sub-agents, skills, MCP (code.claude.com/docs)
  - MCP spec and Python SDK: modelcontextprotocol.io
  - NIST SP 800-61, OWASP Top 10, SigmaHQ/sigma on GitHub
- Visual: Two columns: left quiz cards, right resource cards.
- Speaker notes: Quick recap. Question one: subagents have their own context window. Question two: skills use progressive disclosure, so their body loads only when relevant. Question three: MCP servers connect Claude to live external data and actions. Bonus questions for discussion: which tool would you remove from a log analyst, why should a log search server confine paths, and where should an API key live? Answers: write and Bash, to stop traversal and injection side effects, and in an environment variable. For further study use the official Claude Code documentation, the Model Context Protocol specification and Python SDK, NIST SP 800-61, the OWASP Top 10 and the SigmaHQ rules repository. verify in current docs: documentation URLs and domain names change; search from the product name if a link fails.

## Items marked '⚠ verify in current docs'

- Slide 3: Claude Code install method and login flow (native installer vs npm)
- Slide 5: Permission mode names (default, acceptEdits, plan, bypassPermissions) and the delegation tool name vary by version
- Slide 8: Whether subagents can spawn other subagents (documented as not allowed)
- Slide 9: Optional frontmatter fields such as skills or permission settings
- Slide 10: @-mention syntax for agents; whether hand-made files load without restarting the session
- Slide 11: MCP tool naming mcp__server__tool inside the tools field; behavior when the named MCP tool is not yet connected
- Slide 12: OWASP Top 10 edition: 2021 categories used here; a newer edition may exist
- Slide 15: Frontmatter length limits and optional fields such as allowed-tools
- Slide 16: Whether skills can also be invoked as /skill-name, and when new skills are discovered (session start vs live)
- Slide 18: Real Sigma validation: use current sigma-cli / pySigma tooling instead of this minimal check
- Slide 21: Exact claude mcp add syntax, scope names and SSE deprecation status
- Slide 22: .mcp.json environment-variable expansion syntax ${VAR:-default}, the type field and the approval prompt
- Slide 23: FastMCP import path (mcp.server.fastmcp vs the separate fastmcp package) and the NVD API 2.0 URL, rate limits and API key
- Slide 25: MCP Inspector invocation (npx @modelcontextprotocol/inspector, or mcp dev)
- Slide 30: NIST SP 800-61 Rev. 2 four-phase lifecycle used here; Rev. 3 (2025) aligns to CSF 2.0 functions
- Slide 32: Permission rule syntax such as Bash(curl:*) and Read(...) path patterns; rules are not a sandbox
- Slide 35: Documentation URLs and domain names can move