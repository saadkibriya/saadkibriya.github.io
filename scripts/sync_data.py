#!/usr/bin/env python3
"""Weekly sync: ORCID works (canonical) + OpenAlex citations + GitHub repos -> data/publications.json + data/repos.json.
Safety: DOI denylist for namesake papers; fails loudly and keeps last-good data.json on error."""
import json, os, sys, urllib.request, datetime
ORCID="0009-0001-6250-5835"
DENY={"10.1109/qpain66474.2025.11172108"}  # XAI financial-fraud paper: same-name author, NOT his
REPOS=["Bengali-Dialect-Translation","bengali-dialects-data","saadkibriya.github.io"]
def get(url,headers=None):
    h={"User-Agent":"saadkibriya.github.io sync","Accept":"application/json"}
    if headers: h.update(headers)
    return json.load(urllib.request.urlopen(urllib.request.Request(url,headers=h),timeout=30))
def main():
    old=json.load(open("data/publications.json")) if os.path.exists("data/publications.json") else {"publications":[]}
    oldrepos=json.load(open("data/repos.json"))["repos"] if os.path.exists("data/repos.json") else []
    works=get(f"https://pub.orcid.org/v3.0/{ORCID}/works")
    pubs=[]
    for g in works.get("group",[]):
        s=g["work-summary"][0]
        dois=[e["external-id-value"].lower() for e in s.get("external-ids",{}).get("external-id",[]) if e.get("external-id-type")=="doi"]
        if not dois or dois[0] in DENY: continue
        doi=dois[0]
        title=s["title"]["title"]["value"]
        year=int((s.get("publication-date") or {}).get("year",{}).get("value") or 0) or None
        cites=None
        try:
            key=os.environ.get("OPENALEX_API_KEY","")
            w=get(f"https://api.openalex.org/works/https://doi.org/{doi}"+(f"?api_key={key}" if key else ""))
            cites=w.get("cited_by_count"); year=year or w.get("publication_year")
        except Exception as e: print("openalex warn",doi,e,file=sys.stderr)
        prev=next((p for p in old["publications"] if p["doi"].lower()==doi),{})
        pubs.append({"title":title,"year":prev.get("year") or year,"venue":prev.get("venue","Springer"),"doi":doi,
                     "citations_openalex":cites if cites is not None else prev.get("citations_openalex",0)})
    if len(pubs)<3: sys.exit(f"Refusing to publish: only {len(pubs)} ORCID works found")
    pubs.sort(key=lambda p:p["year"] or 0)
    repos=[]
    tok=os.environ.get("GITHUB_TOKEN","")
    for name in REPOS:
        try:
            r=get(f"https://api.github.com/repos/saadkibriya/{name}",{"Authorization":f"Bearer {tok}"} if tok else None)
            repos.append({"name":r["name"],"description":r.get("description") or "","language":r.get("language") or "Data",
                          "stars":r["stargazers_count"],"url":r["html_url"]})
        except Exception as e:
            print("github warn",name,e,file=sys.stderr)
            prev=next((r for r in oldrepos if r["name"]==name),None)
            if prev: repos.append(prev)
    today=datetime.date.today().isoformat()
    json.dump({"synced":today,"source":"ORCID + OpenAlex","publications":pubs},open("data/publications.json","w"),indent=2)
    json.dump({"synced":today,"repos":repos or oldrepos},open("data/repos.json","w"),indent=2)
    json.dump({"synced":today,"source":"ORCID + OpenAlex + GitHub","publications":pubs,"repos":repos or oldrepos},open("data.json","w"),indent=2)
    print("synced",len(pubs),"publications,",len(data["repos"]),"repos")
if __name__=="__main__": main()
