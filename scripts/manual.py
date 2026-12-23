"""COMSOL v2027 local manual search. Python 3.9+."""
import argparse, html.parser, os, pathlib, re, shutil, sqlite3, subprocess
import sys, tempfile, unicodedata, urllib.request
Path = pathlib.Path
BASE = 'https://cdn.comsol.com/doc/2027.0.0.310/'
FILES = ['COMSOL_ProgrammingReferenceManual.pdf', 'ApplicationProgrammingGuide.pdf',
         'COMSOL_ReferenceManual.pdf']
ROOT = Path(os.getenv('COMSOL_MANUAL_HOME', str(Path.home()/'.comsol-manual-v2027'))).expanduser()
DB = ROOT/'index.sqlite'
DOC = ROOT/'pdf'

def clean(s):
    return ' '.join(unicodedata.normalize('NFKC', s).replace('\xad','').split())

class HTML(html.parser.HTMLParser):
    def __init__(self):
        super().__init__()
        self.parts, self.hidden = [], False
    def handle_starttag(self, tag, attrs):
        if tag in ('script','style'): self.hidden = True
    def handle_endtag(self, tag):
        if tag in ('script','style'): self.hidden = False
    def handle_data(self, data):
        if not self.hidden: self.parts.append(data)

def pages(path):
    if path.suffix.lower() != '.pdf':
        h = HTML()
        h.feed(path.read_text(encoding='utf-8-sig',errors='replace'))
        yield ' '.join(h.parts)
    elif shutil.which('pdftotext'):
        data = subprocess.check_output(['pdftotext','-enc','UTF-8',str(path),'-'])
        yield from data.decode().removesuffix('\f').split('\f')
    else:
        from pypdf import PdfReader
        for page in PdfReader(path).pages:
            yield page.extract_text() or ''

def fetch():
    DOC.mkdir(parents=True,exist_ok=True)
    for name in FILES:
        dst = DOC/name
        if dst.exists(): continue
        print('Downloading',name,flush=True)
        with tempfile.TemporaryDirectory(dir=DOC) as tmp:
            part = Path(tmp)/name
            with urllib.request.urlopen(BASE+name,timeout=120) as r, part.open('wb') as f:
                head = r.read(5)
                if head != b'%PDF-': raise ValueError(name+' is not PDF')
                f.write(head)
                shutil.copyfileobj(r,f)
                if r.headers.get('Content-Length') and f.tell()!=int(r.headers['Content-Length']):
                    raise ValueError('Incomplete download: '+name)
            part.replace(dst)

def build(paths):
    sources = set()
    for p in paths:
        p = Path(p).expanduser().resolve(strict=True)
        sources.update(x for x in (p.rglob('*') if p.is_dir() else [p])
                       if x.is_file() and x.suffix.lower() in ('.pdf','.html','.htm'))
    if not sources: raise ValueError('No PDF/HTML files')
    ROOT.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(dir=ROOT) as tmp:
        dest = Path(tmp)/'new.db'
        db = sqlite3.connect(dest)
        try:
            db.execute('CREATE TABLE pages(src TEXT,num INTEGER,body TEXT,norm TEXT)')
            try:
                db.execute("CREATE VIRTUAL TABLE idx USING fts5(norm,content='pages',tokenize='trigram')")
                indexed = True
            except sqlite3.OperationalError:
                indexed = False
                print('SQLite trigram unavailable: using substring scan')
            for p in sorted(sources):
                count = 0
                for n,raw in enumerate(pages(p),1):
                    s = clean(raw)
                    if s:
                        db.execute('INSERT INTO pages VALUES(?,?,?,?)',(str(p),n,s,s.casefold()))
                        count += 1
                print(p.name,count,'searchable pages',flush=True)
                if not count: raise ValueError('No extractable text: '+str(p))
            if indexed: db.execute("INSERT INTO idx(idx) VALUES('rebuild')")
            db.commit()
        finally:
            db.close()
        dest.replace(DB)

def query(a):
    if not DB.is_file(): raise ValueError('Index missing. Run setup or build first.')
    db = sqlite3.connect(DB.as_uri()+'?mode=ro',uri=True)
    if a.cmd=='status':
        for row in db.execute('SELECT src,count(*) FROM pages GROUP BY src'): print(*row)
        return
    if a.cmd=='page':
        rows = db.execute('SELECT src,body FROM pages WHERE num=? AND instr(lower(src),lower(?))>0',(a.number,a.doc)).fetchall()
        if len(rows)!=1: raise ValueError('Specify a unique document and existing PDF page')
        print(*rows[0],sep='\n')
        return
    terms = [clean(t).casefold() for t in a.terms]
    if not all(terms) or a.limit<1: raise ValueError('Invalid query or limit')
    long = [t for t in terms if len(t)>=3]
    fast = long and db.execute("SELECT 1 FROM sqlite_master WHERE name='idx'").fetchone()
    sql = 'SELECT src,num,body,norm FROM pages '
    args = []
    if fast:
        sql += 'JOIN idx ON pages.rowid=idx.rowid WHERE idx MATCH ? AND '
        sql = sql.replace('body,norm','body,pages.norm')
        args.append(' AND '.join('"'+t.replace('"','""')+'"' for t in long))
    else: sql += 'WHERE '
    sql += ' AND '.join('instr(pages.norm,?)>0' for t in terms)
    args.extend(terms)
    if a.doc:
        sql += ' AND instr(lower(src),lower(?))>0'
        args.append(a.doc)
    sql += (' ORDER BY rank,src,num' if fast else ' ORDER BY src,num')+' LIMIT ?'
    rows = db.execute(sql,args+[a.limit]).fetchall()
    if not rows: print('0 hits')
    for src,n,s,key in rows:
        p = Path(src)
        loc = (BASE+p.name if p.parent==DOC and p.name in FILES else p.as_uri())
        if p.suffix.lower()=='.pdf': loc += '#page='+str(n)
        print(p.name,n,loc)
        if loc.startswith('https:'): print(p.as_uri()+'#page='+str(n))
        pos = key.find(terms[0])
        print(s[max(0,pos-90):pos+len(terms[0])+170])

if __name__=='__main__':
    if hasattr(sys.stdout,'reconfigure'): sys.stdout.reconfigure(encoding='utf-8')
    parser = argparse.ArgumentParser(description=__doc__)
    cmd = parser.add_subparsers(dest='cmd',required=True)
    for name in ('setup','status','build','search','page'):
        sub = cmd.add_parser(name)
        if name=='page':
            sub.add_argument('doc')
            sub.add_argument('number',type=int)
        if name=='build': sub.add_argument('paths',nargs='+')
        if name=='search':
            sub.add_argument('terms',nargs='+')
            sub.add_argument('--doc')
            sub.add_argument('-n','--limit',type=int,default=5)
    a = parser.parse_args()
    ROOT = ROOT.resolve()
    try:
        if a.cmd=='setup':
            fetch()
            build([DOC/f for f in FILES])
        elif a.cmd=='build': build(a.paths)
        else: query(a)
    except (OSError,ValueError,ImportError,sqlite3.Error,subprocess.CalledProcessError) as exc:
        sys.exit(str(exc))
