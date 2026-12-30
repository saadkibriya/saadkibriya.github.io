#!/usr/bin/env python3
"""Zero-dependency MCP stdio server for this site (JSON-RPC 2.0, newline-delimited).

Local mode (default): edits data/*.json in this repo clone; commit+push to publish.
GitHub mode: set GITHUB_TOKEN (fine-grained, contents:write on this repo only) and
optionally GITHUB_REPO=saadkibriya/saadkibriya.github.io — writes go straight to
GitHub via the Contents API and GitHub Pages redeploys. Token stays in env, never in repo.
Tools: get_profile, add_story, update_field, generate_cv_data.
"""
import base64, json, os, pathlib, sys, urllib.request
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT/"scripts"))
import ai_update as core
REPO = os.environ.get("GITHUB_REPO","saadkibriya/saadkibriya.github.io")
TOKEN = os.environ.get("GITHUB_TOKEN","")
def gh(path, method="GET", payload=None):
    req=urllib.request.Request(f"https://api.github.com/repos/{REPO}/contents/{path}",
        method=method, data=json.dumps(payload).encode() if payload else None,
        headers={"Authorization":f"Bearer {TOKEN}","Accept":"application/vnd.github+json","User-Agent":"kibriya-site-mcp"})
    return json.load(urllib.request.urlopen(req,timeout=30))
def gh_write(path, text, message):
    cur=gh(path); gh(path,"PUT",{"message":message,"content":base64.b64encode(text.encode()).decode(),"sha":cur["sha"],"branch":"main"})
def publish(paths, message):
    if not TOKEN: return "local files updated — commit and push to publish"
    for p in paths: gh_write(p,(ROOT/p).read_text(),message)
    return "committed to GitHub; Pages will redeploy"
TOOLS=[
 {"name":"get_profile","description":"Get Md Golam Kibriya's full public profile JSON (identity, links, experience, publications, AI context).","inputSchema":{"type":"object","properties":{}}},
 {"name":"add_story","description":"Add a story told by the owner to data/stories.json and regenerate AI files. Only add text the owner actually provided; never fabricate.","inputSchema":{"type":"object","properties":{"title":{"type":"string"},"body":{"type":"string"},"tags":{"type":"array","items":{"type":"string"}}},"required":["title","body"]}},
 {"name":"update_field","description":"Update a dotted field in data/profile.json, e.g. identity.headline. Validated; private values and the namesake QPAIN paper are rejected.","inputSchema":{"type":"object","properties":{"path":{"type":"string"},"value":{"type":"string"}},"required":["path","value"]}},
 {"name":"generate_cv_data","description":"Generate a CV (eee|cse|bank) as Markdown from profile.json.","inputSchema":{"type":"object","properties":{"variant":{"type":"string","enum":["eee","cse","bank"]}}}}]
def call(name,args):
    if name=="get_profile": return core.load(core.PROFILE)
    if name=="add_story":
        s=core.add_story(args["title"],args["body"],args.get("tags") or [])
        return {"story":s,"publish":publish(["data/stories.json","ai/profile.md","llms.txt"],f"Add story: {s['title']}")}
    if name=="update_field":
        r=core.update_field(args["path"],args["value"])
        return {"updated":r,"publish":publish(["data/profile.json","ai/profile.md","llms.txt"],f"Update {args['path']}")}
    if name=="generate_cv_data": return {"variant":args.get("variant","eee"),"markdown":core.cv_markdown(args.get("variant","eee"))}
    raise ValueError(f"unknown tool {name}")
def main():
    for line in sys.stdin:
        if not line.strip(): continue
        msg=json.loads(line); mid=msg.get("id"); method=msg.get("method","")
        if mid is None: continue
        try:
            if method=="initialize":
                result={"protocolVersion":msg.get("params",{}).get("protocolVersion","2024-11-05"),
                        "capabilities":{"tools":{}},"serverInfo":{"name":"kibriya-site","version":"1.0.0"}}
            elif method=="tools/list": result={"tools":TOOLS}
            elif method=="tools/call":
                p=msg.get("params",{}); out=call(p["name"],p.get("arguments") or {})
                result={"content":[{"type":"text","text":json.dumps(out,indent=2,ensure_ascii=False)}]}
            elif method=="ping": result={}
            else: raise ValueError(f"unsupported method {method}")
            print(json.dumps({"jsonrpc":"2.0","id":mid,"result":result}),flush=True)
        except Exception as e:
            print(json.dumps({"jsonrpc":"2.0","id":mid,"error":{"code":-32000,"message":str(e)}}),flush=True)
if __name__=="__main__": main()
