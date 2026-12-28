import contextlib, io, runpy, statistics, tempfile, time
from pathlib import Path
from book import check, process, render

def median(fn, times):
    samples=[]
    for _ in range(times):
        t=time.perf_counter()
        fn()
        samples.append(time.perf_counter()-t)
    return statistics.median(samples)

def trial():
    base=Path(__file__).resolve().parents[2]
    old=runpy.run_path(str(base.parent/"00-工作台/旧版转写/高数/qc.py"))
    math=base/"advanced-mathematics"
    pdf=next((math/"docs").glob("*教材上*"))
    with tempfile.TemporaryDirectory() as tmp:
        folder=Path(tmp)
        for key,pattern,total in [("tb1","高等数学 第七版*",442),("sol1","高等数学习题*",400)]:
            text=next(math.glob(pattern)).read_text(encoding="utf-8")
            for start in range(1,total+1,4):
                end=min(total,start+3)
                data="".join(f"<!-- PDF第{n}页 -->\n" for n in range(start,end+1))
                data+=text[(start-1)*len(text)//total:end*len(text)//total]
                (folder/f"{key}_p{start:03}-{end:03}.md").write_text(data, encoding="utf-8")
        old["main"].__globals__["PARTS"]=str(folder)
        def full():
            with contextlib.redirect_stdout(io.StringIO()):
                old["main"]()
        local=folder/"p0001-0004.md"
        local.write_bytes((folder/"tb1_p001-004.md").read_bytes())
        t=median(full,5)
        u=median(lambda:check(local),101)
        print("full vs one group, ms",t*1000,u*1000,t/u)
        def fresh():
            with tempfile.TemporaryDirectory(dir=folder) as dest:
                render(pdf,Path(dest),1,4)
        v=median(fresh,3)
        render(pdf,folder,1,4)
        w=median(lambda:render(pdf,folder,1,4),101)
        print("render vs reuse, ms",v*1000,w*1000,v/w)

if __name__=="__main__":
    trial()
