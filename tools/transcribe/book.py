"""按需生成页图，检查并合并四页一组的转写稿。"""
import argparse
import re
import subprocess
from pathlib import Path

MARK = re.compile(r"^<!-- PDF第(\d+)页 -->[ \t]*$", re.M)
NAME = re.compile(r"p(\d+)-(\d+)\.md")
ENV = re.compile(r"\\(begin|end)\{([^}]+)\}")


def check(file):
    start, end = map(int, NAME.fullmatch(file.name).groups())
    text = file.read_text(encoding="utf-8-sig")
    if list(map(int, MARK.findall(text))) != list(range(start, end+1)):
        raise ValueError(f"{file.name}的页码缺失、重复或乱序")
    if text.count("```") % 2:
        raise ValueError(f"{file.name}的代码块没有结束")
    prose = re.sub(r"```.*?```|`[^`\n]*`", "", text, flags=re.S)
    math = prose.replace(r"\$", "")
    if math.count("$$") % 2 or math.replace("$$", "").count("$") % 2:
        raise ValueError(f"{file.name}的公式分隔符不成对")
    stack = []
    for kind, label in ENV.findall(math):
        if kind == "begin":
            stack.append(label)
        elif not stack or stack.pop() != label:
            raise ValueError(f"{file.name}的{label}环境不匹配")
    if stack:
        raise ValueError(f"{file.name}的{stack[-1]}环境没有结束")
    return text.strip()


def render(pdf, folder, first, last):
    folder.mkdir(parents=True, exist_ok=True)
    images = [folder / f"p{n:04}.png" for n in range(first,last+1)]
    if not all(p.exists() for p in images):
        subprocess.run(["pdftoppm","-f",str(first),"-l",str(last),"-r","150",
                        "-png",str(pdf),str(folder/"page")], check=True)
        for p in folder.glob("page-*.png"):
            n = int(p.stem.split("-")[-1])
            p.replace(folder / f"p{n:04}.png")
    return images


def process(pdf, start, end, output):
    info = subprocess.check_output(["pdfinfo", str(pdf)])
    count = int(re.search(rb"Pages:\s+(\d+)", info)[1])
    end = count if end is None else end
    if not 1 <= start <= end <= count:
        raise ValueError(f"页码应在1到{count}之间")
    work = pdf.parent / ".transcribe" / pdf.name / f"{start}-{end}"
    parts = work / "parts"
    parts.mkdir(parents=True, exist_ok=True)
    batches = [(n,min(n+3,end)) for n in range(start,end+1,4)]
    files = [parts / f"p{a:04}-{b:04}.md" for a,b in batches]
    if output:
        missing = [f.name for f in files if not f.exists()]
        if missing:
            raise ValueError("尚未转写：" + "、".join(missing))
        text = "\n\n".join(check(f) for f in files)
        with output.open("x", encoding="utf-8") as dest:
            dest.write(text+"\n")
        print(f"已合并{end-start+1}页：{output}")
        return
    existing = {p.name for p in parts.glob("*.md")}
    for i, f in enumerate(files):
        if f.name not in existing:
            if i:
                check(files[i-1])
            a,b = batches[i]
            print(f"第{a}至{b}页，写入{f}")
            for image in render(pdf,work/"pages",a,b):
                print(image)
            return
    check(files[-1])
    print("已全部写入。用--out指定新文件，检查全书并合并。")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("source", type=Path, help="PDF或单份转写稿")
    cli.add_argument("--start", type=int, default=1)
    cli.add_argument("--end", type=int)
    cli.add_argument("--out", type=Path)
    args = cli.parse_args()
    try:
        if args.source.suffix.lower() == ".md":
            check(args.source)
            print("本组检查通过")
        else:
            process(args.source.resolve(), args.start, args.end, args.out)
    except (ValueError, FileExistsError) as error:
        cli.error(str(error))
